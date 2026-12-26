//! Coupled next-session forecast and net-utility policy (PSM-REQ-001/002/008).
//! All changes to the learner are made between observations. Only the previous
//! session's settled activations and error can drive a test-time update.
use crate::coupled_nn_config::{Policy, SCHEMA};
use crate::coupled_nn_data::{Session, prepare};
use crate::coupled_nn_graph::Graph;
use crate::{crate_target_triple, crate_version, sha256::sha256_hex};

// Net post-trade capital as a fraction of pre-trade wealth. Buys are charged on
// the amount spent, sales on gross proceeds. A full switch costs (1-a)(1-b).
fn retention(old: [f64; 3], target: [f64; 3], fees: [f64; 3]) -> f64 {
    if old == target {
        return 1.;
    }
    if let Some(to) = target.iter().position(|v| *v == 1.) {
        return (1. - fees[to]) * (1. - old.iter().zip(fees).map(|(x, c)| x * c).sum::<f64>());
    }
    // General split: solve for the post-fee scale of the target weights. The
    // residual is increasing; no subsequent allocation participates in this step.
    let (mut lo, mut hi) = (0., 1.);
    for _ in 0..f64::MANTISSA_DIGITS {
        let scale = (lo + hi) / 2.;
        let mut cost = 0.;
        for i in 0..3 {
            let d = target[i] * scale - old[i];
            cost += if d > 0. {
                d * fees[i] / (1. - fees[i])
            } else {
                -d * fees[i]
            };
        }
        if scale + cost > 1. {
            hi = scale;
        } else {
            lo = scale;
        }
    }
    lo
}

fn one_hot(i: usize) -> [f64; 3] {
    std::array::from_fn(|j| f64::from(j == i))
}
fn best(x: &[f32]) -> usize {
    (1..x.len()).fold(0, |i, j| if x[j] > x[i] { j } else { i })
}

struct Ledger {
    position: Option<usize>,
    wealth: f64,
    peak: f64,
    turnover: f32,
}
impl Ledger {
    fn start(p: &Policy) -> Self {
        Self {
            position: None,
            wealth: p.initial_wealth,
            peak: p.initial_wealth,
            turnover: 0.,
        }
    }
    fn weights(&self) -> [f64; 3] {
        self.position.map_or([0.; 3], one_hot)
    }
    fn mark(&mut self, p: &Policy, d: &Session, chosen: usize) -> Result<[f64; 3], String> {
        let overnight = self.position.map_or(1., |i| d.overnight[i]);
        let fee = retention(self.weights(), one_hot(chosen), p.costs);
        let intraday = d.intraday[chosen];
        self.wealth *= overnight * fee * intraday;
        if !self.wealth.is_finite() || self.wealth <= 0. {
            return Err("invalid portfolio wealth".into());
        }
        self.peak = self.peak.max(self.wealth);
        self.turnover +=
            p.state_smoothing * (f32::from(self.position != Some(chosen)) - self.turnover);
        self.position = Some(chosen);
        Ok([overnight, fee, intraday])
    }
}

struct Feedback {
    forecast: [f32; 8],
    utility: [f32; 4],
    mistake: bool,
}
fn targets(
    p: &Policy,
    ledger: &Ledger,
    d: &Session,
    chosen: usize,
    y: &[f32],
    q: &[f32],
) -> Feedback {
    let weights = ledger.weights();
    let net: [f64; 3] =
        std::array::from_fn(|a| d.intraday[a].ln() + retention(weights, one_hot(a), p.costs).ln());
    let hold = net[ledger.position.unwrap_or(2)]; // bills mandate before first allocation
    let mut utility = [0.; 4];
    let mut forecast = [0.; 8];
    let logs = d.intraday.map(f64::ln);
    let mean = logs.iter().sum::<f64>() / logs.len() as f64;
    for a in 0..3 {
        forecast[a] = (logs[a] - mean) as f32 * p.utility_scale;
        utility[a + 1] = (net[a] - hold) as f32 * p.utility_scale;
    }
    let win = best(&utility);
    let margin = (p.signal_margin_bps / 10000.) as f32 * p.utility_scale;
    // Cost-hurdle magnitude, oracle one-hot full-shift gains (zero for neutral),
    // and cross-asset dispersion supply the regime channels to the policy.
    forecast[3] = utility[win];
    if win != 0 && utility[win] > margin {
        forecast[3 + win] = utility[win];
    }
    forecast[7] = forecast[..3].iter().map(|x| x * x).sum::<f32>().sqrt();
    let mistake = utility[win] - utility[chosen + 1] > margin;
    for (e, v) in forecast.iter_mut().zip(y) {
        *e -= v;
    }
    for (e, v) in utility.iter_mut().zip(q) {
        *e -= v;
    }
    Feedback {
        forecast,
        utility,
        mistake,
    }
}

struct Pair {
    first: Graph,
    second: Graph,
    p2: Policy,
    last_training_outcome: i64,
}
impl Pair {
    fn new(p: &Policy, inputs: usize) -> Result<Self, String> {
        let mut p2 = p.clone();
        p2.target_total_activation = p.nn2_target_total_activation;
        Ok(Self {
            first: Graph::new(
                p,
                inputs,
                p.nn1_initial_neurons,
                p.nn1_initial_synapses,
                8,
                1,
            )?,
            second: Graph::new(&p2, 16, p.nn2_initial_neurons, p.nn2_initial_synapses, 4, 2)?,
            p2,
            last_training_outcome: 0,
        })
    }
    fn learn(&mut self, p: &Policy, f: &Feedback, scale: f32) {
        self.first
            .learn(p, &f.forecast, p.nn1_learning_rate * scale);
        self.second
            .learn(&self.p2, &f.utility, p.nn2_learning_rate * scale);
    }
    fn walk(
        &mut self,
        p: &Policy,
        days: &[Session],
        training: bool,
    ) -> Result<(String, String), String> {
        let mut ledger = Ledger::start(p);
        let mut records = Vec::new();
        let mut pending: Option<Feedback> = None;
        let mut ticks = [0usize; 2];
        let mut stable = [0usize; 2];
        let mut updates = 0;
        let mut last_update = self.last_training_outcome;
        for (i, d) in days.iter().enumerate() {
            if let Some(f) = pending.take() {
                self.learn(p, &f, p.online_test_learning_scale);
                updates += 1;
                last_update = days[i - 1].times[3];
            }
            let (y, t1, r1) = self.first.settle(p, &d.x, training)?;
            let naive = best(&y[..3]);
            let runner = (0..3)
                .filter(|a| *a != naive)
                .map(|a| y[a])
                .fold(f32::NEG_INFINITY, f32::max);
            let mut state = y.clone();
            state.extend([
                t1 as f32 / p.max_propagation_ticks as f32,
                r1,
                y[naive] - runner,
            ]);
            state.extend(ledger.weights().map(|v| v as f32));
            state.extend([ledger.turnover, (1. - ledger.wealth / ledger.peak) as f32]);
            let (q, t2, r2) = self.second.settle(&self.p2, &state, training)?;
            for (j, (t, r)) in [(t1, r1), (t2, r2)].into_iter().enumerate() {
                ticks[j] += t;
                stable[j] += usize::from(r <= p.stability_epsilon);
            }
            let action = best(&q);
            let margin = (p.signal_margin_bps / 10000.) as f32 * p.utility_scale;
            let chosen = if p.naive {
                naive
            } else if action != 0 && q[action] - q[0] > margin {
                action - 1
            } else {
                ledger.position.unwrap_or(2)
            };
            // No prices or realized labels from this session are read above this line.
            let f = targets(p, &ledger, d, chosen, &y, &q);
            let [night, fee, day] = ledger.mark(p, d, chosen)?;
            if training {
                self.learn(p, &f, 1.);
                self.last_training_outcome = d.times[3];
                updates += 1;
            } else {
                records.push(format!(r#"{{"date":"{}","times":{:?},"last_update":{last_update},"target":{chosen},"wealth":{},"overnight":{night},"retention":{fee},"intraday":{day},"ticks":[{t1},{t2}],"residual":[{r1},{r2}],"forecast":{y:?},"policy":{q:?},"mistake":{}}}"#,d.date,d.times,ledger.wealth,f.mistake));
                if f.mistake && p.online_test_learning_scale > 0. {
                    pending = Some(f);
                }
            }
        }
        Ok((
            format!(
                r#"{{"sessions":{},"ticks":{ticks:?},"stable":{stable:?},"updates":{updates}}}"#,
                days.len()
            ),
            records.join(",\n"),
        ))
    }
}
fn topology(graph: &Graph, births: usize, pruned: (usize, usize)) -> String {
    let (hidden, edges, cyclic) = graph.stats();
    format!(
        r#"{{"hidden":{hidden},"edges":{edges},"cyclic":{cyclic},"births":{births},"pruned":{},"isolated":{}}}"#,
        pruned.0, pruned.1
    )
}

/// Train both networks and return a deterministic JSON receipt and daily trace.
/// The panel itself is the run's single-file dataset manifest. The schema is
/// embedded so a caller cannot silently widen parameter bounds at runtime.
///
/// # Errors
/// Returns a diagnostic for malformed input, insufficient history, a collapsed
/// graph, invalid timestamps or non-finite arithmetic.
pub fn run(policy: &str, panel: &str) -> Result<String, String> {
    let p = Policy::parse(policy)?;
    let (train, test) = prepare(panel, &p)?;
    let inputs = train[0].x.len();
    let mut pair = Pair::new(&p, inputs)?;
    let mut cycles = Vec::new();
    for _ in 0..p.train_cycles {
        let births1 = pair.first.grow(&p);
        let births2 = pair.second.grow(&pair.p2);
        let (stats, _) = pair.walk(&p, &train, true)?;
        let died1 = pair.first.prune(&p);
        let died2 = pair.second.prune(&pair.p2);
        cycles.push(format!(
            r#"{{"training":{stats},"nn1":{},"nn2":{}}}"#,
            topology(&pair.first, births1, died1),
            topology(&pair.second, births2, died2)
        ));
    }
    let (stats, records) = pair.walk(&p, &test, false)?;
    Ok(format!(
        r#"{{"config_sha256":"{}","dataset_manifest_sha256":"{}","schema_sha256":"{}","seed_hex":"{}","crate_version":"{}","target_triple":"{}","inputs":{inputs},"cycles":[{}],"test":{stats},"daily":[{records}]}}"#,
        sha256_hex(policy.as_bytes()),
        sha256_hex(panel.as_bytes()),
        sha256_hex(SCHEMA.as_bytes()),
        p.seed_hex,
        crate_version(),
        crate_target_triple(),
        cycles.join(",")
    ))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::wire_json::{WireJsonValue as Value, parse_wire_json};
    use proptest::prelude::*;
    const CFG: &str = include_str!("../../../../configuration/fixtures/coupled-nn-small.json");
    const CSV: &str = include_str!("../../../../configuration/fixtures/coupled-nn.csv");
    fn receipt(c: &str) -> Value {
        parse_wire_json(&run(c, CSV).unwrap(), 16).unwrap()
    }
    #[test]
    fn prefix_invariant_self_financing() {
        let p = Policy::parse(CFG).unwrap();
        let btc = one_hot(0);
        let world = one_hot(1);
        let replay = |terminal| {
            let mut holding = [0.; 3];
            let mut wealth = 1.;
            [btc, world, terminal].map(|new| {
                wealth *= retention(holding, new, p.costs);
                holding = new;
                wealth
            })
        };
        let a = replay(world);
        let b = replay([0.5, 0.5, 0.]);
        assert_eq!(a[1] - b[1], 0.);
        assert_eq!(a[1], a[2]);
        assert!(b[2] < a[2]);
        assert_eq!(a[0], 0.998);
        assert!((a[1] - 0.998 * 0.998 * 0.9995).abs() < 1e-15);
    }
    #[test]
    fn overnight_plus_ten_intraday_minus_ten_loses_one_percent() {
        let p = Policy::parse(CFG).unwrap();
        let (_, mut days) = prepare(CSV, &p).unwrap();
        let mut ledger = Ledger::start(&p);
        ledger.position = Some(0);
        days[0].overnight[0] = 1.1;
        days[0].intraday[0] = 0.9;
        ledger.mark(&p, &days[0], 0).unwrap();
        assert!((ledger.wealth / p.initial_wealth - 0.99).abs() < 1e-12);
        ledger.wealth = f64::INFINITY;
        assert!(ledger.mark(&p, &days[0], 0).is_err());
    }
    #[test]
    fn delayed_update_only_after_realized_regret() {
        let result = receipt(CFG);
        let days = result.as_object().unwrap()["daily"].as_array().unwrap();
        let mut prior = 1577824400;
        let mut count = 0;
        for row in days {
            let d = row.as_object().unwrap();
            let times = d["times"].as_array().unwrap();
            assert_eq!(d["last_update"].as_u64_exact().unwrap(), prior);
            assert!(prior <= times[0].as_u64_exact().unwrap());
            if d["mistake"].as_bool().unwrap() {
                prior = times[3].as_u64_exact().unwrap();
                count += 1;
            }
        }
        assert!(count > 0);
        let frozen = receipt(&CFG.replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0",
        ));
        assert_eq!(
            frozen.as_object().unwrap()["test"].as_object().unwrap()["updates"]
                .as_u64_exact()
                .unwrap(),
            0
        );
    }
    #[test]
    fn target_switch_must_clear_costs_and_action_margin() {
        let p = Policy::parse(CFG).unwrap();
        let (_, mut days) = prepare(CSV, &p).unwrap();
        let mut ledger = Ledger::start(&p);
        ledger.position = Some(2);
        for (gross, switch) in [(1.001, false), (1.003, true)] {
            days[0].intraday = [gross, 1., 1.];
            let f = targets(&p, &ledger, &days[0], 2, &[0.; 8], &[0.; 4]);
            assert_eq!(f.mistake, switch);
            assert_eq!(f.forecast[4] > 0., switch);
            assert_eq!(f.utility[3], 0.);
            assert_eq!(f.utility[0], 0.);
        }
    }
    #[test]
    fn same_seed_exact_replay_different_seeds_change_trace() {
        let a = receipt(CFG);
        assert_eq!(a, receipt(CFG));
        assert_ne!(
            a.as_object().unwrap()["daily"],
            receipt(&CFG.replace("01010101", "02020202"))
                .as_object()
                .unwrap()["daily"]
        );
        let n = receipt(&CFG.replace("\"naive\": false", "\"naive\": true"));
        for row in n.as_object().unwrap()["daily"].as_array().unwrap() {
            let r = row.as_object().unwrap();
            let y: Vec<_> = r["forecast"]
                .as_array()
                .unwrap()
                .iter()
                .map(|x| x.as_f64_finite().unwrap() as f32)
                .collect();
            assert_eq!(r["target"].as_u64_exact().unwrap() as usize, best(&y[..3]));
        }
    }
    proptest! {
    #[test]
    fn arbitrary_split_balances_exactly(a in 0.0..1.0f64,b in 0.0..1.0f64,c in 0.0..0.1f64){
    let old=[a,1.-a,0.];let target=[b,1.-b,0.];let fees=[c,c/2.,0.];let z=retention(old,target,fees);
    let net:f64=(0..3).map(|i|{let d=z*target[i]-old[i];if d>=0.{d/(1.-fees[i])}else{d*(1.-fees[i])}}).sum();prop_assert!(net.abs()<1e-12);prop_assert!((0.0..=1.0).contains(&z));
    }
    }
}
