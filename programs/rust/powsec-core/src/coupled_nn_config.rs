//! Closed configuration contract, backed by the compiled policy schema.
use crate::cadence::parse_utc_civil_day;
use crate::wire_json::{WireJsonError, WireJsonValue as Value, parse_wire_json};

pub(crate) const SCHEMA: &str =
    include_str!("../../../../configuration/coupled-nn-policy.schema.json");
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
    pub(crate) min_propagation_ticks: usize,
    pub(crate) max_propagation_ticks: usize,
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
    pub(crate) normalize: bool,
    pub(crate) mask_only: bool,
    pub(crate) naive: bool,
    pub(crate) static_reservoir: bool,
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
            Err("incorrect schema".into())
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
                .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
        {
            return Err("seed must be 64 lowercase hex characters".into());
        }
        let mut seed = [0; 32];
        for (i, b) in seed.iter_mut().enumerate() {
            *b = u8::from_str_radix(&seed_hex[i * 2..i * 2 + 2], 16).map_err(|e| e.to_string())?;
        }
        let cost = obj["asset_transaction_costs_bps"]
            .as_object()
            .map_err(err)?;
        let mut costs = [0.; 3];
        for (c, key) in costs.iter_mut().zip(["BTC", "MSCI", "TBILL"]) {
            *c = cost[key].as_f64_finite().map_err(err)? / 10000.;
        }
        let bucket_lengths_sessions = obj["bucket_lengths_sessions"]
            .as_array()
            .map_err(err)?
            .iter()
            .map(|x| x.as_u32_exact().map(|n| n as usize).map_err(err))
            .collect::<Result<Vec<_>, _>>()?;
        let p = Self {
            seed,
            seed_hex,
            costs,
            bucket_lengths_sessions,
            nn1_initial_neurons: integer("nn1_initial_neurons")?,
            nn1_initial_synapses: integer("nn1_initial_synapses")?,
            nn2_initial_neurons: integer("nn2_initial_neurons")?,
            nn2_initial_synapses: integer("nn2_initial_synapses")?,
            neurogenesis_fraction: number("neurogenesis_fraction")? as f32,
            growth_edges_per_direction: integer("growth_edges_per_direction")?,
            synapse_prune_fraction: number("synapse_prune_fraction")? as f32,
            min_synapse_utility: number("min_synapse_utility")? as f32,
            min_propagation_ticks: integer("min_propagation_ticks")?,
            max_propagation_ticks: integer("max_propagation_ticks")?,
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
            normalize: obj["normalize"].as_bool().map_err(err)?,
            mask_only: obj["mask_only"].as_bool().map_err(err)?,
            naive: obj["naive"].as_bool().map_err(err)?,
            static_reservoir: obj["static_reservoir"].as_bool().map_err(err)?,
        };
        if !(p.train_start_date <= p.train_end_date
            && p.train_end_date < p.test_start_date
            && p.test_start_date <= p.test_end_date)
            || p.min_propagation_ticks > p.max_propagation_ticks
            || p.nn1_initial_synapses < 9 * p.nn1_initial_neurons
            || p.nn2_initial_synapses < 5 * p.nn2_initial_neurons
        {
            return Err("inconsistent date, tick or edge budgets".into());
        }
        let mut n = p.nn1_initial_neurons.max(p.nn2_initial_neurons);
        let mut edges = p.nn1_initial_synapses.max(p.nn2_initial_synapses);
        for _ in 0..p.train_cycles {
            let born = (n as f64 * f64::from(p.neurogenesis_fraction)).round() as usize;
            n += born;
            edges += born * (2 * p.growth_edges_per_direction + 8);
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
            ("0.1.0", "0.1.1"),
            ("coupled-nn-policy.schema.json", "other.json"),
            ("seed_hex", "seedy"),
            ("010101", "AA0101"),
            ("2019-12-31", "2019-02-29"),
            ("2020-01-02", "2019-12-31"),
            ("\"train_cycles\": 2", "\"train_cycles\": 0"),
            (
                "\"max_propagation_ticks\": 4",
                "\"max_propagation_ticks\": 1",
            ),
            ("\"initial_wealth\": 100000.0", "\"initial_wealth\": 0"),
            (
                "\"online_test_learning_scale\": 0.1",
                "\"online_test_learning_scale\": 1",
            ),
            ("\"normalize\": true", "\"normalize\": 1"),
            (
                "\"nn2_initial_synapses\": 65536",
                "\"nn2_initial_synapses\": 5119",
            ),
            ("1000000,", "89999,"),
            ("\"BTC\": 20.0", "\"BTC\": -0.5"),
            ("\"train_cycles\": 2", "\"train_cycles\": 1.0"),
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
        let huge = CONFIG
            .replace(
                "\"growth_edges_per_direction\": 48",
                "\"growth_edges_per_direction\": 4096",
            )
            .replace("\"train_cycles\": 2", "\"train_cycles\": 16");
        assert!(Policy::parse(&huge).unwrap_err().contains("workspace"));
    }
    #[test]
    fn explicit_model_parameters_and_stream_seed() {
        let p = Policy::parse(CONFIG).unwrap();
        assert_eq!(p.seed, [1; 32]);
        assert_eq!(p.costs, [0.002, 0.0005, 0.0002]);
        assert_eq!(p.bucket_lengths_sessions.len(), 16);
        assert_eq!(p.bucket_lengths_sessions.iter().sum::<usize>(), 756);
    }
}
