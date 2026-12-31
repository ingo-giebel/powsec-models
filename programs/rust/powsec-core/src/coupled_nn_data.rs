//! Prior-session-only feature compression. Execution prices are not inputs.
use crate::{cadence::parse_utc_civil_day, coupled_nn_config::Policy};

/// Computes the 5-minute bar-volume-weighted price proxy `sum(p_k * v_k) / sum(v_k)`
/// (explicitly a bar-volume-weighted typical price proxy, not true tick/USD-turnover VWAP).
/// Returns `None` on empty/mismatched slices, zero total volume, or invalid prices/volumes.
#[must_use]
pub fn bar_volume_weighted_price_proxy(typical_prices: &[f64], bar_volumes: &[f64]) -> Option<f64> {
    if typical_prices.is_empty() || typical_prices.len() != bar_volumes.len() {
        return None;
    }
    let mut weighted_sum = 0.0;
    let mut total_volume = 0.0;
    for (&price, &vol) in typical_prices.iter().zip(bar_volumes) {
        if !price.is_finite() || price <= 0.0 || !vol.is_finite() || vol < 0.0 {
            return None;
        }
        weighted_sum += price * vol;
        total_volume += vol;
    }
    if total_volume > 0.0 && weighted_sum.is_finite() {
        Some(weighted_sum / total_volume)
    } else {
        None
    }
}

#[derive(Clone, Debug)]
struct Row {
    date: String,
    day: i64,
    // [info_cutoff_ts, decision_ts, execution_ts, label_maturity_ts]
    times: [i64; 4],
    // BTC, world, bills: morning, evening, open, high, low, volume; then macro & src_* levels.
    fields: Vec<Option<f64>>,
}

struct PanelData {
    rows: Vec<Row>,
    // True for auxiliary columns prefixed with `src_` representing explicit source/regime IDs.
    aux_is_source_id: Vec<bool>,
}

fn rows(csv: &str) -> Result<PanelData, String> {
    let mut lines = csv.lines();
    let header = lines.next().ok_or("empty panel")?;
    let names: Vec<_> = header.split(',').collect();
    let width = names.len();
    if !(23..=128).contains(&width) || !header.starts_with("date,latest,decision,fill,evening,") {
        return Err("invalid panel header".into());
    }
    for (a, asset) in ["btc", "msci", "tbill"].iter().enumerate() {
        for (j, key) in ["morning", "evening_price", "open", "high", "low", "volume"]
            .iter()
            .enumerate()
        {
            if names[5 + 6 * a + j] != format!("{asset}_{key}") {
                return Err("asset columns out of order".into());
            }
        }
    }
    let aux_is_source_id: Vec<bool> = names[23..].iter().map(|n| n.starts_with("src_")).collect();
    let mut all: Vec<Row> = Vec::new();
    for line in lines {
        let col: Vec<_> = line.split(',').collect();
        if col.len() != width {
            return Err("inconsistent panel width".into());
        }
        let date = col[0].to_owned();
        let day = parse_utc_civil_day(&date).ok_or("invalid panel date")?;
        let mut times = [0i64; 4];
        for (dst, s) in times.iter_mut().zip(&col[1..5]) {
            *dst = s.parse().map_err(|_| "invalid timestamp")?;
        }
        if !times.windows(2).all(|t| t[0] < t[1])
            || times[1..].iter().any(|t| t.div_euclid(86400) != day)
            || all
                .last()
                .is_some_and(|prev| prev.day >= day || prev.times[3] > times[0])
        {
            return Err(format!("noncausal panel row: {date}"));
        }
        let mut fields = Vec::with_capacity(width - 5);
        for (i, s) in col[5..].iter().enumerate() {
            if s.is_empty() {
                fields.push(None);
                continue;
            }
            let v = s.parse::<f64>().map_err(|_| "invalid level")?;
            if !v.is_finite() || (i < 18 && (v < 0. || (i % 6 != 5 && v == 0.))) {
                return Err(format!("invalid price or volume: {date}"));
            }
            fields.push(Some(v));
        }
        all.push(Row {
            date,
            day,
            times,
            fields,
        });
    }
    Ok(PanelData {
        rows: all,
        aux_is_source_id,
    })
}

struct Daily {
    returns: [Option<f64>; 3],
    volume: [Option<f64>; 3],
    range: [Option<f64>; 3],
    draw: [Option<f64>; 3],
    // For macro levels: signed asinh first difference; for `src_*` columns: explicit source ID level.
    aux: Vec<Option<f64>>,
}

fn daily(rows: &[Row], aux_is_source_id: &[bool], i: usize, p: &Policy) -> Daily {
    let row = &rows[i].fields;
    let prior = &rows[i.saturating_sub(1)].fields;
    let ret = |j: usize| Some((row[j]?.ln() - prior[j]?.ln()) * p.return_scale);
    let volume = std::array::from_fn(|a| {
        let j = 6 * a + 5;
        let mut total = 0.;
        let mut count = 0;
        for v in rows[i.saturating_sub(p.volume_lookback)..i]
            .iter()
            .filter_map(|r| r.fields[j])
            .filter(|v| *v > 0.)
        {
            total += v;
            count += 1;
        }
        let now = row[j]?;
        (now > 0. && count > 0).then(|| (now / (total / f64::from(count))).ln())
    });
    let draw = std::array::from_fn(|a| {
        let j = 6 * a + 1;
        let high = rows[(i + 1).saturating_sub(p.drawdown_lookback)..=i]
            .iter()
            .filter_map(|r| r.fields[j])
            .fold(0., f64::max);
        Some(row[j]? / high - 1.)
    });
    let range = std::array::from_fn(|a| {
        Some(
            (row[6 * a + 3]?.ln() - row[6 * a + 4]?.ln()) * p.return_scale
                / (4. * std::f64::consts::LN_2).sqrt(),
        )
    });
    // Signed levels (including negative real yields) use asinh differences;
    // explicit `src_*` source-ID metadata columns preserve their exact level.
    let aux = (18..row.len())
        .enumerate()
        .map(|(k, j)| {
            if aux_is_source_id[k] {
                row[j]
            } else {
                Some(row[j]?.asinh() - prior[j]?.asinh())
            }
        })
        .collect();
    Daily {
        returns: std::array::from_fn(|a| ret(6 * a + 1)),
        volume,
        range,
        draw,
        aux,
    }
}

fn mean(values: impl Iterator<Item = f64>) -> (f64, usize) {
    let (sum, n) = values.fold((0., 0usize), |(s, n), v| (s + v, n + 1));
    (sum / n.max(1) as f64, n)
}

fn correlation(days: &[Daily], a: usize, b: usize) -> f64 {
    let pairs = || {
        days.iter()
            .filter_map(|d| Some((d.returns[a]?, d.returns[b]?)))
    };
    let (mx, _) = mean(pairs().map(|(x, _)| x));
    let (my, _) = mean(pairs().map(|(_, y)| y));
    let (xx, yy, xy) = pairs().fold((0., 0., 0.), |(xx, yy, xy), (x, y)| {
        (
            xx + (x - mx).powi(2),
            yy + (y - my).powi(2),
            xy + (x - mx) * (y - my),
        )
    });
    if xx * yy > 0. {
        xy / (xx * yy).sqrt()
    } else {
        0.
    }
}

fn compress(history: &[Daily], aux_is_source_id: &[bool], p: &Policy) -> Vec<f32> {
    let mut end = history.len();
    let mut x = Vec::new();
    // Mask-only keeps availability masks, observation ages, and explicit `src_*` source IDs
    // with the exact same input width, RNG streams, and graph shape as the full run.
    let mut emit = |v: f64, mask_or_meta: bool| {
        x.push(if p.mask_only && !mask_or_meta {
            0.
        } else {
            v.clamp(-p.feature_limit, p.feature_limit) as f32
        })
    };
    for &len in &p.bucket_lengths_sessions {
        let days = &history[end - len..end];
        end -= len;
        for a in 0..3 {
            let (r, count) = mean(days.iter().filter_map(|d| d.returns[a]));
            let rms = |f: fn(f64) -> f64| {
                mean(
                    days.iter()
                        .filter_map(|d| d.returns[a])
                        .map(|v| f(v).powi(2)),
                )
                .0
                .sqrt()
            };
            let (vol, nv) = mean(days.iter().filter_map(|d| d.volume[a]));
            emit(r, false);
            emit(rms(|v| v), false);
            emit(rms(|v| v.min(0.)), false);
            emit(vol, false);
            emit(
                mean(
                    days.iter()
                        .filter_map(|d| Some(d.volume[a]? * d.returns[a]?)),
                )
                .0,
                false,
            );
            emit(mean(days.iter().filter_map(|d| d.range[a])).0, false);
            emit(mean(days.iter().filter_map(|d| d.draw[a])).0, false);
            emit(count as f64 / len as f64, true);
            emit(nv as f64 / len as f64, true);
            emit(
                days.iter()
                    .rev()
                    .take_while(|d| d.returns[a].is_none())
                    .count() as f64
                    / len as f64,
                true,
            );
        }
        for (a, b) in [(0, 1), (0, 2), (1, 2)] {
            emit(correlation(days, a, b), false);
        }
        for (j, &is_src) in aux_is_source_id.iter().enumerate() {
            let (val, n) = mean(days.iter().filter_map(|d| d.aux[j]));
            emit(val, is_src);
            emit(n as f64 / len as f64, true);
            emit(
                days.iter().rev().take_while(|d| d.aux[j].is_none()).count() as f64 / len as f64,
                true,
            );
        }
    }
    x
}

pub(crate) struct Session {
    pub(crate) date: String,
    // [info_cutoff_ts, decision_ts, execution_ts, label_maturity_ts]
    pub(crate) times: [i64; 4],
    pub(crate) x: Vec<f32>,
    pub(crate) overnight: [f64; 3],
    pub(crate) intraday: [f64; 3],
}

pub(crate) fn prepare(csv: &str, p: &Policy) -> Result<(Vec<Session>, Vec<Session>), String> {
    let panel = rows(csv)?;
    let all = panel.rows;
    let mut train = Vec::new();
    let mut test = Vec::new();
    let depth: usize = p.bucket_lengths_sessions.iter().sum();
    let history: Vec<_> = (0..all.len())
        .map(|i| daily(&all, &panel.aux_is_source_id, i, p))
        .collect();
    for (i, r) in all.iter().enumerate() {
        let dest = if (p.train_start_date..=p.train_end_date).contains(&r.day) {
            &mut train
        } else if (p.test_start_date..=p.test_end_date).contains(&r.day) {
            &mut test
        } else {
            continue;
        };
        if i <= depth {
            return Err(format!(
                "{} requires {} completed levels",
                r.date,
                depth + 1
            ));
        }
        let mut overnight = [1.; 3];
        let mut intraday = [1.; 3];
        for a in 0..3 {
            let get = |v: Option<f64>| {
                v.ok_or_else(|| format!("missing execution mark: {} asset {a}", r.date))
            };
            let morning = get(r.fields[6 * a])?;
            if !dest.is_empty() {
                overnight[a] = morning / get(all[i - 1].fields[6 * a + 1])?;
            }
            intraday[a] = get(r.fields[6 * a + 1])? / morning;
        }
        let x = compress(&history[i - depth..i], &panel.aux_is_source_id, p);
        if !x.iter().all(|v| v.is_finite())
            || intraday
                .iter()
                .chain(&overnight)
                .any(|v| !v.is_finite() || *v <= 0.)
        {
            return Err("invalid features or returns".into());
        }
        dest.push(Session {
            date: r.date.clone(),
            times: r.times,
            x,
            overnight,
            intraday,
        });
    }
    if train.is_empty() || test.is_empty() {
        return Err("empty partition".into());
    }
    if ![
        p.train_start_date,
        p.train_end_date,
        p.test_start_date,
        p.test_end_date,
    ]
    .iter()
    .all(|day| all.iter().any(|r| r.day == *day))
    {
        return Err("missing partition endpoint".into());
    }
    Ok((train, test))
}

#[cfg(test)]
mod tests {
    use super::*;
    const CSV: &str = include_str!("../../../../configuration/fixtures/coupled-nn.csv");

    fn small() -> Policy {
        Policy::parse(include_str!(
            "../../../../configuration/fixtures/coupled-nn-small.json"
        ))
        .unwrap()
    }

    #[test]
    fn bar_volume_weighted_proxy_matches_exact_formula_and_rejects_invalid_bars() {
        // 1 BTC @ 100, 3 BTC @ 110 -> 107.5 (5-minute bar-volume-weighted proxy, not tick VWAP).
        let proxy = bar_volume_weighted_price_proxy(&[100.0, 110.0], &[1.0, 3.0]).unwrap();
        assert!((proxy - 107.5).abs() < 1e-12);
        // Zero-volume bar contributes zero weight; all-zero volume yields None.
        let with_zero =
            bar_volume_weighted_price_proxy(&[100.0, 110.0, 999.0], &[1.0, 3.0, 0.0]).unwrap();
        assert!((with_zero - 107.5).abs() < 1e-12);
        assert!(bar_volume_weighted_price_proxy(&[100.0, 110.0], &[0.0, 0.0]).is_none());
        assert!(bar_volume_weighted_price_proxy(&[], &[]).is_none());
        assert!(bar_volume_weighted_price_proxy(&[100.0], &[1.0, 2.0]).is_none());
        assert!(bar_volume_weighted_price_proxy(&[0.0], &[1.0]).is_none());
        assert!(bar_volume_weighted_price_proxy(&[100.0], &[-1.0]).is_none());
        assert!(bar_volume_weighted_price_proxy(&[100.0, 200.0], &[5.0, -1.0]).is_none());
        assert!(bar_volume_weighted_price_proxy(&[100.0, 200.0], &[1.0, f64::INFINITY]).is_none());
        assert!(bar_volume_weighted_price_proxy(&[f64::NAN], &[1.0]).is_none());
    }

    #[test]
    fn every_impulse_enters_exactly_one_bucket_with_mean_weight() {
        let p = Policy::parse(include_str!(
            "../../../../configuration/coupled-nn-policy.json"
        ))
        .unwrap();
        assert_eq!(
            p.bucket_lengths_sessions,
            [1, 1, 1, 1, 1, 1, 5, 10, 15, 21, 42, 63, 84, 126, 132, 252]
        );
        let mut days: Vec<_> = (0..756)
            .map(|_| Daily {
                returns: [Some(0.); 3],
                volume: [None; 3],
                range: [None; 3],
                draw: [None; 3],
                aux: Vec::new(),
            })
            .collect();
        for asset in 0..3 {
            let mut lag = 0;
            for (b, &n) in p.bucket_lengths_sessions.iter().enumerate() {
                let mut weight_sum = 0.0_f64;
                for _ in 0..n {
                    days[755 - lag].returns[asset] = Some(1.0);
                    let features = compress(&days, &[], &p);
                    for (bucket, block) in features.as_chunks::<33>().0.iter().enumerate() {
                        let expected = if b == bucket { 1.0 / n as f32 } else { 0.0 };
                        assert_eq!(block[10 * asset], expected);
                    }
                    weight_sum += 1.0 / n as f64;
                    days[755 - lag].returns[asset] = Some(0.0);
                    lag += 1;
                }
                assert!((weight_sum - 1.0).abs() < 1e-12);
            }
            assert_eq!(lag, 756);
        }
    }

    #[test]
    fn missing_is_not_zero_and_mask_only_preserves_ages_and_source_ids() {
        let mut p = small();
        let (train, _) = prepare(CSV, &p).unwrap();
        let x = &train[0].x;
        assert_eq!(x[36 + 7], 0.5);
        assert_eq!(x[20 + 7], 1.);
        assert_eq!(x[20], 0.);
        p.mask_only = true;
        let (masked, _) = prepare(CSV, &p).unwrap();
        let m = &masked[0].x;
        assert_eq!(m.len(), x.len());
        assert_ne!(x[0], 0.);
        assert_eq!(m[0], 0.);
        assert_eq!(m[36 + 7], x[36 + 7]);

        // Verify explicit `src_*` source-ID column is preserved in level form and retained in mask_only.
        let mut with_src = String::new();
        for (idx, line) in CSV.lines().enumerate() {
            with_src.push_str(line);
            with_src.push_str(if idx == 0 { ",src_msci\n" } else { ",2\n" });
        }
        p.mask_only = false;
        let (full_src, _) = prepare(&with_src, &p).unwrap();
        p.mask_only = true;
        let (mask_src, _) = prepare(&with_src, &p).unwrap();
        // Last 3 entries of bucket 0 (offset 36..39) are [src_level, availability, age].
        assert_eq!(full_src[0].x[36], 2.0);
        assert_eq!(mask_src[0].x[36], 2.0);
        assert_eq!(mask_src[0].x[0], 0.0);
    }

    #[test]
    fn current_evening_only_affects_tomorrow_and_weekends_compound() {
        let p = small();
        // Open is not the morning execution mark in either partition.
        let fixture = CSV
            .replace("104,109,104", "104,109,103")
            .replace("105,100,105", "105,100,104")
            .replace("109,104,109", "109,104,108");
        let (training, a) = prepare(&fixture, &p).unwrap();
        let (_, b) = prepare(&fixture.replace("107,102,107", "107,115,107"), &p).unwrap();
        let prices = rows(&fixture).unwrap().rows;
        for sessions in [&training, &a] {
            let mut previous: Option<&Row> = None;
            for session in sessions {
                let row = prices.iter().find(|r| r.date == session.date).unwrap();
                for asset in 0..3 {
                    let morning = row.fields[6 * asset].unwrap();
                    let evening = row.fields[6 * asset + 1].unwrap();
                    let overnight =
                        previous.map_or(1.0, |prev| morning / prev.fields[6 * asset + 1].unwrap());
                    assert_eq!(
                        session.overnight[asset], overnight,
                        "{} asset {asset}: overnight must use morning over the previous evening, or one at the partition start",
                        session.date
                    );
                    assert_eq!(
                        session.intraday[asset],
                        evening / morning,
                        "{} asset {asset}: intraday must use evening over morning, not open",
                        session.date
                    );
                }
                previous = Some(row);
            }
        }
        assert_eq!(a[0].x, b[0].x);
        assert_ne!(a[1].x, b[1].x);
        assert_eq!(a[2].overnight[0], 109. / 113.);
        assert!((a[2].overnight[0] * a[2].intraday[0] - 104. / 113.).abs() < 1e-14);
    }

    #[test]
    fn rejects_invalid_clocks_gaps_fields_levels_and_history() {
        let mut p = small();
        for (from, to) in [
            ("btc_morning", "wrong"),
            ("2019-12-20", "not-a-date"),
            ("1576850000", "oops"),
            ("1576850000", "1576852000"),
            ("1577059199", "1576799999"),
            ("1576874000", "1576974000"),
            ("104,109,104", "0,109,104"),
            ("104,109,104", "104,NaN,104"),
            ("104,109,104", ",109,104"),
            ("104,109,104", "104,bad,104"),
            ("104,109,104", "109,104"),
            ("104,109,104", "1e-310,109,104"),
        ] {
            assert!(prepare(&CSV.replace(from, to), &p).is_err(), "{from}");
        }
        for bad in ["", "header", CSV.lines().next().unwrap()] {
            assert!(prepare(bad, &p).is_err());
        }
        p.test_end_date += 1;
        assert!(prepare(CSV, &p).is_err());
        p.bucket_lengths_sessions.push(1);
        assert!(prepare(CSV, &p).err().unwrap().contains("levels"));
    }

    #[test]
    fn clock_equality_and_zero_volume_are_valid() {
        let p = small();
        // The cutoff of 2019-12-24 may equal the previous evening.
        let equal = CSV.replace("1577145599", "1577133200");
        assert_ne!(equal, CSV);
        assert!(prepare(&equal, &p).is_ok());
        let zero = CSV.replace(",94,4,", ",94,0,");
        assert_ne!(zero, CSV);
        assert!(prepare(&zero, &p).is_ok());
    }

    #[test]
    fn single_session_drawdown_window_is_zero() {
        let mut p = small();
        p.drawdown_lookback = 1;
        let panel = rows(CSV).unwrap();
        for i in 1..panel.rows.len() {
            assert_eq!(
                daily(&panel.rows, &panel.aux_is_source_id, i, &p).draw[0],
                Some(0.0)
            );
        }
    }

    #[test]
    fn panel_header_level_volume_correlation_age_and_partition_boundaries() {
        let p = small();
        let header = CSV.lines().next().unwrap();
        let first_row = CSV.lines().nth(1).unwrap();

        // Width ceiling (128 ok, 129 err) and prefix check with valid width (24 cols).
        let extra_104: String = (0..104).map(|k| format!(",aux_{k}")).collect();
        let vals_104 = ",0".repeat(104);
        assert!(rows(&format!("{header}{extra_104}\n{first_row}{vals_104}\n")).is_ok());
        let extra_105: String = (0..105).map(|k| format!(",aux_{k}")).collect();
        let vals_105 = ",0".repeat(105);
        assert_eq!(
            rows(&format!("{header}{extra_105}\n{first_row}{vals_105}\n")).err(),
            Some(String::from("invalid panel header"))
        );
        let bad_prefix = CSV.replacen("date,latest,", "wrong,latest,", 1);
        assert_eq!(
            rows(&bad_prefix).err(),
            Some(String::from("invalid panel header"))
        );

        // Non-execution asset price/volume guards (`btc_open` at field index 2, `btc_volume` at 5).
        for bad_slice in [
            ",0,114,94,4,",
            ",-1,114,94,4,",
            ",inf,114,94,4,",
            ",104,114,94,-1,",
        ] {
            let mutated = CSV.replacen(",104,114,94,4,", bad_slice, 1);
            assert!(
                rows(&mutated)
                    .err()
                    .is_some_and(|e| e.contains("invalid price or volume")),
                "expected rejection for {bad_slice}"
            );
            assert!(prepare(&mutated, &p).is_err());
        }

        // Auxiliary macro columns at field indices >= 18 (including index 19) permit signed <= 0 levels.
        let mut two_aux = String::new();
        for (idx, line) in CSV.lines().enumerate() {
            two_aux.push_str(line);
            if idx == 0 {
                two_aux.push_str(",real_yield\n");
            } else if idx % 2 == 0 {
                two_aux.push_str(",-0.75\n");
            } else {
                two_aux.push_str(",0.0\n");
            }
        }
        assert!(prepare(&two_aux, &p).is_ok());

        // Zero-volume sessions yield None today and are excluded from the positive-volume lookback mean.
        let zero_vol_csv = CSV
            .replacen(",91,1,", ",91,0,", 1)
            .replacen(",92,2,", ",92,4,", 1)
            .replacen(",93,3,", ",93,4,", 1);
        let zero_panel = rows(&zero_vol_csv).unwrap();
        assert_eq!(
            daily(&zero_panel.rows, &zero_panel.aux_is_source_id, 1, &p).volume[0],
            None
        );
        let vol_day3 = daily(&zero_panel.rows, &zero_panel.aux_is_source_id, 3, &p).volume[0]
            .expect("positive volume with positive history");
        assert!(
            vol_day3.abs() < 1.0e-12,
            "zero prior volume must not dilute positive lookback mean: got {vol_day3}"
        );
        // Today's volume exactly `0.0` yields `None` even though the lookback window holds a
        // positive volume (`count > 0`): the strict `now > 0.0` guard must reject it instead of
        // returning `ln(0 / mean) == -inf`.
        let zero_today_csv = CSV.replacen(",92,2,", ",92,0,", 1);
        let zero_today_panel = rows(&zero_today_csv).unwrap();
        assert_eq!(
            daily(
                &zero_today_panel.rows,
                &zero_today_panel.aux_is_source_id,
                2,
                &p
            )
            .volume[0],
            None
        );

        // Two-pass centered correlation preserves unit correlation under large mean offsets.
        let shifted_days: Vec<Daily> = [0.1, 0.2, 0.4]
            .into_iter()
            .map(|d| Daily {
                returns: [Some(1.0e9 + d), Some(2.0e9 + 2.0 * d), None],
                volume: [None; 3],
                range: [None; 3],
                draw: [None; 3],
                aux: Vec::new(),
            })
            .collect();
        let corr = correlation(&shifted_days, 0, 1);
        assert!((corr - 1.0).abs() < 1.0e-12, "corr={corr}");

        // Trailing missingness age divides count by bucket length (1 / 2 = 0.5, distinct from * and %).
        let age_days = vec![
            Daily {
                returns: [Some(0.1), Some(0.0), Some(0.0)],
                volume: [None; 3],
                range: [None; 3],
                draw: [None; 3],
                aux: vec![Some(0.2)],
            },
            Daily {
                returns: [None, Some(0.0), Some(0.0)],
                volume: [None; 3],
                range: [None; 3],
                draw: [None; 3],
                aux: vec![None],
            },
            Daily {
                returns: [Some(0.3), Some(0.0), Some(0.0)],
                volume: [None; 3],
                range: [None; 3],
                draw: [None; 3],
                aux: vec![Some(0.4)],
            },
        ];
        let age_features = compress(&age_days, &[false], &p);
        // Bucket 0 (`len = 1`) occupies 36 entries (`0..36`); bucket 1 (`len = 2`) starts at 36.
        assert_eq!(age_features[36 + 9], 0.5);
        assert_eq!(age_features[36 + 35], 0.5);

        // Single-session bucket depth (`depth = 1`) slices `history[i - 1..i]` cleanly.
        let mut p_depth1 = small();
        p_depth1.bucket_lengths_sessions = vec![1];
        let (tr_d1, te_d1) = prepare(CSV, &p_depth1).unwrap();
        assert_eq!(tr_d1[0].x.len(), 36);
        assert!(!te_d1.is_empty());

        // Disjoint empty train-only and empty test-only partitions both report `"empty partition"`.
        let mut p_empty_train = small();
        p_empty_train.train_start_date = parse_utc_civil_day("2019-12-01").unwrap();
        p_empty_train.train_end_date = parse_utc_civil_day("2019-12-02").unwrap();
        assert_eq!(
            prepare(CSV, &p_empty_train).err().as_deref(),
            Some("empty partition")
        );

        let mut p_empty_test = small();
        p_empty_test.test_start_date = parse_utc_civil_day("2020-02-01").unwrap();
        p_empty_test.test_end_date = parse_utc_civil_day("2020-02-02").unwrap();
        assert_eq!(
            prepare(CSV, &p_empty_test).err().as_deref(),
            Some("empty partition")
        );
    }
}
