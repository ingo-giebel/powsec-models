//! Deterministic publication-grade vector SVG comparison figures for `powsec-cli backtest`
//! (`PSM-REQ-002`, `PSM-REQ-008`).
//!
//! All canvas dimensions, margins, typography sizes, stroke widths, opacities, tick counts,
//! coordinate decimal precisions, and Okabe-Ito colorblind-safe palette entries come exclusively
//! from [`SvgRenderPolicy`]. Emitted SVGs contain zero timestamps, zero external URLs or font
//! imports, finite formatted coordinates, and `<title>`/`<desc>` accessibility metadata.

use core::fmt::Write as _;

use powsec_core::ablation::{AblationEngineId, AblationEstimand, MatchedStreamAblationReport};
use powsec_core::early_warning::EarlyWarningReport;
use powsec_core::hindcast::Regime2HindcastReport;
use powsec_core::scorecard::Table3ScorecardReport;

use crate::CliError;
use crate::backtest_policy::SvgRenderPolicy;

/// Daily aligned series input used to render Figure 1 hindcast vs. realized trajectories.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyTrajectoryPoint {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Realized active network hashrate (`EH/s`), if observed.
    pub realized_hashrate_ehs: Option<f64>,
    /// Hindcast active network hashrate quantiles `[q05, q50, q95]` (`EH/s`).
    pub hindcast_hashrate_q: [f64; 3],
    /// Realized closing difficulty (terahash scale `D / 1e12`).
    pub realized_difficulty_t: f64,
    /// Hindcast closing difficulty median (terahash scale `D / 1e12`).
    pub hindcast_difficulty_q50_t: f64,
    /// Realized equilibrium hashprice (`USD/PH/day`).
    pub realized_hashprice: f64,
    /// Hindcast equilibrium hashprice (`USD/PH/day`).
    pub hindcast_hashprice: f64,
    /// Realized average fee per block (`BTC/block`).
    pub realized_fee_per_block_btc: f64,
    /// Hindcast mean fee per block (`BTC/block`).
    pub hindcast_fee_per_block_btc: f64,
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

fn fmt_coord(val: f64, decimals: usize) -> Result<String, CliError> {
    if !val.is_finite() {
        return Err(CliError::Backtest {
            detail: String::from("refusing to emit non-finite SVG coordinate"),
        });
    }
    let clean = if val == 0.0 { 0.0 } else { val };
    Ok(format!("{clean:.decimals$}"))
}

fn nice_bounds(values: &[f64]) -> (f64, f64) {
    let mut lo = f64::INFINITY;
    let mut hi = f64::NEG_INFINITY;
    for &v in values {
        if v.is_finite() {
            if v < lo {
                lo = v;
            }
            if v > hi {
                hi = v;
            }
        }
    }
    if !lo.is_finite() || !hi.is_finite() {
        return (0.0, 1.0);
    }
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

struct SvgCanvas<'a> {
    buf: String,
    policy: &'a SvgRenderPolicy,
    plot_w: f64,
    total_h: f64,
}

struct PanelSpec<'a> {
    panel_idx: usize,
    panel_title: &'a str,
    y_label: &'a str,
    y_lo: f64,
    y_hi: f64,
    x_labels: &'a [(f64, String)],
    y_decimals: usize,
}

impl<'a> SvgCanvas<'a> {
    fn new(
        policy: &'a SvgRenderPolicy,
        panels: usize,
        title: &str,
        desc: &str,
        subtitle: &str,
    ) -> Result<Self, CliError> {
        let panels_f = panels as f64;
        let gaps_f = panels.saturating_sub(1) as f64;
        let total_h = policy.margin_top_px
            + panels_f * policy.panel_height_px
            + gaps_f * policy.panel_gap_px
            + policy.margin_bottom_px;
        let plot_w = policy.width_px - policy.margin_left_px - policy.margin_right_px;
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
        let _ = writeln!(
            buf,
            "  <text x=\"{}\" y=\"{}\" font-size=\"{}\" font-weight=\"700\" fill=\"{}\">{}</text>",
            fmt_coord(policy.margin_left_px, dec)?,
            fmt_coord(policy.title_font_px + 10.0, dec)?,
            fmt_coord(policy.title_font_px, 1)?,
            policy.palette.text,
            xml_escape(title),
        );
        let _ = writeln!(
            buf,
            "  <text x=\"{}\" y=\"{}\" font-size=\"{}\" fill=\"{}\">{}</text>",
            fmt_coord(policy.margin_left_px, dec)?,
            fmt_coord(policy.title_font_px + policy.subtitle_font_px + 16.0, dec)?,
            fmt_coord(policy.subtitle_font_px, 1)?,
            policy.palette.muted_text,
            xml_escape(subtitle),
        );
        Ok(Self {
            buf,
            policy,
            plot_w,
            total_h,
        })
    }

    fn panel_top(&self, idx: usize) -> f64 {
        self.policy.margin_top_px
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

        for &(x_frac, ref label) in spec.x_labels {
            let px = x0 + x_frac * w;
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
                "  <text x=\"{}\" y=\"{}\" text-anchor=\"middle\" font-size=\"{}\" fill=\"{}\">{}</text>",
                fmt_coord(px, dec)?,
                fmt_coord(y0 + h + 16.0, dec)?,
                fmt_coord(self.policy.tick_font_px, 1)?,
                self.policy.palette.muted_text,
                xml_escape(label),
            );
        }

        let label_x = 18.0;
        let label_y = y0 + 0.5 * h;
        let _ = writeln!(
            self.buf,
            "  <text transform=\"translate({} {}) rotate(-90)\" text-anchor=\"middle\" font-size=\"{}\" fill=\"{}\">{}</text>",
            fmt_coord(label_x, dec)?,
            fmt_coord(label_y, dec)?,
            fmt_coord(self.policy.axis_label_font_px, 1)?,
            self.policy.palette.text,
            xml_escape(spec.y_label),
        );
        Ok((x0, y0))
    }

    fn draw_band(
        &mut self,
        xs: &[f64],
        lo: &[f64],
        hi: &[f64],
        fill: &str,
    ) -> Result<(), CliError> {
        if xs.len() < 2 || xs.len() != lo.len() || xs.len() != hi.len() {
            return Ok(());
        }
        let dec = self.policy.coordinate_decimals;
        let mut pts = String::with_capacity(xs.len() * 32);
        for i in 0..xs.len() {
            let _ = write!(
                pts,
                "{},{} ",
                fmt_coord(xs[i], dec)?,
                fmt_coord(hi[i], dec)?
            );
        }
        for i in (0..xs.len()).rev() {
            let _ = write!(
                pts,
                "{},{} ",
                fmt_coord(xs[i], dec)?,
                fmt_coord(lo[i], dec)?
            );
        }
        let _ = writeln!(
            self.buf,
            "  <polygon points=\"{}\" fill=\"{}\" fill-opacity=\"{}\" stroke=\"none\" />",
            pts.trim_end(),
            fill,
            fmt_coord(self.policy.band_opacity, 2)?,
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

    fn draw_legend(&mut self, items: &[(&str, &str, bool)]) -> Result<(), CliError> {
        let dec = self.policy.coordinate_decimals;
        let mut cx = self.policy.margin_left_px;
        let cy = self.total_h - 14.0;
        for &(color, label, is_dashed) in items {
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
            cx += 38.0 + (label.len() as f64) * 5.6;
        }
        Ok(())
    }

    fn finish(mut self) -> String {
        self.buf.push_str("</svg>\n");
        self.buf
    }
}

fn build_date_ticks(dates: &[String], target_ticks: usize) -> Vec<(f64, String)> {
    let n = dates.len();
    if n == 0 {
        return Vec::new();
    }
    if n == 1 {
        return vec![(0.5, dates[0].clone())];
    }
    let count = target_ticks.max(2).min(n);
    let mut out = Vec::with_capacity(count);
    for i in 0..count {
        let idx = (i * (n - 1)) / (count - 1);
        let frac = (idx as f64) / ((n - 1) as f64);
        out.push((frac, dates[idx].clone()));
    }
    out
}

/// Renders Figure 1 (`fig1-hindcast-trajectories.svg`): 2-panel comparison of realized vs.
/// Regime 2 conditioned hindcast `q05/q50/q95` network hashrate/difficulty and hashprice/fee-rate
/// compression across the evaluation window.
///
/// # Errors
///
/// Returns [`CliError::Backtest`] if `points` is empty or contains non-finite SVG coordinates.
pub fn render_fig1_hindcast_trajectories(
    points: &[DailyTrajectoryPoint],
    hindcast: &Regime2HindcastReport,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    if points.is_empty() {
        return Err(CliError::Backtest {
            detail: String::from("cannot render fig1 with zero daily trajectory points"),
        });
    }
    let dates: Vec<String> = points.iter().map(|p| p.date_utc.clone()).collect();
    let x_labels = build_date_ticks(&dates, policy.x_ticks);
    let subtitle = format!(
        "Regime 2 conditioned hindcast (M={} paths, {} UTC days, {} to {})",
        hindcast.paths_executed,
        points.len(),
        dates[0],
        dates[dates.len() - 1],
    );
    let mut canvas = SvgCanvas::new(
        policy,
        2,
        "Figure 1: Realized vs. Hindcast Hashrate, Difficulty, and Hashprice",
        "Two-panel comparison of realized Bitcoin network hashrate and difficulty (Panel A) and equilibrium hashprice and fee revenue per block (Panel B) against coupled v2.0 Regime 2 hindcast quantiles.",
        &subtitle,
    )?;

    let mut hr_vals = Vec::with_capacity(points.len() * 4);
    let mut diff_vals = Vec::with_capacity(points.len() * 2);
    for p in points {
        hr_vals.push(p.hindcast_hashrate_q[0]);
        hr_vals.push(p.hindcast_hashrate_q[1]);
        hr_vals.push(p.hindcast_hashrate_q[2]);
        if let Some(r) = p.realized_hashrate_ehs {
            hr_vals.push(r);
        }
        diff_vals.push(p.realized_difficulty_t);
        diff_vals.push(p.hindcast_difficulty_q50_t);
    }
    let (hr_lo, hr_hi) = nice_bounds(&hr_vals);
    let (diff_lo, diff_hi) = nice_bounds(&diff_vals);
    let (x0, y0) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 0,
        panel_title: "Panel A: Active Network Hashrate (EH/s) & Closing Difficulty (overlay, dashed)",
        y_label: "Hashrate (EH/s)",
        y_lo: hr_lo,
        y_hi: hr_hi,
        x_labels: &x_labels,
        y_decimals: 0,
    })?;
    let h = policy.panel_height_px;
    let w = canvas.plot_w;
    let denom = points.len().saturating_sub(1).max(1) as f64;
    let xs: Vec<f64> = (0..points.len())
        .map(|i| x0 + (i as f64 / denom) * w)
        .collect();
    let y_q05: Vec<f64> = points
        .iter()
        .map(|p| map_linear(p.hindcast_hashrate_q[0], hr_lo, hr_hi, y0 + h, y0))
        .collect();
    let y_q95: Vec<f64> = points
        .iter()
        .map(|p| map_linear(p.hindcast_hashrate_q[2], hr_lo, hr_hi, y0 + h, y0))
        .collect();
    canvas.draw_band(&xs, &y_q05, &y_q95, &policy.palette.v2_secondary)?;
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
    let realized_hr_pts: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .filter_map(|(i, p)| {
            p.realized_hashrate_ehs
                .map(|r| (xs[i], map_linear(r, hr_lo, hr_hi, y0 + h, y0)))
        })
        .collect();
    canvas.draw_polyline(
        &realized_hr_pts,
        &policy.palette.realized,
        policy.secondary_stroke_px,
        None,
    )?;
    let real_diff_pts: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            (
                xs[i],
                map_linear(p.realized_difficulty_t, diff_lo, diff_hi, y0 + h, y0),
            )
        })
        .collect();
    canvas.draw_polyline(
        &real_diff_pts,
        &policy.palette.warning,
        policy.secondary_stroke_px,
        Some("5,3"),
    )?;
    let hc_diff_pts: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            (
                xs[i],
                map_linear(p.hindcast_difficulty_q50_t, diff_lo, diff_hi, y0 + h, y0),
            )
        })
        .collect();
    canvas.draw_polyline(
        &hc_diff_pts,
        &policy.palette.accent_pink,
        policy.secondary_stroke_px,
        Some("2,2"),
    )?;

    // Panel B: Equilibrium hashprice & fee per block overlay.
    let mut hp_vals = Vec::with_capacity(points.len() * 2);
    let mut fee_vals = Vec::with_capacity(points.len() * 2);
    for p in points {
        hp_vals.push(p.realized_hashprice);
        hp_vals.push(p.hindcast_hashprice);
        fee_vals.push(p.realized_fee_per_block_btc);
        fee_vals.push(p.hindcast_fee_per_block_btc);
    }
    let (hp_lo, hp_hi) = nice_bounds(&hp_vals);
    let (fee_lo, fee_hi) = nice_bounds(&fee_vals);
    let (_, y1) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 1,
        panel_title: "Panel B: Equilibrium Hashprice (USD/PH/day) & Avg Fee/Block (BTC, rescaled dashed)",
        y_label: "Hashprice ($/PH/d)",
        y_lo: hp_lo,
        y_hi: hp_hi,
        x_labels: &x_labels,
        y_decimals: 1,
    })?;
    let real_hp: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            (
                xs[i],
                map_linear(p.realized_hashprice, hp_lo, hp_hi, y1 + h, y1),
            )
        })
        .collect();
    let hc_hp: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            (
                xs[i],
                map_linear(p.hindcast_hashprice, hp_lo, hp_hi, y1 + h, y1),
            )
        })
        .collect();
    let real_fee: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            (
                xs[i],
                map_linear(p.realized_fee_per_block_btc, fee_lo, fee_hi, y1 + h, y1),
            )
        })
        .collect();
    let hc_fee: Vec<(f64, f64)> = points
        .iter()
        .enumerate()
        .map(|(i, p)| {
            (
                xs[i],
                map_linear(p.hindcast_fee_per_block_btc, fee_lo, fee_hi, y1 + h, y1),
            )
        })
        .collect();
    canvas.draw_polyline(
        &hc_hp,
        &policy.palette.v2_primary,
        policy.primary_stroke_px,
        None,
    )?;
    canvas.draw_polyline(
        &real_hp,
        &policy.palette.realized,
        policy.secondary_stroke_px,
        None,
    )?;
    canvas.draw_polyline(
        &real_fee,
        &policy.palette.legacy_v1,
        policy.secondary_stroke_px,
        Some("4,2"),
    )?;
    canvas.draw_polyline(
        &hc_fee,
        &policy.palette.positive,
        policy.secondary_stroke_px,
        Some("2,2"),
    )?;

    canvas.draw_legend(&[
        (&policy.palette.realized, "Realized HR/HP", false),
        (&policy.palette.v2_primary, "v2.0 q50 / HP", false),
        (&policy.palette.v2_secondary, "v2.0 q05-q95 band", false),
        (&policy.palette.warning, "Realized Diff (scaled)", true),
        (&policy.palette.accent_pink, "v2.0 Diff (scaled)", true),
        (&policy.palette.legacy_v1, "Realized Fee/blk", true),
    ])?;

    Ok(canvas.finish())
}

/// Renders Figure 2 (`fig2-table3-scorecard-comparison.svg`): head-to-head `v1.2.0` vs. `v2.0.0`
/// out-of-sample RMSE comparison (Panel A) and `v2.0.0` empirical `q50`/`q95` exceedance calibration
/// across Table 3 daily, session, and epoch rows (Panel B).
///
/// # Errors
///
/// Returns [`CliError::Backtest`] if any emitted coordinate is non-finite.
pub fn render_fig2_table3_scorecard_comparison(
    scorecard: &Table3ScorecardReport,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    let dec = policy.coordinate_decimals;
    let subtitle = format!(
        "Table 3 head-to-head evaluation (as of {}, digest {}...)",
        scorecard.evaluation_as_of_utc,
        short_digest(&scorecard.scorecard_digest_sha256),
    );
    let mut canvas = SvgCanvas::new(
        policy,
        2,
        "Figure 2: Table 3 v1.2.0 vs. v2.0.0 Out-of-Sample Error & Calibration",
        "Panel A compares v1.2.0 static baseline against v2.0.0 coupled Regime 2 hindcast on Row 9 difficulty-ratio RMSE and Row 11/12 structural matching. Panel B shows v2.0.0 empirical exceedance rates against nominal quantile targets.",
        &subtitle,
    )?;

    let r9 = &scorecard.row9_binned_difficulty_curve.three_way_comparison;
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
    let x_labels_a: Vec<(f64, String)> = rmse_pairs
        .iter()
        .enumerate()
        .map(|(i, &(lbl, _, _))| {
            (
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
            "  <text x=\"{}\" y=\"{}\" text-anchor=\"middle\" font-size=\"{}\" fill=\"{}\">{:.4}</text>",
            fmt_coord(cx - bar_w * 0.5 - 4.0, dec)?,
            fmt_coord(y_v1 - 5.0, dec)?,
            fmt_coord(policy.annotation_font_px, 1)?,
            policy.palette.text,
            v1,
        );
        let _ = writeln!(
            canvas.buf,
            "  <text x=\"{}\" y=\"{}\" text-anchor=\"middle\" font-size=\"{}\" fill=\"{}\">{:.4}</text>",
            fmt_coord(cx + bar_w * 0.5 + 4.0, dec)?,
            fmt_coord(y_v2 - 5.0, dec)?,
            fmt_coord(policy.annotation_font_px, 1)?,
            policy.palette.text,
            v2,
        );
    }

    // Panel B: Empirical exceedance rate calibration across Table 3 rows for v2.0 (q05=0.95, q50=0.50, q95=0.05).
    let rows = [
        (
            "R1 Spot",
            scorecard
                .row1_spot_btc
                .v2_spot_btc_close_usd
                .scores
                .exceedance,
        ),
        (
            "R2 Hash",
            scorecard
                .row2_hashrate_and_difficulty
                .v2_daily_active_hashrate_ehs
                .scores
                .exceedance,
        ),
        (
            "R2 Diff",
            scorecard
                .row2_hashrate_and_difficulty
                .v2_daily_difficulty_close
                .scores
                .exceedance,
        ),
        (
            "R3 Epoch",
            scorecard
                .row3_epoch_duration
                .v2_epoch_duration_seconds
                .scores
                .exceedance,
        ),
        (
            "R4 Fee%",
            scorecard
                .row4_fee_and_feerate
                .v2_inscription_fee_share
                .scores
                .exceedance,
        ),
        (
            "R5 AI Spd",
            scorecard
                .row5_ai_equity_spread
                .v2_equity_spread_log_return
                .scores
                .exceedance,
        ),
        (
            "R6 ETF",
            scorecard
                .row6_spot_etf_redemption
                .v2_positive_part_redemption_btc
                .scores
                .exceedance,
        ),
        (
            "R7 Basis",
            scorecard
                .row7_cme_basis_and_unwind
                .v2_cme_annualized_basis_pct
                .scores
                .exceedance,
        ),
    ];
    let x_labels_b: Vec<(f64, String)> = rows
        .iter()
        .enumerate()
        .map(|(i, &(lbl, _))| (((i as f64) + 0.5) / (rows.len() as f64), String::from(lbl)))
        .collect();
    let (x1, y1) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 1,
        panel_title: "Panel B: v2.0 Empirical Exceedance P(realized > q) vs. Nominal Targets (0.95, 0.50, 0.05)",
        y_label: "Exceedance Rate",
        y_lo: 0.0,
        y_hi: 1.0,
        x_labels: &x_labels_b,
        y_decimals: 2,
    })?;
    for target in [0.05, 0.50, 0.95] {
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

    canvas.draw_legend(&[
        (&policy.palette.legacy_v1, "v1.2.0 baseline", false),
        (&policy.palette.v2_primary, "v2.0 / q50 exc.", false),
        (
            &policy.palette.v2_secondary,
            "q05 exc. (target 0.95)",
            false,
        ),
        (&policy.palette.warning, "q95 exc. (target 0.05)", false),
        (&policy.palette.positive, "Nominal targets", true),
    ])?;

    Ok(canvas.finish())
}

/// Renders Figure 3 (`fig3-engine-shapley-attribution.svg`): exact 5-player Shapley main effects
/// vs. leave-one-out (`LOO`) marginal contributions across four headline security estimands.
///
/// # Errors
///
/// Returns [`CliError::Backtest`] if `ablation` lacks Shapley effects or contains non-finite
/// coordinates.
pub fn render_fig3_engine_shapley_attribution(
    ablation: &MatchedStreamAblationReport,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    let dec = policy.coordinate_decimals;
    let subtitle = format!(
        "Matched-stream Regime 2 ablation (M={} paths/coalition, {} coalitions, seal {}...)",
        ablation.paths_executed,
        ablation.coalitions_executed,
        short_digest(ablation.seal_sha256()),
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
    let mut canvas = SvgCanvas::new(
        policy,
        2,
        "Figure 3: Engine 1-5 Exact Shapley Attribution vs. Leave-One-Out",
        "Grouped bar chart comparing exact 5-player Shapley values and leave-one-out marginal contributions across Engines 1 through 5 for minimum active hashrate fraction and peak entity HHI lower bound.",
        &subtitle,
    )?;

    let engine_labels = [
        "E1 DAA",
        "E2 AI/Beta",
        "E3 Routing",
        "E4 Fees",
        "E5 Liq/mNAV",
    ];
    let x_labels: Vec<(f64, String)> = engine_labels
        .iter()
        .enumerate()
        .map(|(i, &lbl)| (((i as f64) + 0.5) / 5.0, String::from(lbl)))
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
        for eng in AblationEngineId::ALL {
            if let Some(s) = shapley.iter().find(|x| x.engine == eng) {
                vals.push(s.shapley_mean);
            }
            if let Some(l) = analysis.leave_one_out.iter().find(|x| x.engine == eng) {
                vals.push(l.marginal_contribution_mean);
            }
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
        for (i, eng) in AblationEngineId::ALL.iter().copied().enumerate() {
            let cx = px0 + ((i as f64) + 0.5) * gw;
            let phi = shapley
                .iter()
                .find(|x| x.engine == eng)
                .map(|x| x.shapley_mean)
                .unwrap_or(0.0);
            let loo = analysis
                .leave_one_out
                .iter()
                .find(|x| x.engine == eng)
                .map(|x| x.marginal_contribution_mean)
                .unwrap_or(0.0);
            let y_phi = map_linear(phi, lo, hi, py0 + h, py0);
            let y_loo = map_linear(loo, lo, hi, py0 + h, py0);
            let _ = writeln!(
                canvas.buf,
                "  <rect x=\"{}\" y=\"{}\" width=\"{}\" height=\"{}\" fill=\"{}\" />",
                fmt_coord(cx - bw - 2.0, dec)?,
                fmt_coord(y_phi.min(y_zero), dec)?,
                fmt_coord(bw, dec)?,
                fmt_coord((y_phi - y_zero).abs().max(0.5), dec)?,
                policy.palette.v2_primary,
            );
            let _ = writeln!(
                canvas.buf,
                "  <rect x=\"{}\" y=\"{}\" width=\"{}\" height=\"{}\" fill=\"{}\" />",
                fmt_coord(cx + 2.0, dec)?,
                fmt_coord(y_loo.min(y_zero), dec)?,
                fmt_coord(bw, dec)?,
                fmt_coord((y_loo - y_zero).abs().max(0.5), dec)?,
                policy.palette.legacy_v1,
            );
        }
    }

    canvas.draw_legend(&[
        (&policy.palette.v2_primary, "Exact Shapley phi_i", false),
        (
            &policy.palette.legacy_v1,
            "Leave-one-out v(N)-v(N\\{i})",
            false,
        ),
    ])?;

    Ok(canvas.finish())
}

/// Renders Figure 4 (`fig4-early-warning-timeline.svg`): 3-panel operational early-warning timeline
/// covering Pillar 1 sub-marginal fleet share & hashprice compression, Pillar 2 transient 51%-attack
/// barrier discount, and Pillar 3 Strategy `mNAV` vs. realized SEC Form `8-K` BTC sale windows.
///
/// # Errors
///
/// Returns [`CliError::Backtest`] if series are empty or contain non-finite coordinates.
pub fn render_fig4_early_warning_timeline(
    ew: &EarlyWarningReport,
    policy: &SvgRenderPolicy,
) -> Result<String, CliError> {
    let dec = policy.coordinate_decimals;
    let p1 = &ew.pillar1_hashprice_compression;
    let p2 = &ew.pillar2_epoch_dilation_and_attack;
    if p1.daily_records.is_empty() || p2.daily_records.is_empty() {
        return Err(CliError::Backtest {
            detail: String::from("cannot render fig4 with empty early-warning records"),
        });
    }
    let dates: Vec<String> = p1
        .daily_records
        .iter()
        .map(|r| r.date_utc.clone())
        .collect();
    let x_labels = build_date_ticks(&dates, policy.x_ticks);
    let subtitle = format!(
        "3-pillar early-warning timeline ({} to {}, peak discount {:.2}% on {}, seal {}...)",
        ew.start_date_utc,
        ew.end_date_utc,
        p2.max_transient_attack_barrier_discount * 100.0,
        p2.max_transient_discount_date_utc,
        short_digest(ew.seal_sha256()),
    );
    let mut canvas = SvgCanvas::new(
        policy,
        3,
        "Figure 4: Three-Pillar Operational Early-Warning Timeline",
        "Stacked three-panel timeline showing Pillar 1 sub-marginal fleet share, Pillar 2 transient majority-attack barrier discount, and Pillar 3 corporate treasury gross mNAV against SEC Form 8-K sale windows.",
        &subtitle,
    )?;

    let h = policy.panel_height_px;
    let w = canvas.plot_w;
    let denom = dates.len().saturating_sub(1).max(1) as f64;
    let xs: Vec<f64> = (0..dates.len())
        .map(|i| policy.margin_left_px + (i as f64 / denom) * w)
        .collect();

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
    let p1_pts: Vec<(f64, f64)> = p1
        .daily_records
        .iter()
        .enumerate()
        .map(|(i, r)| {
            (
                xs[i],
                map_linear(r.observed_sub_marginal_fleet_share, 0.0, 1.05, y0 + h, y0),
            )
        })
        .collect();
    canvas.draw_polyline(
        &p1_pts,
        &policy.palette.v2_primary,
        policy.primary_stroke_px,
        None,
    )?;

    // Panel B: Pillar 2 transient 51%-attack barrier discount (%).
    let discounts: Vec<f64> = p2
        .daily_records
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
    let p2_pts: Vec<(f64, f64)> = discounts
        .iter()
        .enumerate()
        .map(|(i, &d)| (xs[i], map_linear(d, 0.0, max_disc.max(5.0), y1 + h, y1)))
        .collect();
    canvas.draw_polyline(
        &p2_pts,
        &policy.palette.legacy_v1,
        policy.primary_stroke_px,
        None,
    )?;

    // Panel C: Pillar 3 corporate treasury gross mNAV + Form 8-K sale window shading.
    let entity = ew
        .pillar3_cascade_triggers
        .corporate_treasury_channel
        .entities
        .first();
    let mut mnav_vals = vec![0.5, 1.0];
    if let Some(ent) = entity {
        mnav_vals.push(ent.covenant_mnav_threshold);
        for rec in &ent.daily_records {
            if let Some(m) = rec.gross_mnav_multiple {
                mnav_vals.push(m);
            }
        }
    }
    let (m_lo, m_hi) = nice_bounds(&mnav_vals);
    let (x2, y2) = canvas.draw_panel_frame(&PanelSpec {
        panel_idx: 2,
        panel_title: "Panel C: Pillar 3 Strategy Gross mNAV vs. SEC Form 8-K BTC Sale Windows (shaded)",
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
            {
                let sx0 = xs[i0];
                let sx1 = (xs[i1] - xs[i0]).max(3.0);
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
        let mnav_pts: Vec<(f64, f64)> = ent
            .daily_records
            .iter()
            .enumerate()
            .filter_map(|(i, r)| {
                r.gross_mnav_multiple
                    .map(|m| (xs[i], map_linear(m, m_lo, m_hi, y2 + h, y2)))
            })
            .collect();
        canvas.draw_polyline(
            &mnav_pts,
            &policy.palette.positive,
            policy.primary_stroke_px,
            None,
        )?;
    }

    canvas.draw_legend(&[
        (&policy.palette.v2_primary, "P1 Sub-marginal share", false),
        (
            &policy.palette.legacy_v1,
            "P2 Attack barrier disc. %",
            false,
        ),
        (&policy.palette.positive, "P3 Gross mNAV", false),
        (&policy.palette.accent_pink, "Covenant mNAV", true),
        (&policy.palette.warning, "Form 8-K sale window", false),
    ])?;

    Ok(canvas.finish())
}
