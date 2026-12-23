// Contract source: concept/CONCEPT.md
//! M3.2 daily empirical evaluation series loaders for Tables 1, 2, 3, 4, and 6 across both
//! frozen manifests (`empirical-v1-cutoff-20260217` and `empirical-m3-eval-20261206-r2`).

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use powsec_core::alignment::{KeyedForecast, align_released_observations};
use powsec_core::cadence::{
    CadenceKind, SessionCalendarSlot, UtcDailyGridSlot, verify_active_session_cadence,
    verify_utc_daily_cadence,
};
use powsec_core::dataset::{
    CorporateTreasuryDailyKey, DatasetVerificationPolicy, MinerEquityDailyKey, MinerTicker,
    load_verified_btc_spot_and_ai_index_daily, load_verified_corporate_treasury_daily_mnav,
    load_verified_daily_chain_stats, load_verified_daily_pool_snapshots,
    load_verified_etf_and_cme_flows, load_verified_public_miner_equity_series,
};

const EX_ANTE_MANIFEST: &str = "data/empirical-v1-cutoff-20260217-manifest.json";
const EVAL_MANIFEST: &str = "data/empirical-m3-eval-20261206-r2-manifest.json";
const ACCEPTED_EVAL_MANIFEST: &str = "data/empirical-m3-eval-20261206-manifest.json";
const POST_CUTOFF_START: &str = "2026-02-18";
const EVAL_END: &str = "2026-12-06";
const EX_ANTE_CUTOFF_MS: i64 = 1_771_372_799_000;
const EVAL_CUTOFF_MS: i64 = 1_796_601_599_000;

fn repo_root() -> Result<PathBuf, Box<dyn std::error::Error>> {
    Ok(Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../..")
        .canonicalize()?)
}

fn verification_policy() -> DatasetVerificationPolicy {
    DatasetVerificationPolicy {
        max_json_depth: 32,
        signaling_share_abs_tol: 1.0e-6,
    }
}

fn is_post_cutoff(date_utc: &str) -> bool {
    (POST_CUTOFF_START..=EVAL_END).contains(&date_utc)
}

#[test]
fn frozen_manifests_load_all_five_daily_series_with_exact_counts_and_calendar_parity()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root()?;
    let policy = verification_policy();

    // Ex-ante vintage (2026-02-17T23:59:59Z)
    let ex_t1 = load_verified_daily_chain_stats(&root, EX_ANTE_MANIFEST, &policy)?;
    let ex_t2 = load_verified_btc_spot_and_ai_index_daily(&root, EX_ANTE_MANIFEST, &policy)?;
    let ex_t3 = load_verified_public_miner_equity_series(&root, EX_ANTE_MANIFEST, &policy)?;
    let ex_t4 = load_verified_daily_pool_snapshots(&root, EX_ANTE_MANIFEST, &policy)?;
    let ex_t5 = load_verified_etf_and_cme_flows(&root, EX_ANTE_MANIFEST, &policy)?;
    let ex_t6 = load_verified_corporate_treasury_daily_mnav(&root, EX_ANTE_MANIFEST, &policy)?;

    assert_eq!(ex_t1.len(), 1_144);
    assert_eq!(ex_t2.daily_observations.len(), 1_144);
    assert_eq!(ex_t2.index_definition.constituents.len(), 10);
    assert_eq!(ex_t3.calibrated_betas.len(), 9);
    assert_eq!(ex_t3.daily_equity_returns.len(), 10_296);
    assert_eq!(ex_t4.daily_pool_snapshots.len(), 1_144);
    assert_eq!(ex_t5.len(), 769);
    assert_eq!(ex_t6.index_events.len(), 3);
    assert_eq!(ex_t6.daily_mnav.len(), 1_144);
    assert_eq!(
        ex_t6
            .daily_mnav
            .iter()
            .filter(|r| r.disclosed_btc_sales_btc_per_day.is_some())
            .count(),
        0
    );

    // Evaluation vintage (2026-12-06T23:59:59Z)
    let ev_t1 = load_verified_daily_chain_stats(&root, EVAL_MANIFEST, &policy)?;
    let ev_t2 = load_verified_btc_spot_and_ai_index_daily(&root, EVAL_MANIFEST, &policy)?;
    let ev_t3 = load_verified_public_miner_equity_series(&root, EVAL_MANIFEST, &policy)?;
    let ev_t4 = load_verified_daily_pool_snapshots(&root, EVAL_MANIFEST, &policy)?;
    let ev_t5 = load_verified_etf_and_cme_flows(&root, EVAL_MANIFEST, &policy)?;
    let ev_t6 = load_verified_corporate_treasury_daily_mnav(&root, EVAL_MANIFEST, &policy)?;

    assert_eq!(ev_t1.len(), 1_436);
    assert_eq!(ev_t2.daily_observations.len(), 1_436);
    assert_eq!(ev_t3.calibrated_betas.len(), 9);
    assert_eq!(ev_t3.daily_equity_returns.len(), 12_924);
    assert_eq!(ev_t4.daily_pool_snapshots.len(), 1_436);
    assert_eq!(ev_t5.len(), 1_061);
    assert_eq!(ev_t6.index_events.len(), 6);
    assert_eq!(ev_t6.daily_mnav.len(), 1_436);
    assert_eq!(
        ev_t6
            .daily_mnav
            .iter()
            .filter(|r| r.disclosed_btc_sales_btc_per_day.is_some())
            .count(),
        0
    );

    // Post-cutoff window: 292 UTC days, 202 open US equity sessions, 90 closed days
    let t1_pc: Vec<_> = ev_t1
        .iter()
        .filter(|r| is_post_cutoff(&r.date_utc))
        .collect();
    let t2_pc: Vec<_> = ev_t2
        .daily_observations
        .iter()
        .filter(|r| is_post_cutoff(&r.date_utc))
        .collect();
    let t3_pc: Vec<_> = ev_t3
        .daily_equity_returns
        .iter()
        .filter(|r| is_post_cutoff(&r.key.date_utc))
        .collect();
    let t4_pc: Vec<_> = ev_t4
        .daily_pool_snapshots
        .iter()
        .filter(|r| is_post_cutoff(&r.date_utc))
        .collect();
    let t5_pc: Vec<_> = ev_t5
        .iter()
        .filter(|r| is_post_cutoff(&r.date_utc))
        .collect();
    let t6_pc: Vec<_> = ev_t6
        .daily_mnav
        .iter()
        .filter(|r| is_post_cutoff(&r.key.date_utc))
        .collect();

    assert_eq!(t1_pc.len(), 292);
    assert_eq!(t2_pc.len(), 292);
    assert_eq!(t3_pc.len(), 292 * 9);
    assert_eq!(t4_pc.len(), 292);
    assert_eq!(t5_pc.len(), 292);
    assert_eq!(t6_pc.len(), 292);

    // Verify 100% session-calendar agreement across Tables 2, 3 (all 9 tickers), 5, and 6
    let t2_open_map: BTreeMap<&str, bool> = t2_pc
        .iter()
        .map(|r| (r.date_utc.as_str(), r.ai_market_open))
        .collect();
    let t5_open_map: BTreeMap<&str, bool> = t5_pc
        .iter()
        .map(|r| (r.date_utc.as_str(), r.nyse_market_open))
        .collect();
    let t6_open_map: BTreeMap<&str, bool> = t6_pc
        .iter()
        .map(|r| (r.key.date_utc.as_str(), r.equity_market_open))
        .collect();

    assert_eq!(t2_open_map, t5_open_map);
    assert_eq!(t2_open_map, t6_open_map);
    assert_eq!(t2_open_map.values().filter(|&&open| open).count(), 202);
    assert_eq!(t2_open_map.values().filter(|&&open| !open).count(), 90);

    let mut t3_open_count = 0_usize;
    for row in &t3_pc {
        let expected_open = t2_open_map
            .get(row.key.date_utc.as_str())
            .copied()
            .ok_or("missing post-cutoff date in Table 2")?;
        assert_eq!(
            row.market_open_flag, expected_open,
            "Table 3 session disagreement for {:?} on {}",
            row.key.ticker, row.key.date_utc
        );
        if row.market_open_flag {
            t3_open_count += 1;
        }
    }
    assert_eq!(t3_open_count, 202 * 9);

    // Verify unbroken UTC daily cadence across 292 post-cutoff days
    let utc_slots: Vec<_> = t1_pc
        .iter()
        .map(|r| UtcDailyGridSlot {
            date_utc: r.date_utc.as_str(),
            loss: r.estimated_active_hashrate_ehs,
        })
        .collect();
    let verified_utc = verify_utc_daily_cadence(&utc_slots)?;
    assert_eq!(verified_utc.step_count(), 292);
    assert_eq!(
        verified_utc.kind(),
        &CadenceKind::UtcCalendarDay {
            start_date_utc: String::from(POST_CUTOFF_START),
            end_date_utc: String::from(EVAL_END),
        }
    );

    let t4_slots: Vec<_> = t4_pc
        .iter()
        .map(|r| UtcDailyGridSlot {
            date_utc: r.date_utc.as_str(),
            loss: Some(r.hhi_entity_lower_bound),
        })
        .collect();
    assert_eq!(verify_utc_daily_cadence(&t4_slots)?.step_count(), 292);

    // Verify unbroken active market-session cadence across 202 open sessions
    let t2_session_slots: Vec<_> = t2_pc
        .iter()
        .map(|r| SessionCalendarSlot {
            date_utc: r.date_utc.as_str(),
            session_open: r.ai_market_open,
            loss: r.ai_index_log_return,
        })
        .collect();
    let verified_sessions = verify_active_session_cadence(&t2_session_slots)?;
    assert_eq!(verified_sessions.step_count(), 202);
    assert_eq!(
        verified_sessions.kind(),
        &CadenceKind::ActiveMarketSession {
            start_date_utc: String::from(POST_CUTOFF_START),
            end_date_utc: String::from(EVAL_END),
            calendar_days: 292,
            inactive_days: 90,
        }
    );

    // Verify release-gated alignment between ex-ante and evaluation cutoffs
    let ex_t1_obs: Vec<_> = ex_t1
        .iter()
        .map(|r| r.released_difficulty_close_observation())
        .collect();
    let ev_t1_obs: Vec<_> = ev_t1
        .iter()
        .map(|r| r.released_difficulty_close_observation())
        .collect();
    let fc_post_t1 = vec![KeyedForecast {
        key: String::from(POST_CUTOFF_START),
        point: 1.0,
        quantiles: [0.5, 1.0, 1.5],
    }];
    assert_eq!(
        align_released_observations(&fc_post_t1, &ex_t1_obs, EX_ANTE_CUTOFF_MS)?,
        vec![None]
    );
    assert_eq!(
        align_released_observations(&fc_post_t1, &ev_t1_obs, EX_ANTE_CUTOFF_MS)?,
        vec![None]
    );
    assert!(
        align_released_observations(&fc_post_t1, &ev_t1_obs, EVAL_CUTOFF_MS)?[0].is_some(),
        "post-cutoff Table 1 observation must align at evaluation cutoff"
    );

    let ev_t2_obs: Vec<_> = ev_t2
        .daily_observations
        .iter()
        .map(|r| r.released_btc_close_usd_observation())
        .collect();
    assert_eq!(
        align_released_observations(&fc_post_t1, &ev_t2_obs, EX_ANTE_CUTOFF_MS)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_post_t1, &ev_t2_obs, EVAL_CUTOFF_MS)?[0].is_some());

    let ev_t3_obs: Vec<_> = ev_t3
        .daily_equity_returns
        .iter()
        .map(|r| r.released_equity_close_usd_observation())
        .collect();
    let fc_t3 = vec![KeyedForecast {
        key: MinerEquityDailyKey {
            date_utc: String::from(POST_CUTOFF_START),
            ticker: MinerTicker::Mara,
        },
        point: 10.0,
        quantiles: [9.0, 10.0, 11.0],
    }];
    assert_eq!(
        align_released_observations(&fc_t3, &ev_t3_obs, EX_ANTE_CUTOFF_MS)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_t3, &ev_t3_obs, EVAL_CUTOFF_MS)?[0].is_some());

    let ev_t4_obs: Vec<_> = ev_t4
        .daily_pool_snapshots
        .iter()
        .map(|r| r.released_hhi_lower_bound_observation())
        .collect();
    assert_eq!(
        align_released_observations(&fc_post_t1, &ev_t4_obs, EX_ANTE_CUTOFF_MS)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_post_t1, &ev_t4_obs, EVAL_CUTOFF_MS)?[0].is_some());

    let ev_t6_obs: Vec<_> = ev_t6
        .daily_mnav
        .iter()
        .map(|r| r.released_gross_mnav_observation())
        .collect();
    let fc_t6 = vec![KeyedForecast {
        key: CorporateTreasuryDailyKey {
            entity_id: String::from("mstr-strategy"),
            date_utc: String::from(POST_CUTOFF_START),
        },
        point: 1.5,
        quantiles: [1.0, 1.5, 2.0],
    }];
    assert_eq!(
        align_released_observations(&fc_t6, &ev_t6_obs, EX_ANTE_CUTOFF_MS)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_t6, &ev_t6_obs, EVAL_CUTOFF_MS)?[0].is_some());

    // Exact per-record release boundaries: released_at_ms - 1 => None, released_at_ms => Some(...)
    let t1_rel = ev_t1
        .iter()
        .find(|r| r.date_utc == POST_CUTOFF_START)
        .ok_or("missing post-cutoff Table 1 row")?
        .released_at_ms;
    assert_eq!(
        align_released_observations(&fc_post_t1, &ev_t1_obs, t1_rel - 1)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_post_t1, &ev_t1_obs, t1_rel)?[0].is_some());

    let t2_rel = ev_t2
        .daily_observations
        .iter()
        .find(|r| r.date_utc == POST_CUTOFF_START)
        .ok_or("missing post-cutoff Table 2 row")?
        .released_at_ms;
    assert_eq!(
        align_released_observations(&fc_post_t1, &ev_t2_obs, t2_rel - 1)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_post_t1, &ev_t2_obs, t2_rel)?[0].is_some());

    let t3_rel = ev_t3
        .daily_equity_returns
        .iter()
        .find(|r| r.key.date_utc == POST_CUTOFF_START && r.key.ticker == MinerTicker::Mara)
        .ok_or("missing post-cutoff Table 3 MARA row")?
        .released_at_ms;
    assert_eq!(
        align_released_observations(&fc_t3, &ev_t3_obs, t3_rel - 1)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_t3, &ev_t3_obs, t3_rel)?[0].is_some());

    let t4_rel = ev_t4
        .daily_pool_snapshots
        .iter()
        .find(|r| r.date_utc == POST_CUTOFF_START)
        .ok_or("missing post-cutoff Table 4 row")?
        .released_at_ms;
    assert_eq!(
        align_released_observations(&fc_post_t1, &ev_t4_obs, t4_rel - 1)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_post_t1, &ev_t4_obs, t4_rel)?[0].is_some());

    let t6_rel = ev_t6
        .daily_mnav
        .iter()
        .find(|r| r.key.date_utc == POST_CUTOFF_START && r.key.entity_id == "mstr-strategy")
        .ok_or("missing post-cutoff Table 6 row")?
        .released_at_ms;
    assert_eq!(
        align_released_observations(&fc_t6, &ev_t6_obs, t6_rel - 1)?,
        vec![None]
    );
    assert!(align_released_observations(&fc_t6, &ev_t6_obs, t6_rel)?[0].is_some());

    Ok(())
}

/// Bitcoin trades without a break, so a daily close and the next open are nearly equal. A
/// wider gap means that one of the two bars is wrong. The accepted evaluation vintage has
/// exactly one such day; the corrected vintage and the ex-ante vintage have none.
#[test]
fn daily_btc_close_meets_next_open_except_on_the_corrected_day()
-> Result<(), Box<dyn std::error::Error>> {
    const MAX_RELATIVE_GAP: f64 = 0.005;
    let root = repo_root()?;
    let policy = verification_policy();
    let gaps = |manifest: &str| -> Result<Vec<String>, Box<dyn std::error::Error>> {
        let table = load_verified_btc_spot_and_ai_index_daily(&root, manifest, &policy)?;
        Ok(table
            .daily_observations
            .windows(2)
            .filter(|pair| {
                (pair[1].btc_open_usd / pair[0].btc_close_usd - 1.0).abs() > MAX_RELATIVE_GAP
            })
            .map(|pair| pair[0].date_utc.clone())
            .collect())
    };
    assert_eq!(gaps(ACCEPTED_EVAL_MANIFEST)?, [String::from("2026-11-13")]);
    assert!(gaps(EVAL_MANIFEST)?.is_empty());
    assert!(gaps(EX_ANTE_MANIFEST)?.is_empty());

    let corrected = load_verified_btc_spot_and_ai_index_daily(&root, EVAL_MANIFEST, &policy)?;
    let day = corrected
        .daily_observations
        .iter()
        .find(|row| row.date_utc == "2026-11-13")
        .ok_or("missing corrected Table 2 row")?;
    assert_eq!(day.btc_close_usd, 68_236.54);
    assert_eq!(day.btc_low_usd, 67_555.0);
    Ok(())
}
