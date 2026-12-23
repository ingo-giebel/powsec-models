//! Deterministic publication-grade vector SVG comparison figures for `powsec-cli backtest`
//! (`PSM-REQ-002`, `PSM-REQ-008`).
//!
//! All canvas dimensions, margins, typography sizes, stroke widths, opacities, tick counts,
//! coordinate decimal precisions, and Okabe-Ito colorblind-safe palette entries come exclusively
//! from [`SvgRenderPolicy`] and are validated at every public renderer entry point. Emitted SVGs
//! contain zero generated timestamps, zero external URLs or font imports, finite normalized
//! coordinates (never `-0.000`), and `<title>`/`<desc>` accessibility metadata.

use core::fmt::Write as _;
use std::collections::BTreeMap;

use powsec_core::ablation::{AblationEngineId, AblationEstimand, MatchedStreamAblationReport};
use powsec_core::early_warning::EarlyWarningReport;
use powsec_core::hindcast::Regime2HindcastReport;
use powsec_core::scorecard::Table3ScorecardReport;
use powsec_core::scoring::QUANTILE_LEVELS;

use crate::CliError;
use crate::backtest_policy::{
    MIN_SVG_X_TICK_GAP_PX, SVG_CHAR_WIDTH_FACTOR, SvgRenderPolicy, quantize_svg_f64,
    validate_svg_render_policy_invariants,
};

/// Daily aligned series input used to render Figure 1 hindcast vs. realized trajectories.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyTrajectoryPoint {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Realized active network hashrate (`EH/s`), if observed.
    pub realized_hashrate_ehs: Option<f64>,
    /// Hindcast active network hashrate quantiles `[q05, q50, q95]` (`EH/s`).
    pub hindcast_hashrate_q: [f64; 3],
    /// Realized closing difficulty (terahash scale `D / 1e12`), if observed.
    pub realized_difficulty_t: Option<f64>,
    /// Hindcast closing difficulty median (terahash scale `D / 1e12`).
    pub hindcast_difficulty_q50_t: f64,
    /// Realized equilibrium hashprice (`USD/PH/day`), if observed.
    pub realized_hashprice: Option<f64>,
    /// Hindcast equilibrium hashprice (`USD/PH/day`), if available.
    pub hindcast_hashprice: Option<f64>,
    /// Realized average fee per block (`BTC/block`), if observed.
    pub realized_fee_per_block_btc: Option<f64>,
    /// Hindcast mean fee per block (`BTC/block`), if available.
    pub hindcast_fee_per_block_btc: Option<f64>,
}

fn xml_escape(raw: &str) -> String {
    let mut out = String::with_capacity(raw.len());
    for ch in raw.chars() {
        match ch {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&#39;"),
            _ => out.push(ch),
        }
    }
    out
}

fn short_digest(hex: &str) -> &str {
    hex.get(..12).unwrap_or(hex)
}

fn normalize_zero_str(formatted: String) -> String {
    if let Some(rest) = formatted.strip_prefix('-')
        && !rest.is_empty()
        && rest.bytes().all(|b| b == b'0' || b == b'.')
    {
        return String::from(rest);
    }
    formatted
}

fn fmt_coord(val: f64, decimals: usize) -> Result<String, CliError> {
    if !val.is_finite() {
        return Err(CliError::Backtest {
            detail: String::from("refusing to emit non-finite SVG coordinate"),
        });
    }
    let clean = if val == 0.0 { 0.0 } else { val };
    Ok(normalize_zero_str(format!("{clean:.decimals$}")))
}

fn nice_bounds(values: &[f64]) -> (f64, f64) {
    let mut finite = values.iter().copied().filter(|v| v.is_finite());
    let Some(first) = finite.next() else {
        return (0.0, 1.0);
    };
    let (lo, hi) = finite.fold((first, first), |(lo, hi), v| (lo.min(v), hi.max(v)));
    if (hi - lo).abs() <= f64::EPSILON {
        let pad = lo.abs().max(1.0) * 0.1;
        return (lo - pad, hi + pad);
    }
    let pad = (hi - lo) * 0.06;
    (lo - pad, hi + pad)
}

fn map_linear(val: f64, domain_lo: f64, domain_hi: f64, range_lo: f64, range_hi: f64) -> f64 {
    let span = domain_hi - domain_lo;
    if !span.is_finite() || span.abs() <= f64::EPSILON {
        return 0.5 * (range_lo + range_hi);
    }
    let t = (val - domain_lo) / span;
    range_lo + t * (range_hi - range_lo)
}

type LegendRow<'a> = Vec<(&'a str, &'a str, bool, f64)>;

fn layout_legend_rows<'a>(
    items: &[(&'a str, &'a str, bool)],
    plot_w: f64,
    legend_font_px: f64,
) -> Result<Vec<LegendRow<'a>>, CliError> {
    let char_w = (legend_font_px * SVG_CHAR_WIDTH_FACTOR).max(4.0);
    let mut rows: Vec<Vec<(&'a str, &'a str, bool, f64)>> = Vec::new();
    let mut current: Vec<(&'a str, &'a str, bool, f64)> = Vec::new();
    let mut used_w = 0.0_f64;
    for &(color, label, is_dashed) in items {
        let item_w = 34.0 + (label.len() as f64) * char_w;
        if !item_w.is_finite() || item_w > plot_w {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from("svg_render"),
                detail: format!(
                    "legend item `{label}` estimated width ({item_w:.2} px) exceeds usable plot width ({plot_w:.2} px)"
                ),
            });
        }
        if !current.is_empty() && used_w + item_w > plot_w {
            rows.push(current);
            current = Vec::new();
            used_w = 0.0;
        }
        current.push((color, label, is_dashed, item_w));
        used_w += item_w;
    }
    if !current.is_empty() {
        rows.push(current);
    }
    Ok(rows)
}

fn validate_aligned_series_dates<'a>(
    expected_dates: &[&str],
    actual_dates: impl Iterator<Item = &'a str>,
    series_name: &str,
) -> Result<(), CliError> {
    let mut count = 0_usize;
    for (idx, actual) in actual_dates.enumerate() {
        let Some(&expected) = expected_dates.get(idx) else {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from("fig4.date_alignment"),
                detail: format!(
                    "{series_name} has more records than Pillar 1 date axis ({} records)",
                    expected_dates.len()
                ),
            });
        };
        if actual != expected {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from("fig4.date_alignment"),
                detail: format!(
                    "{series_name} date mismatch at index {idx}: expected `{expected}`, found `{actual}`"
                ),
            });
        }
        count += 1;
    }
    if count != expected_dates.len() {
        return Err(CliError::InvalidRuntimePolicy {
            path: String::from("fig4.date_alignment"),
            detail: format!(
                "{series_name} length ({count}) does not match Pillar 1 date axis ({})",
                expected_dates.len()
            ),
        });
    }
    Ok(())
}

fn validate_policy_at_entry(policy: &SvgRenderPolicy) -> Result<(), CliError> {
    validate_svg_render_policy_invariants(policy).map_err(|detail| CliError::InvalidRuntimePolicy {
        path: String::from("svg_render"),
        detail,
    })
}

/// Wraps a header title or subtitle string on whitespace so every emitted line stays within
/// `max_width_px` under the renderer's character-width heuristic. Tokens longer than a full line
/// are hard-wrapped at `max_chars`.
fn layout_wrapped_title_lines(text: &str, max_width_px: f64, font_px: f64) -> Vec<String> {
    let char_w = (font_px * SVG_CHAR_WIDTH_FACTOR).max(4.0);
    let max_chars = ((max_width_px / char_w).floor() as usize).max(1);
    let mut lines: Vec<String> = Vec::new();
    let mut current = String::new();
    let mut current_len = 0_usize;

    for word in text.split_whitespace() {
        if !current.is_empty() {
            if current_len + 1 + word.chars().count() <= max_chars {
                current.push(' ');
                current_len += 1;
            } else {
                lines.push(std::mem::take(&mut current));
                current_len = 0;
            }
        }
        for ch in word.chars() {
            if current_len == max_chars {
                lines.push(std::mem::take(&mut current));
                current_len = 0;
            }
            current.push(ch);
            current_len += 1;
        }
    }
    if !current.is_empty() {
        lines.push(current);
    }
    if lines.is_empty() {
        lines.push(String::new());
    }
    lines
}

struct SvgCanvas<'a> {
    buf: String,
    policy: &'a SvgRenderPolicy,
    plot_w: f64,
    effective_margin_top: f64,
    total_h: f64,
}

const SVG_VIEWPORT_EDGE_PAD_PX: f64 = 2.0;

struct XTickLabel {
    x_frac: f64,
    label: String,
    anchor: &'static str,
    text_x: Option<f64>,
    left_x: f64,
    right_x: f64,
}

impl XTickLabel {
    fn centered(x_frac: f64, label: String) -> Self {
        Self {
            x_frac,
            label,
            anchor: "middle",
            text_x: None,
            left_x: 0.0,
            right_x: 0.0,
        }
    }
}

struct PanelSpec<'a> {
    panel_idx: usize,
    panel_title: &'a str,
    y_label: &'a str,
    y_lo: f64,
    y_hi: f64,
    x_labels: &'a [XTickLabel],
    y_decimals: usize,
}

fn usable_plot_width_px(policy: &SvgRenderPolicy) -> f64 {
    policy.width_px - policy.margin_left_px - policy.margin_right_px
}

impl<'a> SvgCanvas<'a> {
    fn new(
        policy: &'a SvgRenderPolicy,
        panels: usize,
        legend_rows: usize,
        title: &str,
        desc: &str,
        subtitle: &str,
    ) -> Result<Self, CliError> {
        validate_policy_at_entry(policy)?;
        let plot_w = usable_plot_width_px(policy);
        let title_lines = layout_wrapped_title_lines(title, plot_w, policy.title_font_px);
        let subtitle_lines = layout_wrapped_title_lines(subtitle, plot_w, policy.subtitle_font_px);
        let title_line_h = policy.title_font_px + 4.0;
        let subtitle_line_h = policy.subtitle_font_px + 3.0;
        let first_title_y = policy.title_font_px + 10.0;
        let last_title_y =
            first_title_y + (title_lines.len().saturating_sub(1) as f64) * title_line_h;
        let first_subtitle_y = last_title_y + policy.subtitle_font_px + 6.0;
        let last_subtitle_y =
            first_subtitle_y + (subtitle_lines.len().saturating_sub(1) as f64) * subtitle_line_h;
        let required_top = last_subtitle_y + 6.0 + policy.axis_label_font_px + 8.0;
        let effective_margin_top = policy.margin_top_px.max(required_top);

        let panels_f = panels as f64;
        let gaps_f = panels.saturating_sub(1) as f64;
        let row_h = (policy.legend_font_px + 6.0).max(14.0);
        let extra_legend_h = legend_rows.saturating_sub(1) as f64 * row_h;
        let total_h = effective_margin_top
            + panels_f * policy.panel_height_px
            + gaps_f * policy.panel_gap_px
            + policy.margin_bottom_px
            + extra_legend_h;
        let dec = policy.coordinate_decimals;
        let mut buf = String::with_capacity(32_768);
        let _ = writeln!(
            buf,
            "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 {} {}\" width=\"{}\" height=\"{}\" role=\"img\" aria-labelledby=\"svg-title svg-desc\" font-family=\"ui-sans-serif, system-ui, -apple-system, Helvetica, Arial, sans-serif\">",
            fmt_coord(policy.width_px, dec)?,
            fmt_coord(total_h, dec)?,
            fmt_coord(policy.width_px, dec)?,
            fmt_coord(total_h, dec)?,
        );
        let _ = writeln!(
            buf,
            "  <title id=\"svg-title\">{}</title>",
            xml_escape(title)
        );
        let _ = writeln!(buf, "  <desc id=\"svg-desc\">{}</desc>", xml_escape(desc));
        let _ = writeln!(
            buf,
            "  <rect x=\"0\" y=\"0\" width=\"{}\" height=\"{}\" fill=\"{}\" />",
            fmt_coord(policy.width_px, dec)?,
            fmt_coord(total_h, dec)?,
            policy.palette.background,
        );
        for (i, line) in title_lines.iter().enumerate() {
            let y = first_title_y + (i as f64) * title_line_h;
            let _ = writeln!(
                buf,
                "  <text x=\"{}\" y=\"{}\" font-size=\"{}\" font-weight=\"700\" fill=\"{}\">{}</text>",
                fmt_coord(policy.margin_left_px, dec)?,
                fmt_coord(y, dec)?,
                fmt_coord(policy.title_font_px, 1)?,
                policy.palette.text,
                xml_escape(line),
            );
        }
        for (j, line) in subtitle_lines.iter().enumerate() {
            let y = first_subtitle_y + (j as f64) * subtitle_line_h;
            let _ = writeln!(
                buf,
                "  <text x=\"{}\" y=\"{}\" font-size=\"{}\" fill=\"{}\">{}</text>",
                fmt_coord(policy.margin_left_px, dec)?,
                fmt_coord(y, dec)?,
                fmt_coord(policy.subtitle_font_px, 1)?,
                policy.palette.muted_text,
                xml_escape(line),
            );
        }
        Ok(Self {
            buf,
            policy,
            plot_w,
            effective_margin_top,
            total_h,
        })
    }

    fn panel_top(&self, idx: usize) -> f64 {
        self.effective_margin_top
            + (idx as f64) * (self.policy.panel_height_px + self.policy.panel_gap_px)
    }

    fn draw_panel_frame(&mut self, spec: &PanelSpec<'_>) -> Result<(f64, f64), CliError> {
        let dec = self.policy.coordinate_decimals;
        let x0 = self.policy.margin_left_px;
        let y0 = self.panel_top(spec.panel_idx);
        let h = self.policy.panel_height_px;
        let w = self.plot_w;
        let y_lo = spec.y_lo;
        let y_hi = spec.y_hi;

        let _ = writeln!(
            self.buf,
            "  <rect x=\"{}\" y=\"{}\" width=\"{}\" height=\"{}\" fill=\"{}\" stroke=\"{}\" stroke-width=\"{}\" />",
            fmt_coord(x0, dec)?,
            fmt_coord(y0, dec)?,
            fmt_coord(w, dec)?,
            fmt_coord(h, dec)?,
            self.policy.palette.surface,
            self.policy.palette.axis,
            fmt_coord(self.policy.grid_stroke_px, 2)?,
        );
        let _ = writeln!(
            self.buf,
            "  <text x=\"{}\" y=\"{}\" font-size=\"{}\" font-weight=\"600\" fill=\"{}\">{}</text>",
            fmt_coord(x0, dec)?,
            fmt_coord(y0 - 8.0, dec)?,
            fmt_coord(self.policy.axis_label_font_px, 1)?,
            self.policy.palette.text,
            xml_escape(spec.panel_title),
        );

        let y_ticks = self.policy.y_ticks.max(2);
        for i in 0..y_ticks {
            let frac = (i as f64) / ((y_ticks - 1) as f64);
            let y_val = y_lo + frac * (y_hi - y_lo);
            let py = map_linear(y_val, y_lo, y_hi, y0 + h, y0);
            let _ = writeln!(
                self.buf,
                "  <line x1=\"{}\" y1=\"{}\" x2=\"{}\" y2=\"{}\" stroke=\"{}\" stroke-width=\"{}\" stroke-dasharray=\"3,3\" />",
                fmt_coord(x0, dec)?,
                fmt_coord(py, dec)?,
                fmt_coord(x0 + w, dec)?,
                fmt_coord(py, dec)?,
                self.policy.palette.grid,
                fmt_coord(self.policy.grid_stroke_px, 2)?,
            );
            let _ = writeln!(
                self.buf,
                "  <text x=\"{}\" y=\"{}\" text-anchor=\"end\" font-size=\"{}\" fill=\"{}\">{}</text>",
                fmt_coord(x0 - 8.0, dec)?,
                fmt_coord(py + 3.5, dec)?,
                fmt_coord(self.policy.tick_font_px, 1)?,
                self.policy.palette.muted_text,
                fmt_coord(y_val, spec.y_decimals)?,
            );
        }

        for tick in spec.x_labels {
            let px = x0 + tick.x_frac * w;
            let text_x = tick.text_x.unwrap_or(px);
            let _ = writeln!(
                self.buf,
                "  <line x1=\"{}\" y1=\"{}\" x2=\"{}\" y2=\"{}\" stroke=\"{}\" stroke-width=\"{}\" />",
                fmt_coord(px, dec)?,
                fmt_coord(y0 + h, dec)?,
                fmt_coord(px, dec)?,
                fmt_coord(y0 + h + 5.0, dec)?,
                self.policy.palette.axis,
                fmt_coord(self.policy.grid_stroke_px, 2)?,
            );
            let _ = writeln!(
                self.buf,
                "  <text x=\"{}\" y=\"{}\" text-anchor=\"{}\" font-size=\"{}\" fill=\"{}\">{}</text>",
                fmt_coord(text_x, dec)?,
                fmt_coord(y0 + h + 16.0, dec)?,
                tick.anchor,
                fmt_coord(self.policy.tick_font_px, 1)?,
                self.policy.palette.muted_text,
                xml_escape(&tick.label),
            );
        }

        let label_x = (x0 - 54.0).max(14.0);
        let label_y = y0 + h * 0.5;
        let _ = writeln!(
            self.buf,
            "  <text x=\"{}\" y=\"{}\" text-anchor=\"middle\" font-size=\"{}\" fill=\"{}\" transform=\"rotate(-90 {} {})\">{}</text>",
            fmt_coord(label_x, dec)?,
            fmt_coord(label_y, dec)?,
            fmt_coord(self.policy.axis_label_font_px, 1)?,
            self.policy.palette.text,
            fmt_coord(label_x, dec)?,
            fmt_coord(label_y, dec)?,
            xml_escape(spec.y_label),
        );

        Ok((x0, y0))
    }

    fn draw_polygon(
        &mut self,
        points: &[(f64, f64)],
        fill: &str,
        opacity: f64,
    ) -> Result<(), CliError> {
        if points.len() < 3 {
            return Ok(());
        }
        let dec = self.policy.coordinate_decimals;
        let mut pts = String::with_capacity(points.len() * 16);
        for &(x, y) in points {
            let _ = write!(pts, "{},{} ", fmt_coord(x, dec)?, fmt_coord(y, dec)?);
        }
        let _ = writeln!(
            self.buf,
            "  <polygon points=\"{}\" fill=\"{}\" fill-opacity=\"{}\" stroke=\"none\" />",
            pts.trim_end(),
            fill,
            fmt_coord(opacity, 3)?,
        );
        Ok(())
    }

    fn draw_polyline(
        &mut self,
        points: &[(f64, f64)],
        stroke: &str,
        stroke_width: f64,
        dash: Option<&str>,
    ) -> Result<(), CliError> {
        if points.len() < 2 {
            return Ok(());
        }
        let dec = self.policy.coordinate_decimals;
        let mut pts = String::with_capacity(points.len() * 16);
        for &(x, y) in points {
            let _ = write!(pts, "{},{} ", fmt_coord(x, dec)?, fmt_coord(y, dec)?);
        }
        let dash_attr = match dash {
            Some(d) => format!(" stroke-dasharray=\"{d}\""),
            None => String::new(),
        };
        let _ = writeln!(
            self.buf,
            "  <polyline points=\"{}\" fill=\"none\" stroke=\"{}\" stroke-width=\"{}\"{dash_attr} stroke-linejoin=\"round\" stroke-linecap=\"round\" />",
            pts.trim_end(),
            stroke,
            fmt_coord(stroke_width, 2)?,
        );
        Ok(())
    }

    /// Renders a series with `None` gaps as a gap-splitting SVG `<path>` (`M`/`L` segments),
    /// emitting a small dot marker for any isolated single observation between gaps.
    fn draw_segmented_series(
        &mut self,
        points: &[Option<(f64, f64)>],
        stroke: &str,
        stroke_width: f64,
        dash: Option<&str>,
    ) -> Result<(), CliError> {
        let dec = self.policy.coordinate_decimals;
        let mut path_d = String::new();
        let mut isolated_dots: Vec<(f64, f64)> = Vec::new();
        let mut current_seg: Vec<(f64, f64)> = Vec::new();

        let flush_seg = |seg: &mut Vec<(f64, f64)>,
                         d: &mut String,
                         dots: &mut Vec<(f64, f64)>|
         -> Result<(), CliError> {
            if seg.len() >= 2 {
                for (k, &(x, y)) in seg.iter().enumerate() {
                    if !d.is_empty() {
                        d.push(' ');
                    }
                    if k == 0 {
                        let _ = write!(d, "M {} {}", fmt_coord(x, dec)?, fmt_coord(y, dec)?);
                    } else {
                        let _ = write!(d, "L {} {}", fmt_coord(x, dec)?, fmt_coord(y, dec)?);
                    }
                }
            } else if seg.len() == 1 {
                dots.push(seg[0]);
            }
            seg.clear();
            Ok(())
        };

        for opt in points {
            match *opt {
                Some(pt) => current_seg.push(pt),
                None => flush_seg(&mut current_seg, &mut path_d, &mut isolated_dots)?,
            }
        }
        flush_seg(&mut current_seg, &mut path_d, &mut isolated_dots)?;

        if !path_d.is_empty() {
            let dash_attr = match dash {
                Some(d) => format!(" stroke-dasharray=\"{d}\""),
                None => String::new(),
            };
            let _ = writeln!(
                self.buf,
                "  <path d=\"{path_d}\" fill=\"none\" stroke=\"{stroke}\" stroke-width=\"{}\"{dash_attr} stroke-linejoin=\"round\" stroke-linecap=\"round\" />",
                fmt_coord(stroke_width, 2)?,
            );
        }
        for (x, y) in isolated_dots {
            let _ = writeln!(
                self.buf,
                "  <circle cx=\"{}\" cy=\"{}\" r=\"{}\" fill=\"{stroke}\" />",
                fmt_coord(x, dec)?,
                fmt_coord(y, dec)?,
                fmt_coord((stroke_width * 1.1).max(1.8), 2)?,
            );
        }
        Ok(())
    }

    fn draw_legend_rows(&mut self, rows: &[Vec<(&str, &str, bool, f64)>]) -> Result<(), CliError> {
        let dec = self.policy.coordinate_decimals;
        let row_h = (self.policy.legend_font_px + 6.0).max(14.0);
        let base_y = self.total_h - 12.0 - (rows.len().saturating_sub(1) as f64) * row_h;
        for (r_idx, row) in rows.iter().enumerate() {
            let mut cx = self.policy.margin_left_px;
            let cy = base_y + (r_idx as f64) * row_h;
            for &(color, label, is_dashed, item_w) in row {
                let dash = if is_dashed {
                    " stroke-dasharray=\"4,2\""
                } else {
                    ""
                };
                let _ = writeln!(
                    self.buf,
                    "  <line x1=\"{}\" y1=\"{}\" x2=\"{}\" y2=\"{}\" stroke=\"{}\" stroke-width=\"{}\"{dash} />",
                    fmt_coord(cx, dec)?,
                    fmt_coord(cy - 3.5, dec)?,
                    fmt_coord(cx + 16.0, dec)?,
                    fmt_coord(cy - 3.5, dec)?,
                    color,
                    fmt_coord(self.policy.primary_stroke_px, 2)?,
                );
                let _ = writeln!(
                    self.buf,
                    "  <text x=\"{}\" y=\"{}\" font-size=\"{}\" fill=\"{}\">{}</text>",
                    fmt_coord(cx + 21.0, dec)?,
                    fmt_coord(cy, dec)?,
                    fmt_coord(self.policy.legend_font_px, 1)?,
                    self.policy.palette.text,
                    xml_escape(label),
                );
                cx += item_w;
            }
        }
        Ok(())
    }

    fn finish(mut self) -> String {
        self.buf.push_str("</svg>\n");
        self.buf
    }
}

fn compute_date_tick_layout(
    tx: f64,
    label_w: f64,
    width_px: f64,
    decimals: usize,
) -> (&'static str, f64, f64, f64) {
    let half_w = label_w * 0.5;
    let min_x = SVG_VIEWPORT_EDGE_PAD_PX;
    let max_x = (width_px - SVG_VIEWPORT_EDGE_PAD_PX).max(min_x);
    let step = match decimals {
        0 => 1.0,
        1 => 0.1,
        2 => 0.01,
        3 => 0.001,
        4 => 0.000_1,
        5 => 0.000_01,
        _ => 0.000_001,
    };

    let layout_start = || {
        let raw_left = tx.max(min_x).min((max_x - label_w).max(min_x));
        let q_left = quantize_svg_f64(raw_left, decimals);
        ("start", q_left, q_left, q_left + label_w)
    };
    let layout_end = || {
        let raw_right = tx.min(max_x).max((min_x + label_w).min(max_x));
        let mut q_right = quantize_svg_f64(raw_right, decimals);
        if q_right > max_x && q_right - step - label_w >= 0.0 {
            q_right = quantize_svg_f64(q_right - step, decimals);
        }
        ("end", q_right, q_right - label_w, q_right)
    };

    if tx - half_w < min_x {
        layout_start()
    } else if tx + half_w > max_x {
        layout_end()
    } else {
        let q_mid = quantize_svg_f64(tx, decimals);
        if q_mid - half_w < min_x {
            layout_start()
        } else if q_mid + half_w > max_x {
            layout_end()
        } else {
            ("middle", q_mid, q_mid - half_w, q_mid + half_w)
        }
    }
}

fn build_date_ticks(dates: &[String], policy: &SvgRenderPolicy) -> Vec<XTickLabel> {
    let n = dates.len();
    if n == 0 {
        return Vec::new();
    }
    let dec = policy.coordinate_decimals;
    let q_tick_font = quantize_svg_f64(policy.tick_font_px, 1);
    let plot_w = usable_plot_width_px(policy);
    let char_w = (q_tick_font * SVG_CHAR_WIDTH_FACTOR).max(4.0);
    if n == 1 {
        let label = dates[0].clone();
        let label_w = (label.chars().count() as f64) * char_w;
        let tx = policy.margin_left_px + 0.5 * plot_w;
        let (anchor, text_x, left_x, right_x) =
            compute_date_tick_layout(tx, label_w, policy.width_px, dec);
        return vec![XTickLabel {
            x_frac: 0.5,
            label,
            anchor,
            text_x: Some(text_x),
            left_x,
            right_x,
        }];
    }
    let count = policy.x_ticks.max(2).min(n);
    let mut out: Vec<XTickLabel> = Vec::with_capacity(count);
    for i in 0..count {
        let idx = ((i * (n - 1)) as f64 / (count - 1) as f64).round() as usize;
        let frac = (idx as f64) / ((n - 1) as f64);
        let tx = policy.margin_left_px + frac * plot_w;
        let label = dates[idx].clone();
        let label_w = (label.chars().count() as f64) * char_w;
        let (anchor, text_x, left_x, right_x) =
            compute_date_tick_layout(tx, label_w, policy.width_px, dec);
        let cur = XTickLabel {
            x_frac: frac,
            label,
            anchor,
            text_x: Some(text_x),
            left_x,
            right_x,
        };
        let is_last = i + 1 == count;
        if let Some(prev) = out.last() {
            if is_last {
                while out.len() > 1 {
                    if let Some(last) = out.last()
                        && cur.left_x - last.right_x < MIN_SVG_X_TICK_GAP_PX
                    {
                        out.pop();
                    } else {
                        break;
                    }
                }
                out.push(cur);
            } else if cur.left_x - prev.right_x >= MIN_SVG_X_TICK_GAP_PX {
                out.push(cur);
            }
        } else {
            out.push(cur);
        }
    }
    out
}

// Only the producers can construct sealed core reports. Borrow just the data plotted
// here so geometry tests can supply it without running the simulation or forging seals.
/// Path count printed in the hindcast subtitle.
#[derive(Clone, Copy)]
pub struct HindcastFigure {
    paths_executed: u32,
}

impl From<&Regime2HindcastReport> for HindcastFigure {
    fn from(report: &Regime2HindcastReport) -> Self {
        Self {
            paths_executed: report.paths_executed,
        }
    }
}

/// Scorecard comparison and strict exceedance rates in plot order.
#[derive(Clone, Copy)]
pub struct ScorecardFigure<'a> {
    evaluation_as_of_utc: &'a str,
    digest: &'a str,
    comparison: &'a powsec_core::scorecard::ThreeWayBinnedCurveComparison,
    exceedances: [[f64; 3]; 8],
}

impl<'a> From<&'a Table3ScorecardReport> for ScorecardFigure<'a> {
    fn from(scorecard: &'a Table3ScorecardReport) -> Self {
        Self {
            evaluation_as_of_utc: &scorecard.evaluation_as_of_utc,
            digest: &scorecard.scorecard_digest_sha256,
            comparison: &scorecard.row9_binned_difficulty_curve.three_way_comparison,
            exceedances: [
                scorecard
                    .row1_spot_btc
                    .v2_spot_btc_close_usd
                    .scores
                    .exceedance,
                scorecard
                    .row2_hashrate_and_difficulty
                    .v2_daily_active_hashrate_ehs
                    .scores
                    .exceedance,
                scorecard
                    .row2_hashrate_and_difficulty
                    .v2_daily_difficulty_close
                    .scores
                    .exceedance,
                scorecard
                    .row3_epoch_duration
                    .v2_epoch_duration_seconds
                    .scores
                    .exceedance,
                scorecard
                    .row4_fee_and_feerate
                    .v2_inscription_fee_share
                    .scores
                    .exceedance,
                scorecard
                    .row5_ai_equity_spread
                    .v2_equity_spread_log_return
                    .scores
                    .exceedance,
                scorecard
                    .row6_spot_etf_redemption
                    .v2_positive_part_redemption_btc
                    .scores
                    .exceedance,
                scorecard
                    .row7_cme_basis_and_unwind
                    .v2_cme_annualized_basis_pct
                    .scores
                    .exceedance,
            ],
        }
    }
}

/// Matched-stream analyses and provenance printed in the attribution figure.
#[derive(Clone, Copy)]
pub struct AttributionFigure<'a> {
    paths_executed: u32,
    coalitions_executed: usize,
    seal: &'a str,
    analyses: &'a [powsec_core::ablation::EstimandAblationAnalysis],
}

impl<'a> From<&'a MatchedStreamAblationReport> for AttributionFigure<'a> {
    fn from(report: &'a MatchedStreamAblationReport) -> Self {
        Self {
            paths_executed: report.paths_executed,
            coalitions_executed: report.coalitions_executed,
            seal: report.seal_sha256(),
            analyses: &report.analyses,
        }
    }
}

/// Aligned daily observations and treasury entities for the warning timeline.
#[derive(Clone, Copy)]
pub struct TimelineFigure<'a> {
    start_date_utc: &'a str,
    end_date_utc: &'a str,
    seal: &'a str,
    max_discount: f64,
    max_discount_date: &'a str,
    fleet: &'a [powsec_core::early_warning::DailyHashpriceCompressionRecord],
    attacks: &'a [powsec_core::early_warning::DailyDilationAttackRecord],
    entities: &'a [powsec_core::early_warning::CorporateTreasuryEntityEvaluation],
}

impl<'a> From<&'a EarlyWarningReport> for TimelineFigure<'a> {
    fn from(report: &'a EarlyWarningReport) -> Self {
        let p2 = &report.pillar2_epoch_dilation_and_attack;
        Self {
            start_date_utc: &report.start_date_utc,
            end_date_utc: &report.end_date_utc,
            seal: report.seal_sha256(),
            max_discount: p2.max_transient_attack_barrier_discount,
            max_discount_date: &p2.max_transient_discount_date_utc,
            fleet: &report.pillar1_hashprice_compression.daily_records,
            attacks: &p2.daily_records,
            entities: &report
                .pillar3_cascade_triggers
                .corporate_treasury_channel
                .entities,
        }
    }
}

/// Renders Figure 1 (`fig1-hindcast-trajectories.svg`): 4-panel comparison of realized vs.
/// Regime 2 conditioned hindcast trajectories with independent Y-axes and gap-splitting paths for
/// missing observations: active network hashrate (Panel A), closing difficulty (Panel B),
/// equilibrium hashprice (Panel C), and average fee revenue per block (Panel D).
///
/// # Errors
///
/// Returns [`CliError::InvalidRuntimePolicy`] if `policy` violates color or geometry invariants,
/// or [`CliError::Backtest`] if `points` is empty or contains non-finite SVG coordinates.
pub fn render_fig1_hindcast_trajectories(
    points: &[DailyTrajectoryPoint],
    #[cfg(not(test))] hindcast: &Regime2HindcastReport,
    #[cfg(test)] hindcast: impl Into<HindcastFigure>,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    validate_policy_at_entry(policy)?;
    let hindcast: HindcastFigure = hindcast.into();
    if points.is_empty() {
        return Err(CliError::Backtest {
            detail: String::from("cannot render fig1 with zero daily trajectory points"),
        });
    }
    let dates: Vec<String> = points.iter().map(|p| p.date_utc.clone()).collect();
    let plot_w = usable_plot_width_px(policy);
    let x_labels = build_date_ticks(&dates, policy);
    let subtitle = format!(
        "Regime 2 conditioned hindcast (M={} paths, {} UTC days, {} to {})",
        hindcast.paths_executed,
        points.len(),
        dates[0],
        dates[dates.len() - 1],
    );
    let legend_items = [
        (policy.palette.realized.as_str(), "Realized HR/HP", false),
        (policy.palette.v2_primary.as_str(), "v2.0 q50 / HP", false),
        (
            policy.palette.v2_secondary.as_str(),
            "v2.0 q05-q95 band",
            false,
        ),
        (policy.palette.warning.as_str(), "Realized Diff", true),
        (policy.palette.accent_pink.as_str(), "v2.0 Diff q50", true),
        (policy.palette.legacy_v1.as_str(), "Realized Fee/blk", true),
        (policy.palette.positive.as_str(), "v2.0 Fee/blk", true),
    ];
    let legend_rows = layout_legend_rows(&legend_items, plot_w, policy.legend_font_px)?;

    let mut canvas = SvgCanvas::new(
        policy,
        4,
        legend_rows.len(),
        "Figure 1: Realized vs. Hindcast Hashrate, Difficulty, Hashprice, and Fee Revenue",
        "Four-panel comparison on independent labeled Y-axes showing realized vs. coupled v2.0 Regime 2 hindcast active hashrate (Panel A), closing difficulty (Panel B), equilibrium hashprice (Panel C), and average fee revenue per block (Panel D), with gaps preserved across missing observations.",
        &subtitle,
    )?;

    let h = policy.panel_height_px;
    let w = canvas.plot_w;
    let denom = points.len().saturating_sub(1).max(1) as f64;
    let xs: Vec<f64> = (0..points.len())
        .map(|i| policy.margin_left_px + (i as f64 / denom) * w)
        .collect();

    // Panel A: Active Network Hashrate (EH/s).
    let mut hr_vals = Vec::with_capacity(points.len() * 4);
    for p in points {
        hr_vals.push(p.hindcast_hashrate_q[0]);
        hr_vals.push(p.hindcast_hashrate_q[1]);
        hr_vals.push(p.hindcast_hashrate_q[2]);
        if let Some(r) = p.realized_hashrate_ehs {
            hr_vals.push(r);
        }
    }
    let (hr_lo, hr_hi) = nice_bounds(&hr_vals);
    let (_, y0) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 0,
        panel_title: "Panel A: Active Network Hashrate (EH/s) — q05-q95 band, q50, and realized",
        y_label: "Hashrate (EH/s)",
        y_lo: hr_lo,
        y_hi: hr_hi,
        x_labels: &x_labels,
        y_decimals: 1,
    })?;
    let mut band_pts = Vec::with_capacity(points.len() * 2);
    for (i, p) in points.iter().enumerate() {
        band_pts.push((
            xs[i],
            map_linear(p.hindcast_hashrate_q[2], hr_lo, hr_hi, y0 + h, y0),
        ));
    }
    for (i, p) in points.iter().enumerate().rev() {
        band_pts.push((
            xs[i],
            map_linear(p.hindcast_hashrate_q[0], hr_lo, hr_hi, y0 + h, y0),
        ));
    }
    canvas.draw_polygon(&band_pts, &policy.palette.v2_secondary, policy.band_opacity)?;
    let q50_pts: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            (
                xs[i],
                map_linear(p.hindcast_hashrate_q[1], hr_lo, hr_hi, y0 + h, y0),
            )
        })
        .collect();
    canvas.draw_polyline(
        &q50_pts,
        &policy.palette.v2_primary,
        policy.primary_stroke_px,
        None,
    )?;
    let realized_hr_pts: Vec<Option<(f64, f64)>> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            p.realized_hashrate_ehs
                .map(|r| (xs[i], map_linear(r, hr_lo, hr_hi, y0 + h, y0)))
        })
        .collect();
    canvas.draw_segmented_series(
        &realized_hr_pts,
        &policy.palette.realized,
        policy.secondary_stroke_px,
        None,
    )?;

    // Panel B: Closing Consensus Difficulty (T).
    let mut diff_vals = Vec::with_capacity(points.len() * 2);
    for p in points {
        if let Some(d) = p.realized_difficulty_t {
            diff_vals.push(d);
        }
        diff_vals.push(p.hindcast_difficulty_q50_t);
    }
    let (diff_lo, diff_hi) = nice_bounds(&diff_vals);
    let (_, y1) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 1,
        panel_title: "Panel B: Closing Consensus Difficulty (D / 1e12, T)",
        y_label: "Difficulty (T)",
        y_lo: diff_lo,
        y_hi: diff_hi,
        x_labels: &x_labels,
        y_decimals: 1,
    })?;
    let hc_diff_pts: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            (
                xs[i],
                map_linear(p.hindcast_difficulty_q50_t, diff_lo, diff_hi, y1 + h, y1),
            )
        })
        .collect();
    canvas.draw_polyline(
        &hc_diff_pts,
        &policy.palette.accent_pink,
        policy.primary_stroke_px,
        Some("4,2"),
    )?;
    let real_diff_pts: Vec<Option<(f64, f64)>> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            p.realized_difficulty_t
                .map(|d| (xs[i], map_linear(d, diff_lo, diff_hi, y1 + h, y1)))
        })
        .collect();
    canvas.draw_segmented_series(
        &real_diff_pts,
        &policy.palette.warning,
        policy.secondary_stroke_px,
        Some("5,3"),
    )?;

    // Panel C: Equilibrium Hashprice (USD/PH/day).
    let mut hp_vals = Vec::with_capacity(points.len() * 2);
    for p in points {
        if let Some(v) = p.realized_hashprice {
            hp_vals.push(v);
        }
        if let Some(v) = p.hindcast_hashprice {
            hp_vals.push(v);
        }
    }
    let (hp_lo, hp_hi) = nice_bounds(&hp_vals);
    let (_, y2) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 2,
        panel_title: "Panel C: Equilibrium Hashprice (USD/PH/day)",
        y_label: "Hashprice ($/PH/d)",
        y_lo: hp_lo,
        y_hi: hp_hi,
        x_labels: &x_labels,
        y_decimals: 1,
    })?;
    let hc_hp: Vec<Option<(f64, f64)>> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            p.hindcast_hashprice
                .map(|v| (xs[i], map_linear(v, hp_lo, hp_hi, y2 + h, y2)))
        })
        .collect();
    let real_hp: Vec<Option<(f64, f64)>> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            p.realized_hashprice
                .map(|v| (xs[i], map_linear(v, hp_lo, hp_hi, y2 + h, y2)))
        })
        .collect();
    canvas.draw_segmented_series(
        &hc_hp,
        &policy.palette.v2_primary,
        policy.primary_stroke_px,
        None,
    )?;
    canvas.draw_segmented_series(
        &real_hp,
        &policy.palette.realized,
        policy.secondary_stroke_px,
        None,
    )?;

    // Panel D: Average Fee Revenue per Block (BTC/block).
    let mut fee_vals = Vec::with_capacity(points.len() * 2);
    for p in points {
        if let Some(v) = p.realized_fee_per_block_btc {
            fee_vals.push(v);
        }
        if let Some(v) = p.hindcast_fee_per_block_btc {
            fee_vals.push(v);
        }
    }
    let (fee_lo, fee_hi) = nice_bounds(&fee_vals);
    let (_, y3) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 3,
        panel_title: "Panel D: Average Fee Revenue per Block (BTC/block)",
        y_label: "Fee (BTC/block)",
        y_lo: fee_lo,
        y_hi: fee_hi,
        x_labels: &x_labels,
        y_decimals: 3,
    })?;
    let hc_fee: Vec<Option<(f64, f64)>> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            p.hindcast_fee_per_block_btc
                .map(|v| (xs[i], map_linear(v, fee_lo, fee_hi, y3 + h, y3)))
        })
        .collect();
    let real_fee: Vec<Option<(f64, f64)>> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            p.realized_fee_per_block_btc
                .map(|v| (xs[i], map_linear(v, fee_lo, fee_hi, y3 + h, y3)))
        })
        .collect();
    canvas.draw_segmented_series(
        &hc_fee,
        &policy.palette.positive,
        policy.primary_stroke_px,
        Some("2,2"),
    )?;
    canvas.draw_segmented_series(
        &real_fee,
        &policy.palette.legacy_v1,
        policy.secondary_stroke_px,
        Some("4,2"),
    )?;

    canvas.draw_legend_rows(&legend_rows)?;
    Ok(canvas.finish())
}

/// Renders Figure 2 (`fig2-table3-scorecard-comparison.svg`): head-to-head `v1.2.0` vs. `v2.0.0`
/// Row 9 out-of-sample difficulty-ratio RMSE comparison (Panel A) and `v2.0.0` empirical
/// strict-exceedance calibration across Table 3 daily, session, and epoch rows against nominal
/// targets derived from [`QUANTILE_LEVELS`] (Panel B).
///
/// # Errors
///
/// Returns [`CliError::InvalidRuntimePolicy`] if `policy` violates color or geometry invariants,
/// or [`CliError::Backtest`] if any emitted coordinate is non-finite.
#[allow(clippy::needless_lifetimes)]
pub fn render_fig2_table3_scorecard_comparison<'a>(
    #[cfg(not(test))] scorecard: &'a Table3ScorecardReport,
    #[cfg(test)] scorecard: impl Into<ScorecardFigure<'a>>,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    validate_policy_at_entry(policy)?;
    let scorecard: ScorecardFigure<'a> = scorecard.into();
    let dec = policy.coordinate_decimals;
    let subtitle = format!(
        "Table 3 head-to-head evaluation (as of {}, digest {}...)",
        scorecard.evaluation_as_of_utc,
        short_digest(scorecard.digest),
    );
    let exc_targets: [f64; 3] = [
        1.0 - QUANTILE_LEVELS[0],
        1.0 - QUANTILE_LEVELS[1],
        1.0 - QUANTILE_LEVELS[2],
    ];
    let q05_lbl = format!(
        "q{:02} exc. (target {:.2})",
        (QUANTILE_LEVELS[0] * 100.0).round() as u32,
        exc_targets[0]
    );
    let q95_lbl = format!(
        "q{:02} exc. (target {:.2})",
        (QUANTILE_LEVELS[2] * 100.0).round() as u32,
        exc_targets[2]
    );
    let legend_items = [
        (policy.palette.legacy_v1.as_str(), "v1.2.0 baseline", false),
        (policy.palette.v2_primary.as_str(), "v2.0 / q50 exc.", false),
        (
            policy.palette.v2_secondary.as_str(),
            q05_lbl.as_str(),
            false,
        ),
        (policy.palette.warning.as_str(), q95_lbl.as_str(), false),
        (policy.palette.positive.as_str(), "Nominal targets", true),
    ];
    let plot_w = usable_plot_width_px(policy);
    let legend_rows = layout_legend_rows(&legend_items, plot_w, policy.legend_font_px)?;

    let mut canvas = SvgCanvas::new(
        policy,
        2,
        legend_rows.len(),
        "Figure 2: Table 3 v1.2.0 vs. v2.0.0 Out-of-Sample Error & Calibration",
        "Panel A compares v1.2.0 static baseline against v2.0.0 coupled Regime 2 hindcast on Row 9 three-way difficulty-ratio RMSE (equal-bin and realized-weighted). Panel B shows v2.0.0 empirical strict-exceedance rates against nominal 1 - q quantile targets derived from powsec_core::scoring::QUANTILE_LEVELS.",
        &subtitle,
    )?;

    let r9 = scorecard.comparison;
    let rmse_pairs = [
        (
            "R9 Eq-Bin RMSE",
            r9.legacy_equal_bin_rmse,
            r9.v2_equal_bin_rmse,
        ),
        (
            "R9 Wt RMSE",
            r9.legacy_realized_weighted_rmse,
            r9.v2_realized_weighted_rmse,
        ),
    ];
    let mut bar_vals = vec![0.0];
    for &(_, a, b) in &rmse_pairs {
        bar_vals.push(a);
        bar_vals.push(b);
    }
    let (_, max_rmse) = nice_bounds(&bar_vals);
    let x_labels_a: Vec<XTickLabel> = rmse_pairs
        .iter()
        .enumerate()
        .map(|(i, &(lbl, _, _))| {
            XTickLabel::centered(
                ((i as f64) + 0.5) / (rmse_pairs.len() as f64),
                String::from(lbl),
            )
        })
        .collect();
    let (x0, y0) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 0,
        panel_title: "Panel A: Row 9 Three-Way Binned Difficulty-Ratio RMSE (lower is better)",
        y_label: "RMSE (d_t / d_0)",
        y_lo: 0.0,
        y_hi: max_rmse,
        x_labels: &x_labels_a,
        y_decimals: 3,
    })?;
    let h = policy.panel_height_px;
    let w = canvas.plot_w;
    let group_w = w / (rmse_pairs.len() as f64);
    let bar_w = (group_w * 0.24).min(64.0);
    for (i, &(_, v1, v2)) in rmse_pairs.iter().enumerate() {
        let cx = x0 + ((i as f64) + 0.5) * group_w;
        let y_v1 = map_linear(v1, 0.0, max_rmse, y0 + h, y0);
        let y_v2 = map_linear(v2, 0.0, max_rmse, y0 + h, y0);
        let _ = writeln!(
            canvas.buf,
            "  <rect x=\"{}\" y=\"{}\" width=\"{}\" height=\"{}\" fill=\"{}\" />",
            fmt_coord(cx - bar_w - 4.0, dec)?,
            fmt_coord(y_v1, dec)?,
            fmt_coord(bar_w, dec)?,
            fmt_coord((y0 + h) - y_v1, dec)?,
            policy.palette.legacy_v1,
        );
        let _ = writeln!(
            canvas.buf,
            "  <rect x=\"{}\" y=\"{}\" width=\"{}\" height=\"{}\" fill=\"{}\" />",
            fmt_coord(cx + 4.0, dec)?,
            fmt_coord(y_v2, dec)?,
            fmt_coord(bar_w, dec)?,
            fmt_coord((y0 + h) - y_v2, dec)?,
            policy.palette.v2_primary,
        );
        let _ = writeln!(
            canvas.buf,
            "  <text x=\"{}\" y=\"{}\" text-anchor=\"middle\" font-size=\"{}\" fill=\"{}\">{}</text>",
            fmt_coord(cx - bar_w * 0.5 - 4.0, dec)?,
            fmt_coord(y_v1 - 5.0, dec)?,
            fmt_coord(policy.annotation_font_px, 1)?,
            policy.palette.text,
            fmt_coord(v1, 4)?,
        );
        let _ = writeln!(
            canvas.buf,
            "  <text x=\"{}\" y=\"{}\" text-anchor=\"middle\" font-size=\"{}\" fill=\"{}\">{}</text>",
            fmt_coord(cx + bar_w * 0.5 + 4.0, dec)?,
            fmt_coord(y_v2 - 5.0, dec)?,
            fmt_coord(policy.annotation_font_px, 1)?,
            policy.palette.text,
            fmt_coord(v2, 4)?,
        );
    }

    // Panel B: Empirical strict-exceedance calibration vs nominal targets from QUANTILE_LEVELS.
    let labels = [
        "R1 Spot",
        "R2 Hash",
        "R2 Diff",
        "R3 Epoch",
        "R4 Fee%",
        "R5 AI Spd",
        "R6 ETF",
        "R7 Basis",
    ];
    let rows = std::array::from_fn::<_, 8, _>(|i| (labels[i], scorecard.exceedances[i]));
    let x_labels_b: Vec<XTickLabel> = rows
        .iter()
        .enumerate()
        .map(|(i, &(lbl, _))| {
            XTickLabel::centered(((i as f64) + 0.5) / (rows.len() as f64), String::from(lbl))
        })
        .collect();
    let panel_b_title = format!(
        "Panel B: v2.0 Empirical Exceedance P(realized > q) vs. Nominal Targets ({:.2}, {:.2}, {:.2})",
        exc_targets[0], exc_targets[1], exc_targets[2]
    );
    let (x1, y1) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 1,
        panel_title: &panel_b_title,
        y_label: "Exceedance Rate",
        y_lo: 0.0,
        y_hi: 1.0,
        x_labels: &x_labels_b,
        y_decimals: 2,
    })?;
    for target in exc_targets {
        let py = map_linear(target, 0.0, 1.0, y1 + h, y1);
        let _ = writeln!(
            canvas.buf,
            "  <line x1=\"{}\" y1=\"{}\" x2=\"{}\" y2=\"{}\" stroke=\"{}\" stroke-width=\"{}\" stroke-dasharray=\"5,4\" />",
            fmt_coord(x1, dec)?,
            fmt_coord(py, dec)?,
            fmt_coord(x1 + w, dec)?,
            fmt_coord(py, dec)?,
            policy.palette.positive,
            fmt_coord(policy.secondary_stroke_px, 2)?,
        );
    }
    let gw = w / (rows.len() as f64);
    for (i, &(_, exc)) in rows.iter().enumerate() {
        let cx = x1 + ((i as f64) + 0.5) * gw;
        let offsets = [-12.0, 0.0, 12.0];
        let colors = [
            &policy.palette.v2_secondary,
            &policy.palette.v2_primary,
            &policy.palette.warning,
        ];
        for k in 0..3 {
            let py = map_linear(exc[k], 0.0, 1.0, y1 + h, y1);
            let _ = writeln!(
                canvas.buf,
                "  <circle cx=\"{}\" cy=\"{}\" r=\"4.5\" fill=\"{}\" stroke=\"{}\" stroke-width=\"0.8\" />",
                fmt_coord(cx + offsets[k], dec)?,
                fmt_coord(py, dec)?,
                colors[k],
                policy.palette.axis,
            );
        }
    }

    canvas.draw_legend_rows(&legend_rows)?;
    Ok(canvas.finish())
}

/// Renders Figure 3 (`fig3-engine-shapley-attribution.svg`): exact 5-player Shapley main effects
/// vs. leave-one-out (`LOO`) marginal contributions across two headline security estimands
/// (`MinActiveHashrateFraction` and `PeakEntityHhiLb`).
///
/// # Errors
///
/// Returns [`CliError::InvalidRuntimePolicy`] if `policy` violates color or geometry invariants,
/// or [`CliError::Backtest`] if `ablation` lacks Shapley effects, omits any of the 5 engines, or
/// contains non-finite coordinates.
#[allow(clippy::needless_lifetimes)]
pub fn render_fig3_engine_shapley_attribution<'a>(
    #[cfg(not(test))] ablation: &'a MatchedStreamAblationReport,
    #[cfg(test)] ablation: impl Into<AttributionFigure<'a>>,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    validate_policy_at_entry(policy)?;
    let ablation: AttributionFigure<'a> = ablation.into();
    let dec = policy.coordinate_decimals;
    let subtitle = format!(
        "Matched-stream Regime 2 ablation (M={} paths/coalition, {} coalitions, seal {}...)",
        ablation.paths_executed,
        ablation.coalitions_executed,
        short_digest(ablation.seal),
    );
    let estimands = [
        (
            AblationEstimand::MinActiveHashrateFraction,
            "Panel A: Min Active Hashrate Fraction (phi_i vs LOO)",
        ),
        (
            AblationEstimand::PeakEntityHhiLb,
            "Panel B: Peak Entity HHI Lower Bound (phi_i vs LOO)",
        ),
    ];
    let legend_items = [
        (
            policy.palette.v2_primary.as_str(),
            "Exact Shapley phi_i",
            false,
        ),
        (
            policy.palette.legacy_v1.as_str(),
            "Leave-one-out v(N)-v(N\\{i})",
            false,
        ),
        (
            policy.palette.axis.as_str(),
            "Zero effect baseline tick",
            false,
        ),
    ];
    let plot_w = usable_plot_width_px(policy);
    let legend_rows = layout_legend_rows(&legend_items, plot_w, policy.legend_font_px)?;

    let mut canvas = SvgCanvas::new(
        policy,
        2,
        legend_rows.len(),
        "Figure 3: Engine 1-5 Exact Shapley Attribution vs. Leave-One-Out",
        "Grouped bar chart comparing exact 5-player Shapley values and leave-one-out marginal contributions across Engines 1 through 5 for two headline security estimands: minimum active hashrate fraction and peak entity HHI lower bound.",
        &subtitle,
    )?;

    let engine_labels = [
        "E1 DAA",
        "E2 AI/Beta",
        "E3 Routing",
        "E4 Fees",
        "E5 Liq/mNAV",
    ];
    let x_labels: Vec<XTickLabel> = engine_labels
        .iter()
        .enumerate()
        .map(|(i, &lbl)| XTickLabel::centered(((i as f64) + 0.5) / 5.0, String::from(lbl)))
        .collect();
    let h = policy.panel_height_px;
    let w = canvas.plot_w;
    let gw = w / 5.0;
    let bw = (gw * 0.28).min(38.0);

    for (panel_idx, &(est, title)) in estimands.iter().enumerate() {
        let Some(analysis) = ablation.analyses.iter().find(|a| a.estimand == est) else {
            return Err(CliError::Backtest {
                detail: format!("missing ablation analysis for {est:?}"),
            });
        };
        let Some(shapley) = analysis.shapley_effects.as_ref() else {
            return Err(CliError::Backtest {
                detail: String::from(
                    "Shapley attribution plot requires FullFactorial32 ablation design",
                ),
            });
        };
        let mut vals = vec![0.0];
        let mut pairs = Vec::with_capacity(AblationEngineId::ALL.len());
        for eng in AblationEngineId::ALL {
            let Some(sh_entry) = shapley.iter().find(|x| x.engine == eng) else {
                return Err(CliError::Backtest {
                    detail: format!("missing Shapley effect for engine {eng:?} in {est:?}"),
                });
            };
            let Some(loo_entry) = analysis.leave_one_out.iter().find(|x| x.engine == eng) else {
                return Err(CliError::Backtest {
                    detail: format!("missing leave-one-out effect for engine {eng:?} in {est:?}"),
                });
            };
            let phi = sh_entry.shapley_mean;
            let loo = loo_entry.marginal_contribution_mean;
            if !phi.is_finite() || !loo.is_finite() {
                return Err(CliError::Backtest {
                    detail: format!("non-finite ablation effect for engine {eng:?} in {est:?}"),
                });
            }
            vals.push(phi);
            vals.push(loo);
            pairs.push((phi, loo));
        }
        let (lo, hi) = nice_bounds(&vals);
        let (px0, py0) = canvas.draw_panel_frame(&PanelSpec {
            panel_idx,
            panel_title: title,
            y_label: "Attribution",
            y_lo: lo,
            y_hi: hi,
            x_labels: &x_labels,
            y_decimals: 3,
        })?;
        let y_zero = map_linear(0.0, lo, hi, py0 + h, py0);
        let _ = writeln!(
            canvas.buf,
            "  <line x1=\"{}\" y1=\"{}\" x2=\"{}\" y2=\"{}\" stroke=\"{}\" stroke-width=\"{}\" />",
            fmt_coord(px0, dec)?,
            fmt_coord(y_zero, dec)?,
            fmt_coord(px0 + w, dec)?,
            fmt_coord(y_zero, dec)?,
            policy.palette.axis,
            fmt_coord(policy.secondary_stroke_px, 2)?,
        );
        for (i, &(phi, loo)) in pairs.iter().enumerate() {
            let cx = px0 + ((i as f64) + 0.5) * gw;
            draw_proportional_bar(
                &mut canvas.buf,
                cx - bw - 2.0,
                bw,
                phi,
                lo,
                hi,
                py0,
                h,
                y_zero,
                &policy.palette.v2_primary,
                dec,
            )?;
            draw_proportional_bar(
                &mut canvas.buf,
                cx + 2.0,
                bw,
                loo,
                lo,
                hi,
                py0,
                h,
                y_zero,
                &policy.palette.legacy_v1,
                dec,
            )?;
        }
    }

    canvas.draw_legend_rows(&legend_rows)?;
    Ok(canvas.finish())
}

#[allow(clippy::too_many_arguments)]
fn draw_proportional_bar(
    buf: &mut String,
    x: f64,
    bar_w: f64,
    val: f64,
    lo: f64,
    hi: f64,
    py0: f64,
    h: f64,
    y_zero: f64,
    color: &str,
    dec: usize,
) -> Result<(), CliError> {
    if val == 0.0 {
        let _ = writeln!(
            buf,
            "  <line x1=\"{}\" y1=\"{}\" x2=\"{}\" y2=\"{}\" stroke=\"{color}\" stroke-width=\"1.2\" />",
            fmt_coord(x + bar_w * 0.25, dec)?,
            fmt_coord(y_zero, dec)?,
            fmt_coord(x + bar_w * 0.75, dec)?,
            fmt_coord(y_zero, dec)?,
        );
        return Ok(());
    }
    let y_val = map_linear(val, lo, hi, py0 + h, py0);
    let height = (y_val - y_zero).abs();
    let y_top = y_val.min(y_zero);
    if height > 0.0 {
        let _ = writeln!(
            buf,
            "  <rect x=\"{}\" y=\"{}\" width=\"{}\" height=\"{}\" fill=\"{color}\" />",
            fmt_coord(x, dec)?,
            fmt_coord(y_top, dec)?,
            fmt_coord(bar_w, dec)?,
            fmt_coord(height, dec)?,
        );
    }
    Ok(())
}

/// Renders Figure 4 (`fig4-early-warning-timeline.svg`): 3-panel operational early-warning timeline
/// covering Pillar 1 sub-marginal fleet share & hashprice compression, Pillar 2 transient 51%-attack
/// barrier discount, and Pillar 3 corporate treasury gross `mNAV` vs. realized SEC Form `8-K` BTC
/// sale windows (bound to `target_entity_id` when supplied, otherwise the first configured entity).
///
/// # Errors
///
/// Returns [`CliError::InvalidRuntimePolicy`] if `policy` violates color or geometry invariants,
/// or [`CliError::Backtest`] if series are empty, the requested entity is missing, or coordinates
/// are non-finite.
#[allow(clippy::needless_lifetimes)]
pub fn render_fig4_early_warning_timeline_for_entity<'a>(
    #[cfg(not(test))] ew: &'a EarlyWarningReport,
    #[cfg(test)] ew: impl Into<TimelineFigure<'a>>,
    target_entity_id: Option<&str>,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    validate_policy_at_entry(policy)?;
    let ew: TimelineFigure<'a> = ew.into();
    let dec = policy.coordinate_decimals;
    if ew.fleet.is_empty() || ew.attacks.is_empty() {
        return Err(CliError::Backtest {
            detail: String::from("cannot render fig4 with empty early-warning records"),
        });
    }
    let entities = ew.entities;
    let entity = match target_entity_id {
        Some(id) => Some(entities.iter().find(|e| e.entity_id == id).ok_or_else(|| {
            CliError::Backtest {
                detail: format!(
                    "fig4 configured treasury_entity_id `{id}` not found in early-warning report"
                ),
            }
        })?),
        None => entities.first(),
    };
    let dates: Vec<String> = ew.fleet.iter().map(|r| r.date_utc.clone()).collect();
    let expected_date_refs: Vec<&str> = dates.iter().map(String::as_str).collect();
    validate_aligned_series_dates(
        &expected_date_refs,
        ew.attacks.iter().map(|r| r.date_utc.as_str()),
        "pillar2.daily_records",
    )?;
    if let Some(ent) = entity {
        validate_aligned_series_dates(
            &expected_date_refs,
            ent.daily_records.iter().map(|r| r.date_utc.as_str()),
            &format!("pillar3.treasury.{}.daily_records", ent.entity_id),
        )?;
    }
    let plot_w = usable_plot_width_px(policy);
    let x_labels = build_date_ticks(&dates, policy);
    let subtitle = format!(
        "3-pillar early-warning timeline ({} to {}, peak discount {}% on {}, seal {}...)",
        ew.start_date_utc,
        ew.end_date_utc,
        fmt_coord(ew.max_discount * 100.0, 2)?,
        ew.max_discount_date,
        short_digest(ew.seal),
    );
    let legend_items = [
        (
            policy.palette.v2_primary.as_str(),
            "P1 Sub-marginal share",
            false,
        ),
        (
            policy.palette.legacy_v1.as_str(),
            "P2 Attack barrier disc. %",
            false,
        ),
        (policy.palette.positive.as_str(), "P3 Gross mNAV", false),
        (policy.palette.accent_pink.as_str(), "Covenant mNAV", true),
        (
            policy.palette.warning.as_str(),
            "Form 8-K sale window",
            false,
        ),
    ];
    let legend_rows = layout_legend_rows(&legend_items, plot_w, policy.legend_font_px)?;

    let mut canvas = SvgCanvas::new(
        policy,
        3,
        legend_rows.len(),
        "Figure 4: Three-Pillar Operational Early-Warning Timeline",
        "Stacked three-panel timeline showing Pillar 1 sub-marginal fleet share, Pillar 2 transient majority-attack barrier discount, and Pillar 3 corporate treasury gross mNAV against SEC Form 8-K sale windows with gaps across unobserved sessions.",
        &subtitle,
    )?;

    let h = policy.panel_height_px;
    let w = canvas.plot_w;
    let denom = dates.len().saturating_sub(1).max(1) as f64;
    let xs: Vec<f64> = (0..dates.len())
        .map(|i| policy.margin_left_px + (i as f64 / denom) * w)
        .collect();
    let mut date_to_x: BTreeMap<&str, f64> = BTreeMap::new();
    for (idx, d) in dates.iter().enumerate() {
        let Some(&x) = xs.get(idx) else {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from("fig4.date_alignment"),
                detail: format!("missing x coordinate for date index {idx}"),
            });
        };
        if date_to_x.insert(d.as_str(), x).is_some() {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from("fig4.date_alignment"),
                detail: format!("duplicate Pillar 1 date `{d}` in early-warning report"),
            });
        }
    }

    // Panel A: Pillar 1 sub-marginal fleet share (0..1).
    let (_, y0) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 0,
        panel_title: "Panel A: Pillar 1 Sub-Marginal Installed Fleet Share",
        y_label: "Fleet Share",
        y_lo: 0.0,
        y_hi: 1.05,
        x_labels: &x_labels,
        y_decimals: 2,
    })?;
    let mut p1_pts: Vec<Option<(f64, f64)>> = Vec::with_capacity(ew.fleet.len());
    for r in ew.fleet {
        let Some(&x) = date_to_x.get(r.date_utc.as_str()) else {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from("fig4.date_alignment"),
                detail: format!("Pillar 1 date `{}` missing from axis map", r.date_utc),
            });
        };
        p1_pts.push(r.observed_sub_marginal_fleet_share.is_finite().then(|| {
            (
                x,
                map_linear(r.observed_sub_marginal_fleet_share, 0.0, 1.05, y0 + h, y0),
            )
        }));
    }
    canvas.draw_segmented_series(
        &p1_pts,
        &policy.palette.v2_primary,
        policy.primary_stroke_px,
        None,
    )?;

    // Panel B: Pillar 2 transient 51%-attack barrier discount (%).
    let discounts: Vec<f64> = ew
        .attacks
        .iter()
        .map(|r| r.transient_attack_barrier_discount * 100.0)
        .collect();
    let (_, max_disc) = nice_bounds(&discounts);
    let (_, y1) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 1,
        panel_title: "Panel B: Pillar 2 Transient Majority-Attack Barrier Discount (%)",
        y_label: "Discount (%)",
        y_lo: 0.0,
        y_hi: max_disc.max(5.0),
        x_labels: &x_labels,
        y_decimals: 1,
    })?;
    let mut p2_pts: Vec<Option<(f64, f64)>> = Vec::with_capacity(ew.attacks.len());
    for r in ew.attacks {
        let Some(&x) = date_to_x.get(r.date_utc.as_str()) else {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from("fig4.date_alignment"),
                detail: format!("Pillar 2 date `{}` missing from Pillar 1 axis", r.date_utc),
            });
        };
        let d = r.transient_attack_barrier_discount * 100.0;
        p2_pts.push(
            d.is_finite()
                .then(|| (x, map_linear(d, 0.0, max_disc.max(5.0), y1 + h, y1))),
        );
    }
    canvas.draw_segmented_series(
        &p2_pts,
        &policy.palette.legacy_v1,
        policy.primary_stroke_px,
        None,
    )?;

    // Panel C: Pillar 3 corporate treasury gross mNAV + Form 8-K sale window shading.
    let mut mnav_vals = vec![0.5, 1.0];
    let panel_c_title = match entity {
        Some(ent) => {
            mnav_vals.push(ent.covenant_mnav_threshold);
            for rec in &ent.daily_records {
                if let Some(m) = rec.gross_mnav_multiple {
                    mnav_vals.push(m);
                }
            }
            format!(
                "Panel C: Pillar 3 {} (CIK {}) Gross mNAV vs. SEC Form 8-K BTC Sale Windows (shaded)",
                ent.entity_id, ent.issuer_cik
            )
        }
        None => String::from(
            "Panel C: Pillar 3 Corporate Treasury Gross mNAV (no configured entity present)",
        ),
    };
    let (m_lo, m_hi) = nice_bounds(&mnav_vals);
    let (x2, y2) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 2,
        panel_title: &panel_c_title,
        y_label: "Gross mNAV (x)",
        y_lo: m_lo,
        y_hi: m_hi,
        x_labels: &x_labels,
        y_decimals: 2,
    })?;
    if let Some(ent) = entity {
        for win in &ent.sale_windows {
            if let (Some(i0), Some(i1)) = (
                dates.iter().position(|d| d >= &win.start_date_utc),
                dates.iter().rposition(|d| d <= &win.end_date_utc),
            ) && i0 <= i1
                && let (Some(&sx0), Some(&sx_end)) = (xs.get(i0), xs.get(i1))
            {
                let sx1 = (sx_end - sx0).max(3.0);
                let _ = writeln!(
                    canvas.buf,
                    "  <rect x=\"{}\" y=\"{}\" width=\"{}\" height=\"{}\" fill=\"{}\" fill-opacity=\"{}\" />",
                    fmt_coord(sx0, dec)?,
                    fmt_coord(y2, dec)?,
                    fmt_coord(sx1, dec)?,
                    fmt_coord(h, dec)?,
                    policy.palette.warning,
                    fmt_coord(policy.highlight_opacity, 2)?,
                );
            }
        }
        let cov_y = map_linear(ent.covenant_mnav_threshold, m_lo, m_hi, y2 + h, y2);
        let _ = writeln!(
            canvas.buf,
            "  <line x1=\"{}\" y1=\"{}\" x2=\"{}\" y2=\"{}\" stroke=\"{}\" stroke-width=\"{}\" stroke-dasharray=\"4,3\" />",
            fmt_coord(x2, dec)?,
            fmt_coord(cov_y, dec)?,
            fmt_coord(x2 + w, dec)?,
            fmt_coord(cov_y, dec)?,
            policy.palette.accent_pink,
            fmt_coord(policy.secondary_stroke_px, 2)?,
        );
        let mut mnav_pts: Vec<Option<(f64, f64)>> = Vec::with_capacity(ent.daily_records.len());
        for r in &ent.daily_records {
            let Some(&x) = date_to_x.get(r.date_utc.as_str()) else {
                return Err(CliError::InvalidRuntimePolicy {
                    path: String::from("fig4.date_alignment"),
                    detail: format!(
                        "treasury `{}` date `{}` missing from Pillar 1 axis",
                        ent.entity_id, r.date_utc
                    ),
                });
            };
            mnav_pts.push(
                r.gross_mnav_multiple
                    .filter(|m| m.is_finite())
                    .map(|m| (x, map_linear(m, m_lo, m_hi, y2 + h, y2))),
            );
        }
        canvas.draw_segmented_series(
            &mnav_pts,
            &policy.palette.positive,
            policy.primary_stroke_px,
            None,
        )?;
    }

    canvas.draw_legend_rows(&legend_rows)?;
    Ok(canvas.finish())
}

/// Renders Figure 4 (`fig4-early-warning-timeline.svg`) using the first configured corporate
/// treasury entity in `ew` (labeled with its actual `entity_id` and `issuer_cik`).
///
/// # Errors
///
/// Returns [`CliError::InvalidRuntimePolicy`] if `policy` violates color or geometry invariants,
/// or [`CliError::Backtest`] if series are empty or contain non-finite coordinates.
#[allow(clippy::needless_lifetimes)]
pub fn render_fig4_early_warning_timeline<'a>(
    #[cfg(not(test))] ew: &'a EarlyWarningReport,
    #[cfg(test)] ew: impl Into<TimelineFigure<'a>>,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    render_fig4_early_warning_timeline_for_entity(ew, None, policy)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{BacktestPolicy, DEFAULT_BACKTEST_POLICY_REL_PATH};

    fn policy() -> SvgRenderPolicy {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
        BacktestPolicy::load_from_repo(&root, DEFAULT_BACKTEST_POLICY_REL_PATH)
            .unwrap()
            .svg_render
    }

    #[test]
    fn svg_numbers_bounds_and_linear_mapping_are_stable_at_degenerate_spans() {
        assert_eq!(xml_escape("λ<&>\"'"), "λ&lt;&amp;&gt;&quot;&#39;");
        assert_eq!(short_digest("0123456789abcdef"), "0123456789ab");
        assert_eq!(short_digest("abc"), "abc");
        assert_eq!(normalize_zero_str("-".into()), "-");
        for (v, d, s) in [
            (-0.0, 0, "0"),
            (-0.004, 2, "0.00"),
            (-0.006, 2, "-0.01"),
            (13.75, 1, "13.8"),
        ] {
            assert_eq!(fmt_coord(v, d).unwrap(), s);
            assert_eq!(quantize_svg_f64(v, d), s.parse::<f64>().unwrap());
        }
        assert_eq!(quantize_svg_f64(-0.0, 2).to_bits(), 0);
        for v in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert!(matches!(fmt_coord(v, 1), Err(CliError::Backtest { .. })));
            assert_eq!(quantize_svg_f64(v, 1).to_bits(), v.to_bits());
            assert_eq!(nice_bounds(&[v]), (0.0, 1.0));
            assert_eq!(map_linear(3.0, 1.0, v, 4.0, 14.0), 9.0);
        }
        assert_eq!(nice_bounds(&[]), (0.0, 1.0));
        assert_eq!(nice_bounds(&[f64::NAN, 80.0, -20.0, 13.0]), (-26.0, 86.0));
        assert_eq!(nice_bounds(&[-20.0]), (-22.0, -18.0));
        let eps = f64::EPSILON;
        assert_eq!(nice_bounds(&[0.0, eps]), (-0.1, eps + 0.1));
        assert_eq!(map_linear(1.0, 0.0, eps, 5.0, 15.0), 10.0);
        assert_eq!(map_linear(eps, 0.0, 2.0 * eps, 5.0, 15.0), 10.0);
        assert_eq!(map_linear(7.0, 9.0, 1.0, 20.0, 4.0), 16.0);
    }

    #[test]
    fn geometry_checks_accept_thresholds_and_reject_single_violations() {
        let p = SvgRenderPolicy {
            width_px: 360.0,
            margin_left_px: 0.0,
            margin_right_px: 0.0,
            margin_bottom_px: 0.0,
            margin_top_px: 67.0,
            panel_height_px: 120.0,
            panel_gap_px: 33.0,
            x_ticks: 2,
            y_ticks: 2,
            coordinate_decimals: 6,
            band_opacity: 1.0,
            highlight_opacity: 1.0,
            ..policy()
        };
        validate_policy_at_entry(&p).unwrap();
        for (invalid, reason) in [
            (
                SvgRenderPolicy {
                    margin_left_px: -0.1,
                    ..p.clone()
                },
                "non-negative",
            ),
            (
                SvgRenderPolicy {
                    margin_right_px: -0.1,
                    ..p.clone()
                },
                "non-negative",
            ),
            (
                SvgRenderPolicy {
                    margin_top_px: -0.1,
                    ..p.clone()
                },
                "non-negative",
            ),
            (
                SvgRenderPolicy {
                    margin_bottom_px: -0.1,
                    ..p.clone()
                },
                "non-negative",
            ),
            (
                SvgRenderPolicy {
                    panel_gap_px: -0.1,
                    ..p.clone()
                },
                "non-negative",
            ),
            (
                SvgRenderPolicy {
                    tick_font_px: f64::NAN,
                    ..p.clone()
                },
                "finite",
            ),
            (
                SvgRenderPolicy {
                    grid_stroke_px: 0.0,
                    ..p.clone()
                },
                "positive",
            ),
            (
                SvgRenderPolicy {
                    band_opacity: 0.0,
                    ..p.clone()
                },
                "opacities",
            ),
            (
                SvgRenderPolicy {
                    band_opacity: 1.01,
                    ..p.clone()
                },
                "opacities",
            ),
            (
                SvgRenderPolicy {
                    highlight_opacity: 0.0,
                    ..p.clone()
                },
                "opacities",
            ),
            (
                SvgRenderPolicy {
                    highlight_opacity: 1.01,
                    ..p.clone()
                },
                "opacities",
            ),
            (
                SvgRenderPolicy {
                    x_ticks: 1,
                    ..p.clone()
                },
                "ticks",
            ),
            (
                SvgRenderPolicy {
                    y_ticks: 1,
                    ..p.clone()
                },
                "ticks",
            ),
            (
                SvgRenderPolicy {
                    coordinate_decimals: 7,
                    ..p.clone()
                },
                "decimals",
            ),
            (
                SvgRenderPolicy {
                    margin_top_px: 66.99,
                    ..p.clone()
                },
                "margin_top",
            ),
            (
                SvgRenderPolicy {
                    panel_gap_px: 32.99,
                    ..p.clone()
                },
                "panel_gap",
            ),
            (
                SvgRenderPolicy {
                    width_px: 359.99,
                    ..p.clone()
                },
                "plot width",
            ),
            (
                SvgRenderPolicy {
                    panel_height_px: 119.99,
                    ..p.clone()
                },
                "panel_height",
            ),
            (
                SvgRenderPolicy {
                    margin_bottom_px: f64::MAX,
                    ..p.clone()
                },
                "canvas height",
            ),
        ] {
            let err = validate_policy_at_entry(&invalid).unwrap_err();
            assert!(err.to_string().contains(reason), "{err}");
        }
        let mut ticks = SvgRenderPolicy {
            x_ticks: 6,
            tick_font_px: 10.04,
            panel_gap_px: 34.0,
            width_px: 386.0,
            ..p
        };
        validate_policy_at_entry(&ticks).unwrap();
        ticks.width_px = 385.99;
        assert!(
            validate_policy_at_entry(&ticks)
                .unwrap_err()
                .to_string()
                .contains("tick labels")
        );
    }

    #[test]
    fn wrapping_legend_fit_and_record_alignment_handle_exact_limits() {
        assert_eq!(layout_wrapped_title_lines(" \n ", 20.0, 4.0), [""]);
        assert_eq!(
            layout_wrapped_title_lines("αβγδεζ xy a bcdefg", 20.0, 4.0),
            ["αβγδε", "ζ xy", "a", "bcdef", "g"]
        );
        assert_eq!(
            layout_wrapped_title_lines("ab cd e", 20.0, 4.0),
            ["ab cd", "e"]
        );
        assert_eq!(layout_wrapped_title_lines("xy", 0.0, 5.0), ["x", "y"]);
        let items = [("blue", "X", false), ("red", "Y", true)];
        assert!(layout_legend_rows(&[], 1.0, 4.0).unwrap().is_empty());
        assert_eq!(
            layout_legend_rows(&items, 76.0, 4.0).unwrap(),
            [vec![("blue", "X", false, 38.0), ("red", "Y", true, 38.0)]]
        );
        assert_eq!(layout_legend_rows(&items, 38.0, 4.0).unwrap().len(), 2);
        assert!(layout_legend_rows(&items, 37.99, 4.0).is_err());
        assert!(layout_legend_rows(&items, 76.0, f64::INFINITY).is_err());
        let expected = ["a", "b"];
        validate_aligned_series_dates(&expected, expected.into_iter(), "X").unwrap();
        for (actual, reason) in [
            (&["a"][..], "length (1)"),
            (&["a", "b", "c"], "more records"),
            (&["a", "c"], "mismatch at index 1"),
        ] {
            let err =
                validate_aligned_series_dates(&expected, actual.iter().copied(), "X").unwrap_err();
            assert!(err.to_string().contains(reason), "{err}");
        }
    }

    #[test]
    fn tick_anchors_and_span_padding_switch_only_past_inclusive_limits() {
        for (edge, before, after) in [(7.0_f64, "start", "middle"), (93.0, "middle", "end")] {
            let anchor = |x| compute_date_tick_layout(x, 10.0, 100.0, 2).0;
            assert_eq!(anchor(edge.next_down()), before);
            assert_eq!(anchor(edge), "middle");
            assert_eq!(anchor(edge.next_up()), after);
        }
        let eps = f64::EPSILON;
        for span in [eps.next_down(), eps] {
            assert_eq!(map_linear(0.0, span, 0.0, 2.0, 8.0), 5.0);
            assert_eq!(nice_bounds(&[-span, 0.0]), (-span - 0.1, 0.1));
        }
        let span = eps.next_up();
        assert_eq!(map_linear(0.0, span, 0.0, 2.0, 8.0), 8.0);
        assert_eq!(
            nice_bounds(&[-span, 0.0]),
            (-span - span * 0.06, span * 0.06)
        );
    }

    #[test]
    fn coordinate_rounding_strips_only_rounded_negative_zero() {
        let tie = -0.125_f64;
        for (v, expected) in [
            (tie.next_down(), "-0.13"),
            (tie, "-0.12"),
            (tie.next_up(), "-0.12"),
        ] {
            assert_eq!(fmt_coord(v, 2).unwrap(), expected);
        }
        assert_eq!(fmt_coord(-0.5, 0).unwrap(), "0");
        assert_eq!(fmt_coord((-0.5_f64).next_down(), 0).unwrap(), "-1");
        assert_eq!(short_digest("0123456789aλb"), "0123456789aλb");
        assert_eq!(xml_escape("&lt;&&"), "&amp;lt;&amp;&amp;");
    }

    #[test]
    fn date_ticks_anchor_after_quantization_and_preserve_endpoints() {
        for (x, expected) in [
            (0.0, ("start", 2.0, 2.0, 12.0)),
            (7.0, ("middle", 7.0, 2.0, 12.0)),
            (93.0, ("middle", 93.0, 88.0, 98.0)),
            (99.0, ("end", 98.0, 88.0, 98.0)),
        ] {
            assert_eq!(compute_date_tick_layout(x, 10.0, 100.0, 2), expected);
        }
        assert_eq!(compute_date_tick_layout(7.25, 10.5, 100.0, 0).0, "start");
        assert_eq!(compute_date_tick_layout(92.75, 10.5, 100.0, 0).0, "end");
        for decimals in 0..=6 {
            let step = 10_f64.powi(-(decimals as i32));
            let (_, x, left, right) =
                compute_date_tick_layout(100.0, 10.0, 100.0 - step * 0.25, decimals);
            assert_eq!(x, 98.0 - step);
            assert_eq!((left, right), (x - 10.0, x));
        }
        let mut p = policy();
        assert!(build_date_ticks(&[], &p).is_empty());
        let dates = ["a", "b", "c", "d", "e", "f"].map(str::to_owned);
        let one = build_date_ticks(&dates[..1], &p);
        assert_eq!((one[0].x_frac, one[0].text_x), (0.5, Some(502.0)));
        p.x_ticks = 3;
        let ticks = build_date_ticks(&dates, &p);
        assert_eq!(
            ticks
                .iter()
                .map(|t| (t.label.as_str(), t.x_frac))
                .collect::<Vec<_>>(),
            [("a", 0.0), ("d", 0.6), ("f", 1.0)]
        );
        // Force tick thinning with synthetic label widths and exactly eight pixels of clearance.
        p.tick_font_px = 4.0;
        p.width_px = 136.0;
        let ticks = build_date_ticks(&dates[..3], &p);
        assert_eq!(ticks.len(), 3);
        p.width_px = 135.0;
        let ticks = build_date_ticks(&dates[..3], &p);
        assert_eq!(
            ticks.iter().map(|t| t.label.as_str()).collect::<Vec<_>>(),
            ["a", "c"]
        );
        p.width_px = 136.0;
        let ticks = build_date_ticks(&["a".into(), "b".into(), "long".into()], &p);
        assert_eq!(
            ticks.iter().map(|t| t.label.as_str()).collect::<Vec<_>>(),
            ["a", "long"]
        );
    }

    #[test]
    fn canvas_emits_exact_frame_legend_and_gap_separated_paths() {
        let p = policy();
        let mut svg = SvgCanvas::new(&p, 2, 2, "A&B", "<d>", "'s'").unwrap();
        assert_eq!(
            (svg.plot_w, svg.panel_top(1), svg.total_h),
            (848.0, 368.0, 682.0)
        );
        let frame = PanelSpec {
            panel_idx: 1,
            panel_title: "<P>",
            y_label: "a&b",
            y_lo: -3.0,
            y_hi: 7.0,
            x_labels: &[XTickLabel::centered(0.25, "<x>".into())],
            y_decimals: 1,
        };
        assert_eq!(svg.draw_panel_frame(&frame).unwrap(), (78.0, 368.0));
        let rows = layout_legend_rows(
            &[("blue", "X", false), ("red", "Y", true), ("red", "Z", true)],
            76.0,
            4.0,
        )
        .unwrap();
        svg.draw_legend_rows(&rows).unwrap();
        let pts = [(1.0, 2.0), (3.0, 4.0), (5.0, 6.0)];
        let before = svg.buf.len();
        svg.draw_polygon(&pts[..2], "red", 0.5).unwrap();
        svg.draw_polyline(&pts[..1], "red", 1.0, None).unwrap();
        svg.draw_segmented_series(&[None], "red", 2.0, None)
            .unwrap();
        assert_eq!(svg.buf.len(), before);
        svg.draw_polygon(&pts, "red", 0.5).unwrap();
        svg.draw_polyline(&pts[..2], "blue", 1.0, Some("2,2"))
            .unwrap();
        let [a, b, c] = pts.map(Some);
        svg.draw_segmented_series(&[a, b, None, c, None, None, b, a], "red", 2.0, None)
            .unwrap();
        let out = svg.finish();
        for snippet in [
            "viewBox=\"0 0 960.00 682.00\"",
            "A&amp;B",
            "&lt;d&gt;",
            "&#39;s&#39;",
            "&lt;P&gt;",
            "&lt;x&gt;",
            "rotate(-90 24.00 493.00)\">a&amp;b",
            "x1=\"78.00\" y1=\"555.50\" x2=\"926.00\"",
            ">-0.5</text>",
            "x=\"290.00\" y=\"634.00\"",
            "x=\"137.00\" y=\"654.00\"",
            "x=\"99.00\" y=\"670.00\"",
            "<polygon points=\"1.00,2.00 3.00,4.00 5.00,6.00\"",
            "<polyline points=\"1.00,2.00 3.00,4.00\"",
            "M 1.00 2.00 L 3.00 4.00 M 3.00 4.00 L 1.00 2.00",
            "<circle cx=\"5.00\" cy=\"6.00\" r=\"2.20\"",
        ] {
            assert!(out.contains(snippet), "missing {snippet}");
        }
        assert!(out.ends_with("</svg>\n"));
    }

    #[test]
    fn proportional_bars_use_baseline_for_negative_and_zero_values() {
        let mut buf = String::new();
        for v in [2.0, -1.0, 0.0] {
            draw_proportional_bar(
                &mut buf, 3.0, 8.0, v, -4.0, 4.0, 10.0, 80.0, 50.0, "blue", 0,
            )
            .unwrap();
        }
        assert_eq!(
            buf,
            concat!(
                "  <rect x=\"3\" y=\"30\" width=\"8\" height=\"20\" fill=\"blue\" />\n",
                "  <rect x=\"3\" y=\"50\" width=\"8\" height=\"10\" fill=\"blue\" />\n",
                "  <line x1=\"5\" y1=\"50\" x2=\"9\" y2=\"50\" stroke=\"blue\" stroke-width=\"1.2\" />\n"
            )
        );
    }

    #[test]
    fn date_alignment_reports_the_first_divergent_slot_even_on_empty_axes() -> Result<(), CliError>
    {
        let dates = ["2024-02-29", "2024-03-01"];
        validate_aligned_series_dates(&[], std::iter::empty(), "ETF")?;
        validate_aligned_series_dates(&dates, dates.into_iter(), "ETF")?;
        for (axis, actual, reason) in [
            (
                &dates[..0],
                &dates[..1],
                "ETF has more records than Pillar 1 date axis (0 records)",
            ),
            (
                &dates[..],
                &dates[..0],
                "ETF length (0) does not match Pillar 1 date axis (2)",
            ),
            (
                &dates[..],
                &dates[1..],
                "ETF date mismatch at index 0: expected `2024-02-29`, found `2024-03-01`",
            ),
        ] {
            assert!(
                matches!(validate_aligned_series_dates(axis,actual.iter().copied(),"ETF"),Err(CliError::InvalidRuntimePolicy{path,detail}) if path=="fig4.date_alignment" && detail==reason)
            );
        }
        Ok(())
    }

    #[test]
    fn title_layout_counts_unicode_scalars_before_xml_escaping() {
        let text = "λ\t<&\u{2003}ab🚀cdé f";
        assert_eq!(
            layout_wrapped_title_lines(text, 16., 1.),
            ["λ <&", "ab🚀c", "dé f"]
        );
        assert_eq!(
            layout_wrapped_title_lines(text, 16_f64.next_down(), 1.),
            ["λ", "<&", "ab🚀", "cdé", "f"]
        );
        assert_eq!(
            layout_wrapped_title_lines("abcd efghijkl m", 16., 1.),
            ["abcd", "efgh", "ijkl", "m"]
        );
        assert_eq!(layout_wrapped_title_lines("é🚀", -1., 1.), ["é", "🚀"]);
        assert_eq!(xml_escape("λ <&amp;>\"'"), "λ &lt;&amp;amp;&gt;&quot;&#39;");
        assert_eq!(short_digest("0123456789a🚀"), "0123456789a🚀");
    }

    #[test]
    fn reversed_axes_and_half_steps_respect_rounding_and_degenerate_spans() -> Result<(), CliError>
    {
        for sign in [-1., 1.] {
            assert_eq!(map_linear(0., 0., sign * f64::EPSILON, 8., -2.), 3.);
            let span = sign * f64::EPSILON.next_up();
            assert_eq!(map_linear(0., 0., span, 8., -2.), 8.);
            assert_eq!(map_linear(span, 0., span, 8., -2.), -2.);
        }
        assert_eq!(fmt_coord(-0.5, 0)?, "0");
        assert_eq!(fmt_coord((-0.5_f64).next_down(), 0)?, "-1");
        assert_eq!(fmt_coord(-0.125, 2)?, "-0.12");
        assert_eq!(fmt_coord((-0.125_f64).next_down(), 2)?, "-0.13");
        for value in [f64::INFINITY, f64::NEG_INFINITY, f64::NAN] {
            assert!(
                matches!(fmt_coord(value,3),Err(CliError::Backtest{detail}) if detail.contains("non-finite SVG coordinate"))
            );
        }
        Ok(())
    }

    #[test]
    fn wrapped_headers_and_three_legend_rows_expand_canvas_by_exact_line_heights()
    -> Result<(), CliError> {
        let mut p = policy();
        p.width_px = 472.;
        p.x_ticks = 2;
        p.legend_font_px = 6.;
        // 360 px allows 42 title or 58 subtitle characters per line.
        let mut svg = SvgCanvas::new(&p, 3, 3, &"T".repeat(85), "description", &"s".repeat(117))?;
        assert_eq!(
            (svg.panel_top(0), svg.panel_top(2), svg.total_h),
            (133., 729., 1055.)
        );
        svg.draw_legend_rows(&[
            vec![("red", "A&B", false, 40.)],
            vec![("green", "C", true, 40.)],
            vec![("blue", "D", false, 40.)],
        ])?;
        let text = svg.finish();
        let baselines = text
            .lines()
            .filter(|l| l.contains("<text "))
            .map(|l| l.split(" y=\"").nth(1).unwrap().split('"').next().unwrap())
            .collect::<Vec<_>>();
        assert_eq!(
            baselines,
            [
                "25.00", "44.00", "63.00", "80.00", "94.00", "108.00", "1015.00", "1029.00",
                "1043.00"
            ]
        );
        assert!(text.contains(r#"x1="78.00" y1="1025.50" x2="94.00" y2="1025.50" stroke="green" stroke-width="2.00" stroke-dasharray="4,2""#));
        assert!(text.contains(">A&amp;B</text>"));
        Ok(())
    }

    #[test]
    fn frame_clamps_axis_title_and_offsets_tick_text_without_moving_its_mark()
    -> Result<(), CliError> {
        let mut p = policy();
        p.margin_left_px = 20.;
        p.margin_right_px = 40.;
        p.y_ticks = 3;
        let mut svg = SvgCanvas::new(&p, 1, 1, "t", "d", "s")?;
        let mut tick = XTickLabel::centered(0.75, "λ <&>".into());
        tick.text_x = Some(680.25);
        tick.anchor = "end";
        svg.draw_panel_frame(&PanelSpec {
            panel_idx: 0,
            panel_title: "Panel",
            y_label: "Units",
            y_lo: -0.125,
            y_hi: 0.625,
            x_labels: &[tick],
            y_decimals: 3,
        })?;
        let text = svg.finish();
        for (y, value) in [
            ("323.50", "-0.125"),
            ("198.50", "0.250"),
            ("73.50", "0.625"),
        ] {
            assert!(
                text.lines()
                    .any(|line| line.contains(&format!(r#"x="12.00" y="{y}""#))
                        && line.ends_with(&format!(">{value}</text>")))
            );
        }
        for expected in [
            r#"x="20.00" y="62.00""#,
            r#"x1="695.00" y1="320.00" x2="695.00" y2="325.00""#,
            r#"x="680.25" y="336.00" text-anchor="end""#,
            ">λ &lt;&amp;&gt;</text>",
            "rotate(-90 14.00 195.00)",
        ] {
            assert!(text.contains(expected), "{expected}");
        }
        Ok(())
    }

    #[test]
    fn segmented_series_flushes_terminal_singletons_and_uses_minimum_dot_radius()
    -> Result<(), CliError> {
        let p = policy();
        let mut svg = SvgCanvas::new(&p, 1, 0, "t", "d", "s")?;
        svg.draw_segmented_series(
            &[
                None,
                Some((1., 2.)),
                None,
                Some((3., 4.)),
                Some((5., 6.)),
                Some((7., 8.)),
                None,
                Some((9., 10.)),
            ],
            "red",
            0.25,
            Some("1,2"),
        )?;
        let text = svg.finish();
        assert!(text.contains(r#"d="M 3.00 4.00 L 5.00 6.00 L 7.00 8.00" fill="none" stroke="red" stroke-width="0.25" stroke-dasharray="1,2""#));
        assert_eq!(text.matches("<circle ").count(), 2);
        for (x, y) in [(1, 2), (9, 10)] {
            assert!(text.contains(&format!(r#"cx="{x}.00" cy="{y}.00" r="1.80""#)));
        }
        Ok(())
    }

    #[test]
    fn nonfinite_points_fail_in_bands_lines_and_isolated_dots() -> Result<(), CliError> {
        let p = policy();
        let mut svg = SvgCanvas::new(&p, 1, 0, "t", "d", "s")?;
        let before = svg.buf.len();
        let a = (1., 2.);
        for bad in [(f64::NAN, 0.), (0., f64::INFINITY)] {
            assert!(svg.draw_polygon(&[a, a, bad], "red", 1.).is_err());
            assert!(svg.draw_polyline(&[a, bad], "red", 1., None).is_err());
            for pts in [
                [Some(a), Some(bad)],
                [None, Some(bad)],
                [Some(bad), Some(a)],
            ] {
                assert!(svg.draw_segmented_series(&pts, "red", 1., None).is_err());
            }
        }
        assert_eq!(svg.buf.len(), before);
        Ok(())
    }

    #[test]
    fn zero_height_bars_are_omitted_but_signed_zero_draws_a_baseline() -> Result<(), CliError> {
        let mut text = String::new();
        for val in [f64::MIN_POSITIVE, -f64::MIN_POSITIVE, -0.] {
            draw_proportional_bar(&mut text, 12., 20., val, -1., 3., 5., 100., 80., "red", 1)?;
        }
        assert_eq!(
            text.trim(),
            r#"<line x1="17.0" y1="80.0" x2="27.0" y2="80.0" stroke="red" stroke-width="1.2" />"#
        );
        Ok(())
    }

    #[test]
    fn nice_bounds_map_linear_legend_wrap_and_bar_signs() {
        assert_eq!(nice_bounds(&[f64::NAN, f64::INFINITY]), (0.0, 1.0));
        assert_eq!(nice_bounds(&[0.5, 0.5]), (0.4, 0.6)); // lo.abs() < 1.0 uses 1.0 * 0.1
        assert_eq!(nice_bounds(&[10.0, 10.0]), (9.0, 11.0)); // lo.abs() > 1.0 uses 10.0 * 0.1
        assert_eq!(map_linear(5.0, 2.0, 2.0, 10.0, 30.0), 20.0);

        assert_eq!(
            nice_bounds(&[0.0, f64::EPSILON]),
            (-0.1, f64::EPSILON + 0.1)
        );
        assert_eq!(map_linear(0.0, f64::EPSILON, 0.0, 30.0, -10.0), 10.0);
        let items = [("red", "A", false), ("blue", "BC", true)];
        let exact = layout_legend_rows(&items, 80.0, 1.0).unwrap();
        assert_eq!(
            exact,
            vec![vec![("red", "A", false, 38.0), ("blue", "BC", true, 42.0)]]
        );
        assert_eq!(
            layout_legend_rows(&items, 80.0_f64.next_down(), 1.0)
                .unwrap()
                .len(),
            2
        );
        assert_eq!(layout_legend_rows(&items, 42.0, 1.0).unwrap().len(), 2);
        assert!(layout_legend_rows(&items, 42.0_f64.next_down(), 1.0).is_err());
        let rows = layout_legend_rows(
            &[("#000000", "AA", false), ("#111111", "BB", true)],
            60.0,
            10.0,
        )
        .unwrap();
        assert_eq!(rows.len(), 2);
        assert!(layout_legend_rows(&[("#000000", "TOOLONG", false)], 40.0, 10.0).is_err());

        let mut buf = String::new();
        draw_proportional_bar(
            &mut buf, 10.0, 8.0, 0.0, -5.0, 5.0, 0.0, 100.0, 50.0, "#000000", 1,
        )
        .unwrap();
        assert!(buf.contains("<line "), "zero bar must emit line: {buf}");
        let mut pos = String::new();
        draw_proportional_bar(
            &mut pos, 10.0, 8.0, 2.5, -5.0, 5.0, 0.0, 100.0, 50.0, "#111111", 1,
        )
        .unwrap();
        assert!(
            pos.contains("y=\"25.0\""),
            "positive bar top must be y_val: {pos}"
        );
        let mut neg = String::new();
        draw_proportional_bar(
            &mut neg, 10.0, 8.0, -2.5, -5.0, 5.0, 0.0, 100.0, 50.0, "#222222", 1,
        )
        .unwrap();
        assert!(
            neg.contains("y=\"50.0\""),
            "negative bar top must be y_zero: {neg}"
        );
    }

    #[test]
    fn right_tick_adjustment_can_touch_but_not_cross_the_left_edge() {
        // Rounding 99.75 up to 100 puts the right edge beyond the viewport pad.
        // Moving it back one unit is allowed only if the entire label still fits.
        let layout = |label_w| compute_date_tick_layout(101.75, label_w, 101.75, 0);
        assert_eq!(layout(99.0), ("end", 99.0, 0.0, 99.0));
        let wider = 99.0_f64.next_up();
        assert_eq!(layout(wider), ("end", 100.0, 100.0 - wider, 100.0));
    }

    #[test]
    fn date_ticks_nudge_rounded_right_edges_by_one_serialized_unit() {
        for (dec, step) in [1.0, 0.1, 0.01, 0.001, 0.0001, 0.00001, 0.000001]
            .into_iter()
            .enumerate()
        {
            let width = 102.0 - step * 0.25;
            assert_eq!(
                compute_date_tick_layout(50.0, 40.0, width, dec),
                ("middle", 50.0, 30.0, 70.0)
            );
            assert_eq!(
                compute_date_tick_layout(-1.0, 40.0, width, dec),
                ("start", 2.0, 2.0, 42.0)
            );
            let (anchor, x, left, right) = compute_date_tick_layout(width, 40.0, width, dec);
            assert_eq!(anchor, "end");
            assert_eq!(right, 100.0 - step);
            assert_eq!(x, right);
            assert_eq!(left, right - 40.0);
        }
        assert_eq!(
            compute_date_tick_layout(102.0, 40.0, 102.0, 0),
            ("end", 100.0, 60.0, 100.0)
        );
    }

    #[test]
    fn gaps_restart_paths_without_joining_isolated_points() -> Result<(), CliError> {
        let p = policy();
        for dash in [None, Some("4,2")] {
            let mut svg = SvgCanvas::new(&p, 1, 0, "t", "d", "s")?;
            svg.draw_segmented_series(
                &[
                    Some((1., 2.)),
                    Some((3., 4.)),
                    None,
                    Some((5., 6.)),
                    None,
                    None,
                    Some((7., 8.)),
                    Some((9., 10.)),
                ],
                "red",
                2.0,
                dash,
            )?;
            let text = svg.finish();
            let path = text
                .lines()
                .find(|line| line.contains("<path d="))
                .expect("segmented path");
            assert_eq!(path.matches("M ").count(), 2);
            assert_eq!(path.matches("L ").count(), 2);
            assert_eq!(path.contains("stroke-dasharray=\"4,2\""), dash.is_some());
            assert_eq!(text.matches("<circle ").count(), 1);
        }
        Ok(())
    }

    #[test]
    fn date_tick_clamping_single_date_bounds_and_first_tick_preservation() {
        // Wide label near left edge clamps raw_left down to max_x - label_w (98.0 - 90.0 = 8.0).
        assert_eq!(
            compute_date_tick_layout(12.0, 90.0, 100.0, 2),
            ("start", 8.0, 8.0, 98.0)
        );
        // Wide label near right edge clamps raw_right up to min_x + label_w (2.0 + 90.0 = 92.0).
        assert_eq!(
            compute_date_tick_layout(88.0, 90.0, 100.0, 2),
            ("end", 92.0, 2.0, 92.0)
        );

        let mut p = policy();
        p.width_px = 500.0;
        p.margin_left_px = 50.0;
        p.margin_right_px = 50.0;
        p.tick_font_px = 10.0;
        let single = build_date_ticks(&[String::from("2026-02-18")], &p);
        assert_eq!(single.len(), 1);
        let expected_w = 10.0 * (10.0 * SVG_CHAR_WIDTH_FACTOR);
        assert_eq!(single[0].left_x, 250.0 - 0.5 * expected_w);
        assert_eq!(single[0].right_x, 250.0 + 0.5 * expected_w);

        // Narrow plot where last tick overlaps first tick: out[0] must never be popped (`len() > 1`).
        let mut narrow = p;
        narrow.width_px = 120.0;
        narrow.margin_left_px = 20.0;
        narrow.margin_right_px = 20.0;
        narrow.x_ticks = 3;
        let pair = build_date_ticks(
            &[
                String::from("2026-02-18"),
                String::from("2026-07-01"),
                String::from("2026-12-06"),
            ],
            &narrow,
        );
        assert_eq!(pair.len(), 2);
        assert_eq!(pair[0].label, "2026-02-18");
        assert_eq!(pair[1].label, "2026-12-06");
    }

    // Fixed plotting rectangle: x=80..1040 (or 80..560), y=120..344, 280 px per panel.
    // With 6% padding on either side, the raw series span covers exactly 200 px.
    fn figure_policy() -> SvgRenderPolicy {
        SvgRenderPolicy {
            width_px: 1080.0,
            panel_height_px: 224.0,
            margin_left_px: 80.0,
            margin_right_px: 40.0,
            margin_top_px: 120.0,
            margin_bottom_px: 48.0,
            panel_gap_px: 56.0,
            x_ticks: 6,
            y_ticks: 5,
            title_font_px: 15.0,
            subtitle_font_px: 11.0,
            axis_label_font_px: 11.0,
            tick_font_px: 10.0,
            legend_font_px: 10.0,
            annotation_font_px: 9.5,
            primary_stroke_px: 2.0,
            secondary_stroke_px: 1.5,
            grid_stroke_px: 0.8,
            band_opacity: 0.18,
            highlight_opacity: 0.12,
            coordinate_decimals: 2,
            palette: crate::backtest_policy::SvgPalette {
                background: "#FFFFFF".into(),
                surface: "#F8FAFC".into(),
                text: "#0F172A".into(),
                muted_text: "#475569".into(),
                grid: "#CBD5E1".into(),
                axis: "#334155".into(),
                realized: "#000000".into(),
                v2_primary: "#0072B2".into(),
                v2_secondary: "#56B4E9".into(),
                legacy_v1: "#D55E00".into(),
                warning: "#E69F00".into(),
                positive: "#009E73".into(),
                accent_pink: "#CC79A7".into(),
                accent_yellow: "#F0E442".into(),
            },
        }
    }
    fn invalid_policy() -> SvgRenderPolicy {
        SvgRenderPolicy {
            width_px: 0.0,
            ..figure_policy()
        }
    }

    fn assert_invalid_policy(result: Result<String, CliError>) {
        assert!(
            matches!(result, Err(CliError::InvalidRuntimePolicy { path, .. }) if path == "svg_render")
        );
    }

    fn contains(svg: &str, part: &str) {
        assert!(svg.contains(part), "missing SVG fragment: {part}");
    }

    fn text_at(svg: &str, x: f64, y: f64, label: &str) {
        let prefix = format!(r#"<text x="{x:.2}" y="{y:.2}" text-anchor="middle""#);
        let suffix = format!(">{label}</text>");
        assert!(
            svg.lines()
                .any(|line| line.contains(&prefix) && line.ends_with(&suffix)),
            "missing {prefix} ... {suffix}"
        );
    }

    fn rect(svg: &str, x: f64, y: f64, width: f64, height: f64, color: &str) {
        contains(
            svg,
            &format!(
                r#"<rect x="{x:.2}" y="{y:.2}" width="{width:.2}" height="{height:.2}" fill="{color}""#
            ),
        );
    }

    fn horizontal(svg: &str, left: f64, right: f64, y: f64, color: &str, style: &str) {
        contains(
            svg,
            &format!(
                r#"<line x1="{left:.2}" y1="{y:.2}" x2="{right:.2}" y2="{y:.2}" stroke="{color}" stroke-width="{style}" />"#
            ),
        );
    }

    #[test]
    fn figure1_pins_band_order_medians_and_all_six_gap_separated_paths() -> Result<(), CliError> {
        let p = figure_policy();
        let report = HindcastFigure { paths_executed: 37 };
        let mut points = [0, 1, 2, 3, 4].map(|i| DailyTrajectoryPoint {
            date_utc: format!("2026-03-0{}", i + 1),
            realized_hashrate_ehs: [Some(105.), Some(125.), None, Some(170.), Some(175.)][i],
            hindcast_hashrate_q: [
                [100., 145., 180.],
                [110., 150., 190.],
                [120., 155., 200.],
                [130., 160., 195.],
                [140., 165., 185.],
            ][i],
            realized_difficulty_t: [Some(20.), Some(26.), None, Some(34.), Some(40.)][i],
            hindcast_difficulty_q50_t: [24., 27., 29., 32., 36.][i],
            realized_hashprice: [Some(50.), Some(53.), None, Some(66.), Some(70.)][i],
            hindcast_hashprice: [Some(54.), Some(57.), None, Some(63.), Some(68.)][i],
            realized_fee_per_block_btc: [Some(0.1), Some(0.13), None, Some(0.24), Some(0.3)][i],
            hindcast_fee_per_block_btc: [Some(0.12), Some(0.16), None, Some(0.21), Some(0.27)][i],
        });
        let svg = render_fig1_hindcast_trajectories(&points, report, &p)?;
        for part in [
            "Regime 2 conditioned hindcast (M=37 paths, 5 UTC days, 2026-03-01 to 2026-03-05)",
            r##"<polygon points="80.00,172.00 320.00,152.00 560.00,132.00 800.00,142.00 1040.00,162.00 1040.00,252.00 800.00,272.00 560.00,292.00 320.00,312.00 80.00,332.00" fill="#56B4E9" fill-opacity="0.180""##,
            r##"<polyline points="80.00,242.00 320.00,232.00 560.00,222.00 800.00,212.00 1040.00,202.00" fill="none" stroke="#0072B2""##,
            r##"<path d="M 80.00 322.00 L 320.00 282.00 M 800.00 192.00 L 1040.00 182.00" fill="none" stroke="#000000""##,
            r##"<polyline points="80.00,572.00 320.00,542.00 560.00,522.00 800.00,492.00 1040.00,452.00" fill="none" stroke="#CC79A7" stroke-width="2.00" stroke-dasharray="4,2""##,
            r##"<path d="M 80.00 612.00 L 320.00 552.00 M 800.00 472.00 L 1040.00 412.00" fill="none" stroke="#E69F00" stroke-width="1.50" stroke-dasharray="5,3""##,
            r##"<path d="M 80.00 852.00 L 320.00 822.00 M 800.00 762.00 L 1040.00 712.00" fill="none" stroke="#0072B2""##,
            r##"<path d="M 80.00 892.00 L 320.00 862.00 M 800.00 732.00 L 1040.00 692.00" fill="none" stroke="#000000""##,
            r##"<path d="M 80.00 1152.00 L 320.00 1112.00 M 800.00 1062.00 L 1040.00 1002.00" fill="none" stroke="#009E73" stroke-width="2.00" stroke-dasharray="2,2""##,
            r##"<path d="M 80.00 1172.00 L 320.00 1142.00 M 800.00 1032.00 L 1040.00 972.00" fill="none" stroke="#D55E00" stroke-width="1.50" stroke-dasharray="4,2""##,
        ] {
            contains(&svg, part);
        }
        let single = render_fig1_hindcast_trajectories(&points[..1], report, &p)?;
        assert_eq!(single.matches("<circle ").count(), 6);
        assert!(!single.contains("<polygon") && !single.contains("<polyline"));
        assert_invalid_policy(render_fig1_hindcast_trajectories(
            &points,
            report,
            &invalid_policy(),
        ));
        assert!(
            matches!(render_fig1_hindcast_trajectories(&[], report, &p), Err(CliError::Backtest { detail }) if detail.contains("zero daily"))
        );
        points[1].hindcast_hashrate_q[2] = f64::NAN;
        assert!(
            matches!(render_fig1_hindcast_trajectories(&points, report, &p), Err(CliError::Backtest { detail }) if detail.contains("non-finite SVG"))
        );
        Ok(())
    }

    #[test]
    fn figure2_centers_ticks_bars_annotations_and_exceedances_at_both_widths()
    -> Result<(), CliError> {
        let report = ScorecardFigure {
            evaluation_as_of_utc: "2026-03-05T23:59:59Z",
            digest: "abcdef1234567890",
            comparison: &powsec_core::scorecard::ThreeWayBinnedCurveComparison {
                joint_bin_indices: vec![2, 4, 7],
                legacy_equal_bin_rmse: 0.4,
                v2_equal_bin_rmse: 0.28,
                equal_bin_rmse_diff_v2_minus_legacy: -0.12,
                legacy_realized_weighted_rmse: 0.32,
                v2_realized_weighted_rmse: 0.16,
                realized_weighted_rmse_diff_v2_minus_legacy: -0.16,
                legacy_spearman_rank_agreement: Some(-0.2),
                v2_spearman_rank_agreement: Some(0.7),
            },
            exceedances: [
                [0.91, 0.42, 0.02],
                [0.92, 0.43, 0.03],
                [0.93, 0.44, 0.04],
                [0.94, 0.45, 0.05],
                [0.95, 0.46, 0.06],
                [0.96, 0.47, 0.07],
                [0.97, 0.48, 0.08],
                [0.98, 0.49, 0.09],
            ],
        };
        assert_invalid_policy(render_fig2_table3_scorecard_comparison(
            report,
            &invalid_policy(),
        ));
        for (right, centers, bar_w, bar_x, label_x, ticks) in [
            (
                1040.,
                [320., 800.],
                64.,
                [252., 324., 732., 804.],
                [284., 356., 764., 836.],
                [140., 260., 380., 500., 620., 740., 860., 980.],
            ),
            (
                560.,
                [200., 440.],
                57.6,
                [138.4, 204., 378.4, 444.],
                [167.2, 232.8, 407.2, 472.8],
                [110., 170., 230., 290., 350., 410., 470., 530.],
            ),
        ] {
            let p = SvgRenderPolicy {
                width_px: right + 40.,
                ..figure_policy()
            };
            let svg = render_fig2_table3_scorecard_comparison(report, &p)?;
            text_at(&svg, centers[0], 360., "R9 Eq-Bin RMSE");
            text_at(&svg, centers[1], 360., "R9 Wt RMSE");
            for (i, (y, height, annotation, value, color)) in [
                (132.68, 211.32, 127.68, "0.4000", "#D55E00"),
                (196.08, 147.92, 191.08, "0.2800", "#0072B2"),
                (174.94, 169.06, 169.94, "0.3200", "#D55E00"),
                (259.47, 84.53, 254.47, "0.1600", "#0072B2"),
            ]
            .into_iter()
            .enumerate()
            {
                rect(&svg, bar_x[i], y, bar_w, height, color);
                text_at(&svg, label_x[i], annotation, value);
            }
            for label in [
                "q05 exc. (target 0.95)",
                "q95 exc. (target 0.05)",
                "Nominal Targets (0.95, 0.50, 0.05)",
            ] {
                contains(&svg, label);
            }
            for y in [411.2, 512., 612.8] {
                horizontal(
                    &svg,
                    80.,
                    right,
                    y,
                    "#009E73",
                    r#"1.50" stroke-dasharray="5,4"#,
                );
            }
            assert_eq!(svg.matches("<circle ").count(), 24);
            for (i, label) in [
                "R1 Spot",
                "R2 Hash",
                "R2 Diff",
                "R3 Epoch",
                "R4 Fee%",
                "R5 AI Spd",
                "R6 ETF",
                "R7 Basis",
            ]
            .into_iter()
            .enumerate()
            {
                text_at(&svg, ticks[i], 640., label);
                for (offset, first_y, color) in [
                    (-12., 420.16, "#56B4E9"),
                    (0., 529.92, "#0072B2"),
                    (12., 619.52, "#E69F00"),
                ] {
                    let cx = ticks[i] + offset;
                    let cy = first_y - 2.24 * i as f64;
                    contains(
                        &svg,
                        &format!(r#"<circle cx="{cx:.2}" cy="{cy:.2}" r="4.5" fill="{color}""#),
                    );
                }
            }
        }
        Ok(())
    }

    use powsec_core::ablation::{
        EngineAblationMask, EstimandAblationAnalysis, LeaveOneOutEffect, ShapleyEngineEffect,
    };

    fn analysis(estimand: AblationEstimand, pairs: [(f64, f64); 5]) -> EstimandAblationAnalysis {
        let mut leave_one_out = Vec::new();
        let mut shapley = Vec::new();
        for (engine, (phi, loo)) in AblationEngineId::ALL.into_iter().zip(pairs) {
            leave_one_out.push(LeaveOneOutEffect {
                engine,
                ablated_mask: EngineAblationMask::ALL_ENABLED.without(engine),
                ablated_mean: 0.6 - loo,
                marginal_contribution_mean: loo,
                marginal_contribution_se: None,
            });
            shapley.push(ShapleyEngineEffect {
                engine,
                shapley_mean: phi,
                shapley_se: None,
            });
        }
        // Look up by identity, not by position in either effect vector.
        shapley.reverse();
        leave_one_out.rotate_left(2);
        EstimandAblationAnalysis {
            estimand,
            all_disabled_mean: 0.45,
            all_enabled_mean: 0.6,
            total_coupling_effect_mean: 0.15,
            total_coupling_effect_se: None,
            leave_one_out,
            non_additivity_gap_loo: 0.02,
            pairwise_leave_two_out: vec![],
            add_one_in: None,
            non_additivity_gap_add_one: None,
            shapley_effects: Some(shapley),
            shapley_efficiency_residual: None,
            shapley_interactions: None,
        }
    }

    fn effects() -> [EstimandAblationAnalysis; 2] {
        [
            analysis(
                AblationEstimand::MinActiveHashrateFraction,
                [
                    (0.06, -0.01),
                    (-0.04, 0.03),
                    (0., -0.02),
                    (0.04, 0.),
                    (-0.03, 0.05),
                ],
            ),
            analysis(
                AblationEstimand::PeakEntityHhiLb,
                [
                    (-0.14, 0.06),
                    (0.025, -0.08),
                    (-0.05, 0.),
                    (0., 0.035),
                    (-0.11, 0.045),
                ],
            ),
        ]
    }

    fn attribution(analyses: &[EstimandAblationAnalysis]) -> AttributionFigure<'_> {
        AttributionFigure {
            paths_executed: 43,
            coalitions_executed: 32,
            seal: "1234567890abcdef",
            analyses,
        }
    }

    #[test]
    fn figure3_signed_bars_zero_ticks_and_baselines_use_each_panels_scale() -> Result<(), CliError>
    {
        let analyses = effects();
        let report = attribution(&analyses);
        assert_invalid_policy(render_fig3_engine_shapley_attribution(
            report,
            &invalid_policy(),
        ));
        for (right, ticks, bw, lefts, rights) in [
            (
                1040.,
                [176., 368., 560., 752., 944.],
                38.,
                [136., 328., 520., 712., 904.],
                [178., 370., 562., 754., 946.],
            ),
            (
                560.,
                [128., 224., 320., 416., 512.],
                26.88,
                [99.12, 195.12, 291.12, 387.12, 483.12],
                [130., 226., 322., 418., 514.],
            ),
        ] {
            let p = SvgRenderPolicy {
                width_px: right + 40.,
                ..figure_policy()
            };
            let svg = render_fig3_engine_shapley_attribution(report, &p)?;
            // Signed pixel heights are relative to each panel's own zero baseline.
            for (zero, tick_y, heights) in [
                (
                    252.,
                    360.,
                    [
                        (120., -20.),
                        (-80., 60.),
                        (0., -40.),
                        (80., 0.),
                        (-60., 100.),
                    ],
                ),
                (
                    472.,
                    640.,
                    [
                        (-140., 60.),
                        (25., -80.),
                        (-50., 0.),
                        (0., 35.),
                        (-110., 45.),
                    ],
                ),
            ] {
                horizontal(&svg, 80., right, zero, "#334155", "1.50");
                for (i, label) in [
                    "E1 DAA",
                    "E2 AI/Beta",
                    "E3 Routing",
                    "E4 Fees",
                    "E5 Liq/mNAV",
                ]
                .into_iter()
                .enumerate()
                {
                    text_at(&svg, ticks[i], tick_y, label);
                    for (x, height, color) in [
                        (lefts[i], heights[i].0, "#0072B2"),
                        (rights[i], heights[i].1, "#D55E00"),
                    ] {
                        if height == 0. {
                            horizontal(&svg, x + bw / 4., x + 3. * bw / 4., zero, color, "1.2");
                        } else {
                            rect(
                                &svg,
                                x,
                                zero - f64::max(height, 0.),
                                bw,
                                height.abs(),
                                color,
                            );
                        }
                    }
                }
            }
        }
        Ok(())
    }

    #[test]
    fn figure3_rejects_missing_analyses_engines_and_individually_nonfinite_effects() {
        let reject = |rows: &[EstimandAblationAnalysis], message: &str| {
            assert!(
                matches!(render_fig3_engine_shapley_attribution(attribution(rows), &figure_policy()),
                Err(CliError::Backtest { detail }) if detail.contains(message)),
                "expected {message}"
            );
        };
        let mut rows = effects();
        reject(
            &rows[1..],
            "missing ablation analysis for MinActiveHashrateFraction",
        );
        reject(&rows[..1], "missing ablation analysis for PeakEntityHhiLb");
        rows[0].shapley_effects = None;
        reject(&rows, "requires FullFactorial32");
        rows = effects();
        rows[1].shapley_effects.as_mut().unwrap().pop();
        reject(&rows, "missing Shapley effect for engine");
        rows = effects();
        rows[0].leave_one_out.pop();
        reject(&rows, "missing leave-one-out effect for engine");
        rows = effects();
        rows[0].shapley_effects.as_mut().unwrap()[2].shapley_mean = f64::NAN;
        reject(&rows, "non-finite ablation effect");
        rows = effects();
        rows[1].leave_one_out[3].marginal_contribution_mean = f64::INFINITY;
        reject(&rows, "non-finite ablation effect");
    }

    fn empty_continuous_comparison() -> powsec_core::early_warning::ContinuousSeriesComparison {
        powsec_core::early_warning::ContinuousSeriesComparison {
            pair_count: 0,
            quantile_scores: None,
            point_rmse: None,
            mean_signed_error: None,
            spearman_rank_agreement: None,
            newey_west_mse_se: None,
            stationary_bootstrap_mse_se: None,
        }
    }

    fn sample_fleet_row(
        date: &str,
        sub_marginal_share: f64,
    ) -> powsec_core::early_warning::DailyHashpriceCompressionRecord {
        powsec_core::early_warning::DailyHashpriceCompressionRecord {
            date_utc: date.into(),
            equilibrium_hashrate_ehs: 800.0,
            realized_fee_per_block_btc: 0.05,
            observed_equilibrium_hashprice_usd_per_ph_day: 42.0,
            observed_realized_hashprice_usd_per_ph_day: Some(42.0),
            observed_sub_marginal_fleet_share: sub_marginal_share,
            observed_all_in_deficit_fleet_share: sub_marginal_share,
            lowest_cutoff_headroom_ratio: 1.1,
            observed_active_to_equilibrium_phi: Some(0.95),
            available_at_day_close: true,
            warning_active: false,
            retreat_stress_event: false,
            hindcast_equilibrium_hashrate_ehs: 800.0,
            hindcast_fee_per_block_btc: 0.05,
            hindcast_equilibrium_hashprice_usd_per_ph_day: 42.0,
            hindcast_sub_marginal_fleet_share: sub_marginal_share,
            hindcast_inactive_fleet_share: 0.0,
        }
    }

    fn sample_attack_row(
        date: &str,
        discount: f64,
    ) -> powsec_core::early_warning::DailyDilationAttackRecord {
        powsec_core::early_warning::DailyDilationAttackRecord {
            date_utc: date.into(),
            equilibrium_hashrate_ehs: 800.0,
            observed_active_hashrate_ehs: Some(720.0),
            active_to_equilibrium_phi: Some(0.90),
            throughput_dilation_factor: Some(1.11),
            realized_block_interval_dilation: Some(1.11),
            expected_confirmation_latency_seconds: Some(3600.0),
            min_majority_attack_hashrate_ehs: 720.0,
            pre_retarget_equilibrium_attack_hashrate_ehs: 800.0,
            transient_attack_barrier_discount: discount,
            single_regime_expected_attack_hashes: 1.0e22,
            hindcast_active_to_equilibrium_phi: 0.90,
            hindcast_min_majority_attack_hashrate_ehs: 720.0,
            hindcast_idle_solvent_hashrate_ehs: 80.0,
            available_at_day_close: true,
            dilation_warning_active: false,
        }
    }

    fn sample_treasury_entity(
        id: &str,
        cik: &str,
        covenant: f64,
        dates_and_mnav: &[(&str, Option<f64>)],
        windows: &[(&str, &str)],
    ) -> powsec_core::early_warning::CorporateTreasuryEntityEvaluation {
        powsec_core::early_warning::CorporateTreasuryEntityEvaluation {
            entity_id: id.into(),
            issuer_cik: cik.into(),
            covenant_mnav_threshold: covenant,
            liquidation_ltv_threshold: 0.8,
            secured_ltv_liquidation_threshold: 0.9,
            open_equity_sessions: dates_and_mnav.len(),
            closed_equity_days: 0,
            observed_gross_mnav_open_sessions: dates_and_mnav.len(),
            missing_open_session_gross_mnav_count: 0,
            late_after_day_close_count: 0,
            daily_sale_disclosures_present_count: 0,
            daily_records: dates_and_mnav
                .iter()
                .map(
                    |(d, m)| powsec_core::early_warning::DailyTreasuryCascadeRecord {
                        date_utc: (*d).into(),
                        equity_market_open: m.is_some(),
                        gross_mnav_multiple: *m,
                        net_ltv_ratio: Some(0.2),
                        covenant_mnav_breach: Some(false),
                        available_at_day_close: true,
                        covenant_mnav_breach_at_day_close: Some(false),
                        parity_mnav_warning: Some(false),
                        net_ltv_liquidation_breach: Some(false),
                        conjunctive_engine5_mnav_and_ltv_breach: Some(false),
                        known_index_events_count: 0,
                        pending_approved_deletion: false,
                        effective_approved_deletion: false,
                        max_known_assumed_passive_outflow_usd: None,
                        hindcast_gross_mnav_mean: 1.4,
                    },
                )
                .collect(),
            sale_windows: windows
                .iter()
                .enumerate()
                .map(
                    |(idx, (s, e))| powsec_core::early_warning::TreasurySaleWindowEarlyWarning {
                        accession_number: format!("0000000000-26-00000{idx}"),
                        start_date_utc: (*s).into(),
                        end_date_utc: (*e).into(),
                        filing_released_at_ms: 0,
                        disclosed_btc_sold: 100.0,
                        eligible_pre_window_open_sessions: 1,
                        pre_window_min_gross_mnav: Some(1.1),
                        pre_window_max_net_ltv: Some(0.2),
                        preceded_by_covenant_mnav_breach: false,
                        covenant_breach_earliest_lead_days: None,
                        preceded_by_parity_mnav_warning: false,
                        preceded_by_conjunctive_mnav_and_ltv_breach: false,
                        hindcast_window_btc_sold_mean: None,
                    },
                )
                .collect(),
            disclosed_windows_count: windows.len(),
            total_disclosed_btc_sold: 100.0 * windows.len() as f64,
            covenant_warned_windows_count: 0,
            covenant_warned_btc_sold: 0.0,
            covenant_window_recall: None,
            covenant_volume_weighted_recall: None,
            parity_warned_windows_count: 0,
            parity_warned_btc_sold: 0.0,
            parity_volume_weighted_recall: None,
            conjunctive_ltv_warned_windows_count: 0,
            min_observed_gross_mnav: Some(0.5),
            min_observed_gross_mnav_date_utc: Some("2026-03-01".into()),
            max_observed_net_ltv: Some(0.2),
            max_observed_net_ltv_date_utc: Some("2026-03-01".into()),
            hindcast_gross_mnav_comparison: empty_continuous_comparison(),
        }
    }

    #[test]
    fn figure4_pins_three_panel_coordinates_sale_windows_covenant_line_and_entity_selection()
    -> Result<(), CliError> {
        let p = figure_policy();
        let dates = ["2026-03-01", "2026-03-03", "2026-03-05", "2026-03-07"];
        let fleet = [
            sample_fleet_row(dates[0], 0.0),
            sample_fleet_row(dates[1], 0.525),
            sample_fleet_row(dates[2], f64::NAN),
            sample_fleet_row(dates[3], 1.05),
        ];
        // Discounts (%) = [0.0, 10.6, NaN, 20.0] -> nice_bounds max_disc = 21.2 > 5.0.
        let attacks = [
            sample_attack_row(dates[0], 0.0),
            sample_attack_row(dates[1], 0.106),
            sample_attack_row(dates[2], f64::NAN),
            sample_attack_row(dates[3], 0.20),
        ];
        // mNAV range [0.5, 2.5] -> nice_bounds (0.38, 2.62), span = 2.24 across 224 px (100 px / unit).
        let alpha = sample_treasury_entity(
            "alpha-corp",
            "0001050446",
            1.50,
            &[
                (dates[0], Some(0.50)),
                (dates[1], Some(1.50)),
                (dates[2], None),
                (dates[3], Some(2.50)),
            ],
            &[
                ("2026-03-03", "2026-03-05"),
                ("2026-03-07", "2026-03-07"),
                ("2026-03-04", "2026-03-04"),
                ("2026-02-01", "2026-02-10"),
            ],
        );
        let beta = sample_treasury_entity(
            "beta-corp",
            "0001999999",
            1.18,
            &[
                (dates[0], Some(1.50)),
                (dates[1], Some(f64::NAN)),
                (dates[2], Some(0.50)),
                (dates[3], Some(2.50)),
            ],
            &[("2026-03-01", "2026-03-07")],
        );
        let entities = [alpha, beta];
        let fig = TimelineFigure {
            start_date_utc: dates[0],
            end_date_utc: dates[3],
            seal: "abcdef0123456789fedcba",
            max_discount: 0.20,
            max_discount_date: dates[3],
            fleet: &fleet,
            attacks: &attacks,
            entities: &entities,
        };

        assert_invalid_policy(render_fig4_early_warning_timeline(fig, &invalid_policy()));

        let svg = render_fig4_early_warning_timeline(fig, &p)?;
        contains(
            &svg,
            "3-pillar early-warning timeline (2026-03-01 to 2026-03-07, peak discount 20.00% on 2026-03-07, seal abcdef012345...)",
        );
        contains(
            &svg,
            "Panel C: Pillar 3 alpha-corp (CIK 0001050446) Gross mNAV vs. SEC Form 8-K BTC Sale Windows (shaded)",
        );
        // Panel A (y0=120, y0+h=344): (80, 344) -> (400, 232), gap at 720, dot at (1040, 120).
        contains(
            &svg,
            r##"<path d="M 80.00 344.00 L 400.00 232.00" fill="none" stroke="#0072B2" stroke-width="2.00" stroke-linejoin="round" stroke-linecap="round" />"##,
        );
        contains(
            &svg,
            r##"<circle cx="1040.00" cy="120.00" r="2.20" fill="#0072B2" />"##,
        );
        // Panel B (y1=400, y1+h=624, y_hi=21.2): (80, 624) -> (400, 512), gap at 720, dot at (1040, 412.68).
        contains(
            &svg,
            r##"<path d="M 80.00 624.00 L 400.00 512.00" fill="none" stroke="#D55E00" stroke-width="2.00" stroke-linejoin="round" stroke-linecap="round" />"##,
        );
        contains(
            &svg,
            r##"<circle cx="1040.00" cy="412.68" r="2.20" fill="#D55E00" />"##,
        );
        // Panel C (y2=680, y2+h=904, m_lo=0.38, m_hi=2.62): multi-day window width=320, single-day min width=3.
        assert_eq!(
            svg.matches(r##"fill="#E69F00" fill-opacity="0.12""##)
                .count(),
            2
        );
        rect(&svg, 400.0, 680.0, 320.0, 224.0, "#E69F00");
        rect(&svg, 1040.0, 680.0, 3.0, 224.0, "#E69F00");
        contains(
            &svg,
            r##"<line x1="80.00" y1="792.00" x2="1040.00" y2="792.00" stroke="#CC79A7" stroke-width="1.50" stroke-dasharray="4,3" />"##,
        );
        contains(
            &svg,
            r##"<path d="M 80.00 892.00 L 400.00 792.00" fill="none" stroke="#009E73" stroke-width="2.00" stroke-linejoin="round" stroke-linecap="round" />"##,
        );
        contains(
            &svg,
            r##"<circle cx="1040.00" cy="692.00" r="2.20" fill="#009E73" />"##,
        );

        // Explicit second-entity selection + low-discount (< 5%) y_hi=5.0 floor + no-entity fallback.
        // Note beta covenant=1.18 -> m_lo=0.38, m_hi=2.62, (1.18-0.38)/2.24 = 0.80/2.24 -> 904 - 80 = 824.00.
        let low_attacks = [
            sample_attack_row(dates[0], 0.0),
            sample_attack_row(dates[1], 0.025),
            sample_attack_row(dates[2], 0.01),
            sample_attack_row(dates[3], 0.02),
        ];
        let beta_svg = render_fig4_early_warning_timeline_for_entity(
            TimelineFigure {
                attacks: &low_attacks,
                ..fig
            },
            Some("beta-corp"),
            &p,
        )?;
        contains(
            &beta_svg,
            "Panel C: Pillar 3 beta-corp (CIK 0001999999) Gross mNAV vs. SEC Form 8-K BTC Sale Windows (shaded)",
        );
        contains(
            &beta_svg,
            r##"<path d="M 80.00 624.00 L 400.00 512.00 L 720.00 579.20 L 1040.00 534.40" fill="none" stroke="#D55E00" stroke-width="2.00" stroke-linejoin="round" stroke-linecap="round" />"##,
        );
        rect(&beta_svg, 80.0, 680.0, 960.0, 224.0, "#E69F00");
        contains(
            &beta_svg,
            r##"<line x1="80.00" y1="824.00" x2="1040.00" y2="824.00" stroke="#CC79A7" stroke-width="1.50" stroke-dasharray="4,3" />"##,
        );

        let no_ent_svg = render_fig4_early_warning_timeline_for_entity(
            TimelineFigure {
                entities: &[],
                ..fig
            },
            None,
            &p,
        )?;
        contains(
            &no_ent_svg,
            "Panel C: Pillar 3 Corporate Treasury Gross mNAV (no configured entity present)",
        );
        assert!(
            !no_ent_svg
                .contains(r##"stroke="#CC79A7" stroke-width="1.50" stroke-dasharray="4,3""##)
        );
        Ok(())
    }

    #[test]
    fn figure4_rejects_empty_series_unknown_entity_duplicates_and_misaligned_dates() {
        let p = figure_policy();
        let d0 = "2026-03-01";
        let d1 = "2026-03-02";
        let fleet = [sample_fleet_row(d0, 0.2), sample_fleet_row(d1, 0.4)];
        let attacks = [sample_attack_row(d0, 0.05), sample_attack_row(d1, 0.10)];
        let ent = [sample_treasury_entity(
            "alpha",
            "0001050446",
            1.1,
            &[(d0, Some(1.2)), (d1, Some(1.3))],
            &[],
        )];
        let base = TimelineFigure {
            start_date_utc: d0,
            end_date_utc: d1,
            seal: "0123456789abcdef",
            max_discount: 0.10,
            max_discount_date: d1,
            fleet: &fleet,
            attacks: &attacks,
            entities: &ent,
        };

        assert!(matches!(
            render_fig4_early_warning_timeline(TimelineFigure { fleet: &[], ..base }, &p),
            Err(CliError::Backtest { detail }) if detail.contains("empty early-warning")
        ));
        assert!(matches!(
            render_fig4_early_warning_timeline(
                TimelineFigure {
                    attacks: &[],
                    ..base
                },
                &p
            ),
            Err(CliError::Backtest { detail }) if detail.contains("empty early-warning")
        ));
        assert!(matches!(
            render_fig4_early_warning_timeline_for_entity(base, Some("unknown"), &p),
            Err(CliError::Backtest { detail }) if detail.contains("not found")
        ));

        let bad_attacks = [
            sample_attack_row(d0, 0.05),
            sample_attack_row("2026-03-09", 0.10),
        ];
        assert!(matches!(
            render_fig4_early_warning_timeline(
                TimelineFigure {
                    attacks: &bad_attacks,
                    ..base
                },
                &p
            ),
            Err(CliError::InvalidRuntimePolicy { .. })
        ));

        let bad_ent = [sample_treasury_entity(
            "alpha",
            "0001050446",
            1.1,
            &[(d0, Some(1.2))],
            &[],
        )];
        assert!(matches!(
            render_fig4_early_warning_timeline(
                TimelineFigure {
                    entities: &bad_ent,
                    ..base
                },
                &p
            ),
            Err(CliError::InvalidRuntimePolicy { .. })
        ));
    }
}
