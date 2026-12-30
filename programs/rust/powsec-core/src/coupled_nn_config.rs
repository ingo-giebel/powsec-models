//! Closed configuration contract, backed by the compiled policy schema.
use crate::cadence::parse_utc_civil_day;
use crate::wire_json::{WireJsonError, WireJsonValue as Value, parse_wire_json};

pub(crate) const SCHEMA: &str =
    include_str!("../../../../configuration/coupled-nn-policy.schema.json");

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum PropagationMode {
    SaturatingDivisive,
    ConstantSum,
    RowL1Contraction,
    Unnormalized,
}

impl PropagationMode {
    pub(crate) const fn as_str(self) -> &'static str {
        match self {
            Self::SaturatingDivisive => "saturating_divisive",
            Self::ConstantSum => "constant_sum",
            Self::RowL1Contraction => "row_l1_contraction",
            Self::Unnormalized => "unnormalized",
        }
    }

    fn parse(raw: &str) -> Result<Self, String> {
        match raw {
            "saturating_divisive" => Ok(Self::SaturatingDivisive),
            "constant_sum" => Ok(Self::ConstantSum),
            "row_l1_contraction" => Ok(Self::RowL1Contraction),
            "unnormalized" => Ok(Self::Unnormalized),
            _ => Err("unknown propagation_mode".into()),
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum TeacherMode {
    SingleDay,
    BellmanDp,
}

impl TeacherMode {
    pub(crate) const fn as_str(self) -> &'static str {
        match self {
            Self::SingleDay => "single_day",
            Self::BellmanDp => "bellman_dp",
        }
    }

    fn parse(raw: &str) -> Result<Self, String> {
        match raw {
            "single_day" => Ok(Self::SingleDay),
            "bellman_dp" => Ok(Self::BellmanDp),
            _ => Err("unknown teacher_mode".into()),
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum OnlineFeedbackMode {
    RelativeHoldRegret,
    LossOnly,
}

impl OnlineFeedbackMode {
    pub(crate) const fn as_str(self) -> &'static str {
        match self {
            Self::RelativeHoldRegret => "relative_hold_regret",
            Self::LossOnly => "loss_only",
        }
    }

    fn parse(raw: &str) -> Result<Self, String> {
        match raw {
            "relative_hold_regret" => Ok(Self::RelativeHoldRegret),
            "loss_only" => Ok(Self::LossOnly),
            _ => Err("unknown online_feedback_mode".into()),
        }
    }
}

#[derive(Clone, Debug)]
pub(crate) struct Policy {
    pub(crate) seed: [u8; 32],
    pub(crate) seed_hex: String,
    pub(crate) bucket_lengths_sessions: Vec<usize>,
    pub(crate) costs: [f64; 3],
    pub(crate) nn1_initial_neurons: usize,
    pub(crate) nn1_initial_synapses: usize,
    pub(crate) nn2_initial_neurons: usize,
    pub(crate) nn2_initial_synapses: usize,
    pub(crate) neurogenesis_fraction: f32,
    pub(crate) growth_edges_per_direction: usize,
    pub(crate) synapse_prune_fraction: f32,
    pub(crate) min_synapse_utility: f32,
    pub(crate) grace_cycles: usize,
    pub(crate) min_propagation_ticks: usize,
    pub(crate) max_propagation_ticks: usize,
    pub(crate) propagation_mode: PropagationMode,
    pub(crate) contraction_rho: f32,
    pub(crate) hold_on_unsettled: bool,
    pub(crate) leak_alpha: f32,
    pub(crate) stability_epsilon: f32,
    pub(crate) normalization_epsilon: f32,
    pub(crate) target_total_activation: f32,
    pub(crate) nn2_target_total_activation: f32,
    pub(crate) homeostatic_threshold_rate: f32,
    pub(crate) initial_weight_scale: f32,
    pub(crate) initial_bias: f32,
    pub(crate) feedback_scale: f32,
    pub(crate) train_cycles: usize,
    pub(crate) oof_folds: usize,
    pub(crate) oof_embargo_sessions: usize,
    pub(crate) teacher_mode: TeacherMode,
    pub(crate) bellman_discount: f64,
    pub(crate) bellman_horizon_sessions: usize,
    pub(crate) online_feedback_mode: OnlineFeedbackMode,
    pub(crate) nn1_learning_rate: f32,
    pub(crate) nn2_learning_rate: f32,
    pub(crate) weight_decay: f32,
    pub(crate) online_test_learning_scale: f32,
    pub(crate) volume_lookback: usize,
    pub(crate) drawdown_lookback: usize,
    pub(crate) return_scale: f64,
    pub(crate) feature_limit: f64,
    pub(crate) utility_scale: f32,
    pub(crate) state_smoothing: f32,
    pub(crate) train_start_date: i64,
    pub(crate) train_end_date: i64,
    pub(crate) test_start_date: i64,
    pub(crate) test_end_date: i64,
    pub(crate) initial_wealth: f64,
    pub(crate) signal_margin_bps: f64,
    pub(crate) l2_cache_budget_bytes: usize,
    pub(crate) almeida_pineda_eval_samples: usize,
    pub(crate) almeida_pineda_max_ticks: usize,
    pub(crate) mask_only: bool,
    pub(crate) naive: bool,
    pub(crate) static_reservoir: bool,
    pub(crate) permute_targets: bool,
}

fn err(e: WireJsonError) -> String {
    e.to_string()
}

// Exhaustive subset for this embedded schema only. All properties are required;
// the wire reader also rejects duplicate keys, overflow and non-finite numbers.
fn validate(v: &Value, s: &Value) -> Result<(), String> {
    let m = s.as_object().map_err(err)?;
    if let Some(options) = m.get("enum") {
        return if options.as_array().map_err(err)?.contains(v) {
            Ok(())
        } else {
            Err("invalid schema enum value".into())
        };
    }
    if let Some(c) = m.get("const") {
        return if v == c {
            Ok(())
        } else {
            Err("incorrect version or schema".into())
        };
    }
    let kind = m["type"].as_str().map_err(err)?;
    match kind {
        "object" => {
            let a = v.as_object().map_err(err)?;
            let b = m["properties"].as_object().map_err(err)?;
            if a.keys().ne(b.keys()) {
                return Err("missing or unknown policy property".into());
            }
            for (k, x) in a {
                validate(x, &b[k]).map_err(|e| format!("{k}: {e}"))?;
            }
        }
        "array" => {
            let a = v.as_array().map_err(err)?;
            if !(m["minItems"].as_u64_exact().map_err(err)?
                ..=m["maxItems"].as_u64_exact().map_err(err)?)
                .contains(&(a.len() as u64))
            {
                return Err("bad bucket count".into());
            }
            for x in a {
                validate(x, &m["items"])?;
            }
        }
        "string" => {
            v.as_str().map_err(err)?;
        }
        "boolean" => {
            v.as_bool().map_err(err)?;
        }
        "number" | "integer" => {
            let x = if kind == "integer" {
                f64::from(v.as_u32_exact().map_err(err)?)
            } else {
                v.as_f64_finite().map_err(err)?
            };
            if !(m["minimum"].as_f64_finite().map_err(err)?
                ..=m["maximum"].as_f64_finite().map_err(err)?)
                .contains(&x)
            {
                return Err("outside schema range".into());
            }
        }
        _ => return Err("unsupported schema".into()),
    }
    Ok(())
}

impl Policy {
    /// Upper bound on hidden units across `train_cycles` assuming zero pruning.
    pub(crate) fn max_hidden_after_growth(&self, initial_hidden: usize) -> usize {
        let mut n = initial_hidden;
        if self.static_reservoir {
            return n;
        }
        for _ in 0..self.train_cycles {
            let born = (n as f64 * f64::from(self.neurogenesis_fraction)).round() as usize;
            n = n.saturating_add(born);
        }
        n
    }

    pub(crate) fn parse(text: &str) -> Result<Self, String> {
        // Structural parser depth, not a model parameter.
        let v = parse_wire_json(text, 8).map_err(err)?;
        validate(&v, &parse_wire_json(SCHEMA, 8).map_err(err)?)?;
        let obj = v.as_object().map_err(err)?;
        let integer = |k: &str| obj[k].as_u32_exact().map(|n| n as usize).map_err(err);
        let number = |k: &str| obj[k].as_f64_finite().map_err(err);
        let date = |k: &str| {
            parse_utc_civil_day(obj[k].as_str().map_err(err)?)
                .ok_or_else(|| format!("bad date: {k}"))
        };
        let seed_hex = obj["seed_hex"].as_str().map_err(err)?.to_owned();
        if seed_hex.len() != 64
            || !seed_hex
                .bytes()
                .all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
        {
            return Err("seed_hex must be 64 lowercase hexadecimal characters".into());
        }
        let mut seed = [0u8; 32];
        for (i, dst) in seed.iter_mut().enumerate() {
            *dst = u8::from_str_radix(&seed_hex[2 * i..2 * i + 2], 16)
                .map_err(|_| "invalid hex byte")?;
        }
        let costs_obj = obj["asset_transaction_costs_bps"]
            .as_object()
            .map_err(err)?;
        let mut costs = [0.0; 3];
        for (dst, key) in costs.iter_mut().zip(["BTC", "MSCI", "TBILL"]) {
            *dst = costs_obj[key].as_f64_finite().map_err(err)? / 10_000.0;
        }
        let mut bucket_lengths_sessions = Vec::new();
        for x in obj["bucket_lengths_sessions"].as_array().map_err(err)? {
            bucket_lengths_sessions.push(x.as_u32_exact().map_err(err)? as usize);
        }
        let p = Self {
            seed,
            seed_hex,
            bucket_lengths_sessions,
            costs,
            nn1_initial_neurons: integer("nn1_initial_neurons")?,
            nn1_initial_synapses: integer("nn1_initial_synapses")?,
            nn2_initial_neurons: integer("nn2_initial_neurons")?,
            nn2_initial_synapses: integer("nn2_initial_synapses")?,
            neurogenesis_fraction: number("neurogenesis_fraction")? as f32,
            growth_edges_per_direction: integer("growth_edges_per_direction")?,
            synapse_prune_fraction: number("synapse_prune_fraction")? as f32,
            min_synapse_utility: number("min_synapse_utility")? as f32,
            grace_cycles: integer("grace_cycles")?,
            min_propagation_ticks: integer("min_propagation_ticks")?,
            max_propagation_ticks: integer("max_propagation_ticks")?,
            propagation_mode: PropagationMode::parse(
                obj["propagation_mode"].as_str().map_err(err)?,
            )?,
            contraction_rho: number("contraction_rho")? as f32,
            hold_on_unsettled: obj["hold_on_unsettled"].as_bool().map_err(err)?,
            leak_alpha: number("leak_alpha")? as f32,
            stability_epsilon: number("stability_epsilon")? as f32,
            normalization_epsilon: number("normalization_epsilon")? as f32,
            target_total_activation: number("target_total_activation")? as f32,
            nn2_target_total_activation: number("nn2_target_total_activation")? as f32,
            homeostatic_threshold_rate: number("homeostatic_threshold_rate")? as f32,
            initial_weight_scale: number("initial_weight_scale")? as f32,
            initial_bias: number("initial_bias")? as f32,
            feedback_scale: number("feedback_scale")? as f32,
            train_cycles: integer("train_cycles")?,
            oof_folds: integer("oof_folds")?,
            oof_embargo_sessions: integer("oof_embargo_sessions")?,
            teacher_mode: TeacherMode::parse(obj["teacher_mode"].as_str().map_err(err)?)?,
            bellman_discount: number("bellman_discount")?,
            bellman_horizon_sessions: integer("bellman_horizon_sessions")?,
            online_feedback_mode: OnlineFeedbackMode::parse(
                obj["online_feedback_mode"].as_str().map_err(err)?,
            )?,
            nn1_learning_rate: number("nn1_learning_rate")? as f32,
            nn2_learning_rate: number("nn2_learning_rate")? as f32,
            weight_decay: number("weight_decay")? as f32,
            online_test_learning_scale: number("online_test_learning_scale")? as f32,
            volume_lookback: integer("volume_lookback")?,
            drawdown_lookback: integer("drawdown_lookback")?,
            return_scale: number("return_scale")?,
            feature_limit: number("feature_limit")?,
            utility_scale: number("utility_scale")? as f32,
            state_smoothing: number("state_smoothing")? as f32,
            train_start_date: date("train_start_date")?,
            train_end_date: date("train_end_date")?,
            test_start_date: date("test_start_date")?,
            test_end_date: date("test_end_date")?,
            initial_wealth: number("initial_wealth")?,
            signal_margin_bps: number("signal_margin_bps")?,
            l2_cache_budget_bytes: integer("l2_cache_budget_bytes")?,
            almeida_pineda_eval_samples: integer("almeida_pineda_eval_samples")?,
            almeida_pineda_max_ticks: integer("almeida_pineda_max_ticks")?,
            mask_only: obj["mask_only"].as_bool().map_err(err)?,
            naive: obj["naive"].as_bool().map_err(err)?,
            static_reservoir: obj["static_reservoir"].as_bool().map_err(err)?,
            permute_targets: obj["permute_targets"].as_bool().map_err(err)?,
        };
        if !(p.train_start_date <= p.train_end_date
            && p.train_end_date < p.test_start_date
            && p.test_start_date <= p.test_end_date)
            || p.min_propagation_ticks > p.max_propagation_ticks
            || p.nn1_initial_synapses < 9 * p.nn1_initial_neurons
            || p.nn2_initial_synapses < 5 * p.nn2_initial_neurons
            || p.oof_folds == 1
        {
            return Err("inconsistent date, tick, OOF fold, or edge budgets".into());
        }
        let max_h1 = p.max_hidden_after_growth(p.nn1_initial_neurons);
        let max_h2 = p.max_hidden_after_growth(p.nn2_initial_neurons);
        if max_h1 > u16::MAX as usize || max_h2 > u16::MAX as usize {
            return Err("hidden neuron growth exceeds u16 CSR index limit".into());
        }
        let mut n = p.nn1_initial_neurons.max(p.nn2_initial_neurons);
        let mut edges = p.nn1_initial_synapses.max(p.nn2_initial_synapses);
        if !p.static_reservoir {
            for _ in 0..p.train_cycles {
                let born = (n as f64 * f64::from(p.neurogenesis_fraction)).round() as usize;
                n += born;
                edges += born * (2 * p.growth_edges_per_direction + 8);
            }
        }
        // Structural workspace safety ceiling, including births before any pruning.
        if edges > 10_000_000 {
            return Err("growth exceeds workspace".into());
        }
        Ok(p)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const CONFIG: &str = include_str!("../../../../configuration/coupled-nn-policy.json");

    #[test]
    fn rejects_missing_extra_wrong_types_bad_dates_and_bad_dimensions() {
        for (before, after) in [
            ("0.2.0", "0.2.1"),
            ("coupled-nn-policy.schema.json", "other.json"),
            ("seed_hex", "seedy"),
            ("010101", "AA0101"),
            ("2019-12-31", "2019-02-29"),
            ("2020-01-02", "2019-12-31"),
            ("\"train_cycles\": 4", "\"train_cycles\": 0"),
            (
                "\"max_propagation_ticks\": 32",
                "\"max_propagation_ticks\": 1",
            ),
            ("\"initial_wealth\": 100000.0", "\"initial_wealth\": 0"),
            (
                "\"online_test_learning_scale\": 0.1",
                "\"online_test_learning_scale\": 1",
            ),
            (
                "\"propagation_mode\": \"saturating_divisive\"",
                "\"propagation_mode\": \"unknown\"",
            ),
            (
                "\"teacher_mode\": \"single_day\"",
                "\"teacher_mode\": \"future_oracle\"",
            ),
            (
                "\"online_feedback_mode\": \"relative_hold_regret\"",
                "\"online_feedback_mode\": \"bad\"",
            ),
            ("\"oof_folds\": 5", "\"oof_folds\": 1"),
            ("\"contraction_rho\": 0.85", "\"contraction_rho\": 1.0"),
            ("\"hold_on_unsettled\": true", "\"hold_on_unsettled\": 1"),
            (
                "\"nn2_initial_synapses\": 4096",
                "\"nn2_initial_synapses\": 512",
            ),
            (
                "\"nn1_initial_synapses\": 28672",
                "\"nn1_initial_synapses\": 4000",
            ),
            ("\"BTC\": 20.0", "\"BTC\": -0.5"),
            ("\"train_cycles\": 4", "\"train_cycles\": 1.0"),
            ("\"mask_only\": false", "\"extra\":true,\"mask_only\":false"),
            (
                "\"bucket_lengths_sessions\": [",
                "\"bucket_lengths_sessions\": [0,",
            ),
        ] {
            let changed = CONFIG.replacen(before, after, 1);
            assert_ne!(changed, CONFIG, "{before}");
            assert!(Policy::parse(&changed).is_err(), "{after}");
        }
        assert!(Policy::parse("{").is_err());
        let buckets = CONFIG
            .split_once("\"bucket_lengths_sessions\": [")
            .unwrap()
            .1
            .split_once(']')
            .unwrap()
            .0;
        assert!(Policy::parse(&CONFIG.replace(buckets, "")).is_err());
        let u16_overflow = CONFIG
            .replace(
                "\"nn1_initial_neurons\": 512",
                "\"nn1_initial_neurons\": 50000",
            )
            .replace(
                "\"nn1_initial_synapses\": 28672",
                "\"nn1_initial_synapses\": 500000",
            )
            .replace(
                "\"neurogenesis_fraction\": 0.02",
                "\"neurogenesis_fraction\": 0.1",
            );
        assert!(Policy::parse(&u16_overflow).unwrap_err().contains("u16"));
        let huge = CONFIG
            .replace(
                "\"nn1_initial_neurons\": 512",
                "\"nn1_initial_neurons\": 10000",
            )
            .replace(
                "\"nn1_initial_synapses\": 28672",
                "\"nn1_initial_synapses\": 1000000",
            )
            .replace(
                "\"growth_edges_per_direction\": 16",
                "\"growth_edges_per_direction\": 4096",
            )
            .replace("\"train_cycles\": 4", "\"train_cycles\": 16");
        assert!(Policy::parse(&huge).unwrap_err().contains("workspace"));
    }

    #[test]
    fn explicit_model_parameters_enums_and_stream_seed() {
        let p = Policy::parse(CONFIG).unwrap();
        assert_eq!(p.seed, [1; 32]);
        assert_eq!(p.costs, [0.002, 0.0005, 0.0002]);
        assert_eq!(p.bucket_lengths_sessions.len(), 16);
        assert_eq!(p.bucket_lengths_sessions.iter().sum::<usize>(), 756);
        assert_eq!(p.propagation_mode, PropagationMode::SaturatingDivisive);
        assert_eq!(p.propagation_mode.as_str(), "saturating_divisive");
        assert_eq!(p.teacher_mode, TeacherMode::SingleDay);
        assert_eq!(p.teacher_mode.as_str(), "single_day");
        assert_eq!(
            p.online_feedback_mode,
            OnlineFeedbackMode::RelativeHoldRegret
        );
        assert_eq!(p.online_feedback_mode.as_str(), "relative_hold_regret");
        assert_eq!(p.l2_cache_budget_bytes, 16_777_216);
        assert_eq!(
            PropagationMode::parse("constant_sum").unwrap().as_str(),
            "constant_sum"
        );
        assert_eq!(
            PropagationMode::parse("row_l1_contraction")
                .unwrap()
                .as_str(),
            "row_l1_contraction"
        );
        assert_eq!(
            PropagationMode::parse("unnormalized").unwrap().as_str(),
            "unnormalized"
        );
        assert_eq!(
            TeacherMode::parse("bellman_dp").unwrap().as_str(),
            "bellman_dp"
        );
        assert_eq!(
            OnlineFeedbackMode::parse("loss_only").unwrap().as_str(),
            "loss_only"
        );
        assert!(PropagationMode::parse("nope").is_err());
        assert!(TeacherMode::parse("nope").is_err());
        assert!(OnlineFeedbackMode::parse("nope").is_err());
    }

    #[test]
    fn workspace_limit_boundary_is_exact() {
        // Births 1000 and 1100 with 4000 edges each: 1,600,000 + 8,400,000 = 10,000,000.
        let cfg = |edges: &str| {
            CONFIG
                .replace(
                    "\"nn1_initial_neurons\": 512",
                    "\"nn1_initial_neurons\": 10000",
                )
                .replace(
                    "\"nn1_initial_synapses\": 28672",
                    &format!("\"nn1_initial_synapses\": {edges}"),
                )
                .replace(
                    "\"neurogenesis_fraction\": 0.02",
                    "\"neurogenesis_fraction\": 0.1",
                )
                .replace(
                    "\"growth_edges_per_direction\": 16",
                    "\"growth_edges_per_direction\": 1996",
                )
                .replace("\"train_cycles\": 4", "\"train_cycles\": 2")
        };
        assert!(Policy::parse(&cfg("1600000")).is_ok());
        assert!(
            Policy::parse(&cfg("1600001"))
                .unwrap_err()
                .contains("workspace")
        );
    }

    #[test]
    fn u16_hidden_growth_limit_boundary_is_exact_for_both_networks() {
        // With exact binary32 neurogenesis_fraction = 3/32 = 0.09375 across 4 cycles:
        // 45793 -> 50086 -> 54782 -> 59918 -> 65535 == u16::MAX, while 45794 -> 65536 > u16::MAX.
        let with_nn1 = |h1: usize| {
            CONFIG
                .replace(
                    "\"neurogenesis_fraction\": 0.02",
                    "\"neurogenesis_fraction\": 0.09375",
                )
                .replace(
                    "\"nn1_initial_neurons\": 512",
                    &format!("\"nn1_initial_neurons\": {h1}"),
                )
                .replace(
                    "\"nn1_initial_synapses\": 28672",
                    "\"nn1_initial_synapses\": 500000",
                )
        };
        let p1_ok = Policy::parse(&with_nn1(45_793)).unwrap();
        assert_eq!(
            p1_ok.max_hidden_after_growth(p1_ok.nn1_initial_neurons),
            usize::from(u16::MAX)
        );
        assert!(
            Policy::parse(&with_nn1(45_794))
                .unwrap_err()
                .contains("u16 CSR index limit")
        );

        let with_nn2 = |h2: usize| {
            CONFIG
                .replace(
                    "\"neurogenesis_fraction\": 0.02",
                    "\"neurogenesis_fraction\": 0.09375",
                )
                .replace(
                    "\"nn2_initial_neurons\": 128",
                    &format!("\"nn2_initial_neurons\": {h2}"),
                )
                .replace(
                    "\"nn2_initial_synapses\": 4096",
                    "\"nn2_initial_synapses\": 300000",
                )
        };
        let p2_ok = Policy::parse(&with_nn2(45_793)).unwrap();
        assert_eq!(
            p2_ok.max_hidden_after_growth(p2_ok.nn2_initial_neurons),
            usize::from(u16::MAX)
        );
        assert!(
            Policy::parse(&with_nn2(45_794))
                .unwrap_err()
                .contains("u16 CSR index limit")
        );
    }
}
