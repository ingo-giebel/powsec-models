//! Prior-session-only feature compression. Execution prices are not inputs.
use crate::{cadence::parse_utc_civil_day, coupled_nn_config::Policy};

#[derive(Clone, Debug)]
struct Row {
    date: String,
    day: i64,
    times: [i64; 4],
    // BTC, world, bills: morning, evening, open, high, low, volume; then macro levels.
    fields: Vec<Option<f64>>,
}

fn rows(csv: &str) -> Result<Vec<Row>, String> {
    let mut lines = csv.lines();
    let header = lines.next().ok_or("empty panel")?;
    let width = header.split(',').count();
    if !(23..=128).contains(&width) || !header.starts_with("date,latest,decision,fill,evening,") {
        return Err("invalid panel header".into());
    }
    let names: Vec<_> = header.split(',').collect();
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
        let mut fields = Vec::new();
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
    Ok(all)
}

struct Daily {
    returns: [Option<f64>; 3],
    volume: [Option<f64>; 3],
    range: [Option<f64>; 3],
    draw: [Option<f64>; 3],
    changes: Vec<Option<f64>>,
}

fn daily(rows: &[Row], i: usize, p: &Policy) -> Daily {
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
    // Signed levels (including negative real yields) cannot use ordinary logs.
    let changes = (18..row.len())
        .map(|j| Some(row[j]?.asinh() - prior[j]?.asinh()))
        .collect();
    Daily {
        returns: std::array::from_fn(|a| ret(6 * a + 1)),
        volume,
        range,
        draw,
        changes,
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

fn compress(history: &[Daily], p: &Policy) -> Vec<f32> {
    let mut end = history.len();
    let mut x = Vec::new();
    // Mask-only keeps exactly the same shape, random stream and graph as the full run.
    let mut emit = |v: f64, mask: bool| {
        x.push(if p.mask_only && !mask {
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
        for j in 0..days[0].changes.len() {
            let (change, n) = mean(days.iter().filter_map(|d| d.changes[j]));
            emit(change, false);
            emit(n as f64 / len as f64, true);
            emit(
                days.iter()
                    .rev()
                    .take_while(|d| d.changes[j].is_none())
                    .count() as f64
                    / len as f64,
                true,
            );
        }
    }
    x
}

pub(crate) struct Session {
    pub(crate) date: String,
    pub(crate) times: [i64; 4],
    pub(crate) x: Vec<f32>,
    pub(crate) overnight: [f64; 3],
    pub(crate) intraday: [f64; 3],
}

pub(crate) fn prepare(csv: &str, p: &Policy) -> Result<(Vec<Session>, Vec<Session>), String> {
    let all = rows(csv)?;
    let mut train = Vec::new();
    let mut test = Vec::new();
    let depth: usize = p.bucket_lengths_sessions.iter().sum();
    let history: Vec<_> = (0..all.len()).map(|i| daily(&all, i, p)).collect();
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
        let x = compress(&history[i - depth..i], p);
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
    fn every_impulse_enters_exactly_one_bucket_with_mean_weight() {
        let p = Policy::parse(include_str!(
            "../../../../configuration/coupled-nn-policy.json"
        ))
        .unwrap();
        let mut days: Vec<_> = (0..756)
            .map(|_| Daily {
                returns: [Some(0.); 3],
                volume: [None; 3],
                range: [None; 3],
                draw: [None; 3],
                changes: Vec::new(),
            })
            .collect();
        let mut lag = 0;
        for (b, &n) in p.bucket_lengths_sessions.iter().enumerate() {
            for _ in 0..n {
                days[755 - lag].returns[0] = Some(1.);
                let features = compress(&days, &p);
                for (bucket, block) in features.as_chunks::<33>().0.iter().enumerate() {
                    assert_eq!(block[0], if b == bucket { 1. / n as f32 } else { 0. });
                }
                days[755 - lag].returns[0] = Some(0.);
                lag += 1;
            }
        }
        assert_eq!(lag, 756);
    }
    #[test]
    fn missing_is_not_zero_and_mask_only_preserves_ages() {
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
    }
    #[test]
    fn current_evening_only_affects_tomorrow_and_weekends_compound() {
        let p = small();
        let (_, a) = prepare(CSV, &p).unwrap();
        let (_, b) = prepare(&CSV.replace("107,102,107", "107,115,107"), &p).unwrap();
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
}
