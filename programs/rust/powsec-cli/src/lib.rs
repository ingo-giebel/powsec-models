//! Command-line execution, metadata-driven runtime policy loading, and JSON receipt emission
//! for PoW Security Models (`v2.0`, Gates `M2.4` and `M3.4`, `PSM-REQ-001`, `PSM-REQ-002`,
//! `PSM-REQ-008`).
//!
//! All operational tolerances, JSON parser depth ceilings, thread-pool defaults, RQMC Sobol
//! confidence levels, backtest execution thresholds, and vector SVG rendering settings load from
//! `configuration/cli-runtime-policy.json` and `configuration/backtest-policy.json` and are
//! verified against their Draft 2020-12 schemas.

pub mod backtest;
pub mod backtest_policy;
pub mod backtest_svg;

pub use backtest_policy::{
    BacktestPolicy, DEFAULT_BACKTEST_POLICY_REL_PATH, DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
};

use core::fmt;
use core::sync::atomic::{AtomicU64, Ordering};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::Write;
use std::path::{Component, Path, PathBuf};

static TEMP_FILE_SEQ: AtomicU64 = AtomicU64::new(0);

use powsec_core::dataset::{DatasetMode, DatasetVerificationPolicy};
use powsec_core::orchestrator::ConservationTolerancePolicy;
use powsec_core::runner::{MonteCarloExecutionPolicy, RunnerError, execute_monte_carlo};
use powsec_core::scenario::{ScenarioError, ScenarioLoaderPolicy, load_verified_scenario_file};
use powsec_core::scenario_schema::{ScenarioSchemaContract, validate_safe_rel_json_path};
use powsec_core::sha256::sha256_hex;
use powsec_core::sobol::{SobolError, SobolExecutionPolicy, execute_sobol_sensitivity};
use powsec_core::wire_json::{WireJsonError, WireJsonNumber, WireJsonValue, parse_wire_json_bytes};
use powsec_core::{RunProvenance, crate_target_triple, crate_version};

/// Structural AST nesting ceiling sufficient to parse the fixed 5-level Draft 2020-12
/// `configuration/cli-runtime-policy.schema.json` document prior to loading configured
/// `max_json_depth`.
const POLICY_SCHEMA_AST_MAX_DEPTH: usize = 16;

/// Canonical repository-relative path to the CLI runtime policy JSON Schema.
pub const DEFAULT_POLICY_SCHEMA_REL_PATH: &str = "configuration/cli-runtime-policy.schema.json";

/// Canonical repository-relative path to the declared default CLI runtime policy JSON document.
pub const DEFAULT_POLICY_REL_PATH: &str = "configuration/cli-runtime-policy.json";

/// Typed errors returned by `powsec-cli` argument parsing, runtime policy validation, simulation
/// execution, and receipt output (`ENG-019`).
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq)]
pub enum CliError {
    /// Command-line invocation syntax or flag value was invalid.
    Usage {
        /// Human-readable explanation of the argument error.
        detail: String,
    },
    /// Runtime policy file or its JSON Schema could not be read or failed validation.
    InvalidRuntimePolicy {
        /// Repository-relative path of the policy or schema document.
        path: String,
        /// Human-readable explanation of the failed policy rule.
        detail: String,
    },
    /// Backtest policy file or its JSON Schema could not be read or failed validation.
    InvalidBacktestPolicy {
        /// Repository-relative path of the backtest policy or schema document.
        path: String,
        /// Human-readable explanation of the failed policy rule.
        detail: String,
    },
    /// Backtest orchestration, seal verification, or SVG/CSV serialization failed.
    Backtest {
        /// Human-readable explanation of the backtest failure.
        detail: String,
    },
    /// Scenario configuration or pinned dataset manifest failed validation.
    Scenario(ScenarioError),
    /// Parallel Monte Carlo runner returned a runtime or budget error.
    Runner(RunnerError),
    /// RQMC Owen-scrambled Sobol analyzer returned a runtime or budget error.
    Sobol(SobolError),
    /// Writing the emitted receipt to stdout or `--output` failed.
    OutputIo {
        /// Destination description (`"stdout"` or file path).
        destination: String,
        /// OS error detail.
        detail: String,
    },
}

impl fmt::Display for CliError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Usage { detail } => write!(f, "CLI usage error: {detail}"),
            Self::InvalidRuntimePolicy { path, detail } => {
                write!(f, "Invalid CLI runtime policy `{path}`: {detail}")
            }
            Self::InvalidBacktestPolicy { path, detail } => {
                write!(f, "Invalid backtest policy `{path}`: {detail}")
            }
            Self::Backtest { detail } => write!(f, "Backtest execution error: {detail}"),
            Self::Scenario(err) => write!(f, "Scenario validation error: {err}"),
            Self::Runner(err) => write!(f, "Monte Carlo runner error: {err}"),
            Self::Sobol(err) => write!(f, "Sobol sensitivity error: {err}"),
            Self::OutputIo {
                destination,
                detail,
            } => write!(f, "Failed writing output to `{destination}`: {detail}"),
        }
    }
}

impl std::error::Error for CliError {}

impl From<ScenarioError> for CliError {
    fn from(value: ScenarioError) -> Self {
        Self::Scenario(value)
    }
}

impl From<RunnerError> for CliError {
    fn from(value: RunnerError) -> Self {
        Self::Runner(value)
    }
}

impl From<SobolError> for CliError {
    fn from(value: SobolError) -> Self {
        Self::Sobol(value)
    }
}

/// Validated runtime policy loaded from `configuration/cli-runtime-policy.json` (`PSM-REQ-002`).
#[derive(Debug, Clone, PartialEq)]
pub struct CliRuntimePolicy {
    /// Policy identifier slug (`policy_id`).
    pub policy_id: String,
    /// SHA-256 hex digest of the raw policy JSON file.
    pub policy_sha256: String,
    /// Repository-relative path to `scenario.schema.json`.
    pub scenario_schema_rel_path: String,
    /// Maximum JSON AST nesting depth for scenario and dataset parsing.
    pub max_json_depth: usize,
    /// Maximum allowed Table 4 signaling share vs. count discrepancy.
    pub signaling_share_abs_tol: f64,
    /// Configured `rayon` thread count (`0` = automatic parallelism; `>= 1` = bounded thread pool).
    pub rayon_threads: usize,
    /// Two-sided confidence level in `(0.5, 1.0)` for replicate-based RQMC Student-$t$ intervals.
    pub sobol_confidence_level: f64,
    /// Step-level BTC, OTC, and USD conservation tolerance policy.
    pub conservation_tolerances: ConservationTolerancePolicy,
}

impl CliRuntimePolicy {
    /// Loads and validates `policy_rel_path` under `repo_root` against the structural and numeric
    /// bounds declared in `configuration/cli-runtime-policy.schema.json`.
    ///
    /// # Guarantees
    ///
    /// - Rejects path traversal, duplicate JSON keys, fractional integer tokens, unknown object
    ///   properties, and out-of-range numeric parameters using bounds extracted directly from
    ///   `cli-runtime-policy.schema.json` (`PSM-REQ-002`).
    ///
    /// # Caller requirements
    ///
    /// - `repo_root` must point to a checkout containing `configuration/cli-runtime-policy.schema.json`
    ///   and `policy_rel_path`.
    ///
    /// # Errors
    ///
    /// Returns [`CliError::InvalidRuntimePolicy`] if either file is unreadable, syntactically
    /// invalid, or violates any schema constraint.
    ///
    /// # Cancellation and commit point
    ///
    /// Read-only verification with zero filesystem mutations.
    ///
    /// # Non-guarantees
    ///
    /// Does not load or validate the target scenario JSON file itself.
    ///
    /// # Examples
    ///
    /// ```no_run
    /// use std::path::Path;
    /// use powsec_cli::{CliRuntimePolicy, DEFAULT_POLICY_REL_PATH};
    ///
    /// # fn main() -> Result<(), Box<dyn std::error::Error>> {
    /// let policy = CliRuntimePolicy::load_from_repo(Path::new("../../.."), DEFAULT_POLICY_REL_PATH)?;
    /// assert_eq!(policy.policy_id, "default-powsec-cli-policy");
    /// # Ok(())
    /// # }
    /// ```
    pub fn load_from_repo(repo_root: &Path, policy_rel_path: &str) -> Result<Self, CliError> {
        validate_safe_rel_json_path(policy_rel_path).map_err(|err| {
            CliError::InvalidRuntimePolicy {
                path: String::from(policy_rel_path),
                detail: err.to_string(),
            }
        })?;
        let schema_path = repo_root.join(DEFAULT_POLICY_SCHEMA_REL_PATH);
        let schema_bytes =
            fs::read(&schema_path).map_err(|err| CliError::InvalidRuntimePolicy {
                path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
                detail: err.to_string(),
            })?;
        let schema_wire = parse_wire_json_bytes(&schema_bytes, POLICY_SCHEMA_AST_MAX_DEPTH)
            .map_err(|err| CliError::InvalidRuntimePolicy {
                path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
                detail: err.to_string(),
            })?;

        let policy_path = repo_root.join(policy_rel_path);
        let policy_bytes =
            fs::read(&policy_path).map_err(|err| CliError::InvalidRuntimePolicy {
                path: String::from(policy_rel_path),
                detail: err.to_string(),
            })?;
        let policy_sha256 = sha256_hex(&policy_bytes);
        let policy_wire = parse_wire_json_bytes(&policy_bytes, POLICY_SCHEMA_AST_MAX_DEPTH)
            .map_err(|err| CliError::InvalidRuntimePolicy {
                path: String::from(policy_rel_path),
                detail: err.to_string(),
            })?;

        validate_and_decode_policy(&schema_wire, &policy_wire, policy_rel_path, policy_sha256)
    }

    /// Builds the [`ScenarioLoaderPolicy`] governed by this runtime policy.
    #[must_use]
    pub fn scenario_loader_policy(&self) -> ScenarioLoaderPolicy {
        ScenarioLoaderPolicy {
            schema_rel_path: self.scenario_schema_rel_path.clone(),
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: self.max_json_depth,
                signaling_share_abs_tol: self.signaling_share_abs_tol,
            },
        }
    }
}

#[derive(Debug, Clone, Copy)]
struct SchemaNumericBounds {
    min_inclusive: Option<f64>,
    min_exclusive: Option<f64>,
    max_inclusive: Option<f64>,
    max_exclusive: Option<f64>,
}

impl SchemaNumericBounds {
    fn from_prop(prop: &BTreeMap<String, WireJsonValue>, path: &str) -> Result<Self, CliError> {
        let extract = |key: &str| -> Result<Option<f64>, CliError> {
            match prop.get(key) {
                None => Ok(None),
                Some(v) => {
                    v.as_f64_finite()
                        .map(Some)
                        .map_err(|err| CliError::InvalidRuntimePolicy {
                            path: String::from(path),
                            detail: format!("schema bound `{key}` must be finite number: {err}"),
                        })
                }
            }
        };
        Ok(Self {
            min_inclusive: extract("minimum")?,
            min_exclusive: extract("exclusiveMinimum")?,
            max_inclusive: extract("maximum")?,
            max_exclusive: extract("exclusiveMaximum")?,
        })
    }

    fn check(&self, val: f64, field: &str, path: &str) -> Result<(), CliError> {
        if !val.is_finite() {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from(path),
                detail: format!("`{field}` must be finite"),
            });
        }
        if let Some(lo) = self.min_inclusive
            && val < lo
        {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from(path),
                detail: format!("`{field}` ({val}) is below minimum {lo}"),
            });
        }
        if let Some(lo_ex) = self.min_exclusive
            && val <= lo_ex
        {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from(path),
                detail: format!("`{field}` ({val}) must exceed {lo_ex}"),
            });
        }
        if let Some(hi) = self.max_inclusive
            && val > hi
        {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from(path),
                detail: format!("`{field}` ({val}) exceeds maximum {hi}"),
            });
        }
        if let Some(hi_ex) = self.max_exclusive
            && val >= hi_ex
        {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from(path),
                detail: format!("`{field}` ({val}) must be strictly below {hi_ex}"),
            });
        }
        Ok(())
    }
}

type SchemaAndInstanceMap<'a> = (
    &'a BTreeMap<String, WireJsonValue>,
    &'a BTreeMap<String, WireJsonValue>,
);

fn check_closed_required_object<'a>(
    schema_obj: &'a BTreeMap<String, WireJsonValue>,
    instance_val: &'a WireJsonValue,
    path: &str,
    label: &str,
) -> Result<SchemaAndInstanceMap<'a>, CliError> {
    let instance_obj = instance_val
        .as_object()
        .map_err(|err| CliError::InvalidRuntimePolicy {
            path: String::from(path),
            detail: format!("{label} must be a JSON object: {err}"),
        })?;
    let props = schema_obj
        .get("properties")
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
            detail: format!("schema missing `properties` on {label}"),
        })?;
    let req = schema_obj
        .get("required")
        .and_then(|v| v.as_array().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
            detail: format!("schema missing `required` on {label}"),
        })?;
    for req_item in req {
        let key = req_item
            .as_str()
            .map_err(|err| CliError::InvalidRuntimePolicy {
                path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
                detail: err.to_string(),
            })?;
        if !instance_obj.contains_key(key) {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from(path),
                detail: format!("missing required property `{key}` in {label}"),
            });
        }
    }
    let allowed: BTreeSet<&str> = props.keys().map(String::as_str).collect();
    for key in instance_obj.keys() {
        if !allowed.contains(key.as_str()) {
            return Err(CliError::InvalidRuntimePolicy {
                path: String::from(path),
                detail: format!("unknown property `{key}` is forbidden in {label}"),
            });
        }
    }
    Ok((props, instance_obj))
}

fn validate_and_decode_policy(
    schema_wire: &WireJsonValue,
    policy_wire: &WireJsonValue,
    policy_rel_path: &str,
    policy_sha256: String,
) -> Result<CliRuntimePolicy, CliError> {
    let root_schema = schema_wire
        .as_object()
        .map_err(|err| CliError::InvalidRuntimePolicy {
            path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
            detail: err.to_string(),
        })?;
    let (props, obj) =
        check_closed_required_object(root_schema, policy_wire, policy_rel_path, "root")?;

    // Check `$schema` enum from schema metadata.
    let schema_tag = obj
        .get("$schema")
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: String::from("missing `$schema`"),
        })?
        .as_str()
        .map_err(|err| CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: format!("`$schema` must be string: {err}"),
        })?;
    let allowed_schemas = props
        .get("$schema")
        .and_then(|v| v.as_object().ok())
        .and_then(|m| m.get("enum"))
        .and_then(|v| v.as_array().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
            detail: String::from("missing `$schema.enum`"),
        })?;
    let tag_ok = allowed_schemas
        .iter()
        .any(|item| item.as_str().ok() == Some(schema_tag));
    if !tag_ok {
        return Err(CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: format!("unrecognized `$schema` value `{schema_tag}`"),
        });
    }

    // Check `schema_version` const from schema metadata.
    let expected_ver = props
        .get("schema_version")
        .and_then(|v| v.as_object().ok())
        .and_then(|m| m.get("const"))
        .and_then(|v| v.as_str().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
            detail: String::from("missing `schema_version.const`"),
        })?;
    let actual_ver = obj
        .get("schema_version")
        .and_then(|v| v.as_str().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: String::from("`schema_version` must be string"),
        })?;
    if actual_ver != expected_ver {
        return Err(CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: format!("expected `schema_version` `{expected_ver}`, found `{actual_ver}`"),
        });
    }

    let policy_id = validate_slug_id(obj.get("policy_id"), "policy_id", policy_rel_path)?;

    let scenario_schema_rel_path = obj
        .get("scenario_schema_rel_path")
        .and_then(|v| v.as_str().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: String::from("`scenario_schema_rel_path` must be string"),
        })?;
    if !scenario_schema_rel_path.starts_with("configuration/") {
        return Err(CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: String::from("`scenario_schema_rel_path` must reside under `configuration/`"),
        });
    }
    validate_safe_rel_json_path(scenario_schema_rel_path).map_err(|err| {
        CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: err.to_string(),
        }
    })?;

    let max_json_depth =
        extract_bounded_u32(props, obj, "max_json_depth", policy_rel_path)? as usize;
    let rayon_threads = extract_bounded_u32(props, obj, "rayon_threads", policy_rel_path)? as usize;
    let signaling_share_abs_tol =
        extract_bounded_f64(props, obj, "signaling_share_abs_tol", policy_rel_path)?;
    let sobol_confidence_level =
        extract_bounded_f64(props, obj, "sobol_confidence_level", policy_rel_path)?;

    let tol_schema = props
        .get("conservation_tolerances")
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
            detail: String::from("missing `conservation_tolerances` schema"),
        })?;
    let tol_val =
        obj.get("conservation_tolerances")
            .ok_or_else(|| CliError::InvalidRuntimePolicy {
                path: String::from(policy_rel_path),
                detail: String::from("missing `conservation_tolerances`"),
            })?;
    let (tol_props, tol_obj) = check_closed_required_object(
        tol_schema,
        tol_val,
        policy_rel_path,
        "conservation_tolerances",
    )?;
    let conservation_tolerances = ConservationTolerancePolicy {
        btc_abs_tol: extract_bounded_f64(tol_props, tol_obj, "btc_abs_tol", policy_rel_path)?,
        btc_rel_tol: extract_bounded_f64(tol_props, tol_obj, "btc_rel_tol", policy_rel_path)?,
        usd_abs_tol: extract_bounded_f64(tol_props, tol_obj, "usd_abs_tol", policy_rel_path)?,
        usd_rel_tol: extract_bounded_f64(tol_props, tol_obj, "usd_rel_tol", policy_rel_path)?,
    };
    conservation_tolerances
        .validate()
        .map_err(|err| CliError::InvalidRuntimePolicy {
            path: String::from(policy_rel_path),
            detail: err.to_string(),
        })?;

    Ok(CliRuntimePolicy {
        policy_id,
        policy_sha256,
        scenario_schema_rel_path: String::from(scenario_schema_rel_path),
        max_json_depth,
        signaling_share_abs_tol,
        rayon_threads,
        sobol_confidence_level,
        conservation_tolerances,
    })
}

fn validate_slug_id(
    value: Option<&WireJsonValue>,
    field: &str,
    path: &str,
) -> Result<String, CliError> {
    let raw =
        value
            .and_then(|v| v.as_str().ok())
            .ok_or_else(|| CliError::InvalidRuntimePolicy {
                path: String::from(path),
                detail: format!("`{field}` must be string"),
            })?;
    let bytes = raw.as_bytes();
    let valid_len = (3..=64).contains(&bytes.len());
    let valid_first = bytes
        .first()
        .is_some_and(|b| b.is_ascii_lowercase() || b.is_ascii_digit());
    let valid_chars = bytes
        .iter()
        .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'-');
    if !valid_len || !valid_first || !valid_chars {
        return Err(CliError::InvalidRuntimePolicy {
            path: String::from(path),
            detail: format!("`{field}` (`{raw}`) violates slug identifier syntax"),
        });
    }
    Ok(String::from(raw))
}

fn extract_bounded_u32(
    props: &BTreeMap<String, WireJsonValue>,
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    path: &str,
) -> Result<u32, CliError> {
    let prop_schema = props
        .get(field)
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
            detail: format!("missing schema definition for `{field}`"),
        })?;
    let bounds = SchemaNumericBounds::from_prop(prop_schema, DEFAULT_POLICY_SCHEMA_REL_PATH)?;
    let val = obj
        .get(field)
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(path),
            detail: format!("missing `{field}`"),
        })?
        .as_u32_exact()
        .map_err(|err| CliError::InvalidRuntimePolicy {
            path: String::from(path),
            detail: format!("`{field}` must be an exact non-negative integer: {err}"),
        })?;
    bounds.check(f64::from(val), field, path)?;
    Ok(val)
}

fn extract_bounded_f64(
    props: &BTreeMap<String, WireJsonValue>,
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    path: &str,
) -> Result<f64, CliError> {
    let prop_schema = props
        .get(field)
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(DEFAULT_POLICY_SCHEMA_REL_PATH),
            detail: format!("missing schema definition for `{field}`"),
        })?;
    let bounds = SchemaNumericBounds::from_prop(prop_schema, DEFAULT_POLICY_SCHEMA_REL_PATH)?;
    let val = obj
        .get(field)
        .ok_or_else(|| CliError::InvalidRuntimePolicy {
            path: String::from(path),
            detail: format!("missing `{field}`"),
        })?
        .as_f64_finite()
        .map_err(|err| CliError::InvalidRuntimePolicy {
            path: String::from(path),
            detail: format!("`{field}` must be a finite number: {err}"),
        })?;
    bounds.check(val, field, path)?;
    Ok(val)
}

/// Parsed top-level CLI command for `powsec-cli`.
#[derive(Debug, Clone, PartialEq)]
pub enum CliCommand {
    /// Print CLI usage and exit cleanly.
    Help,
    /// Print crate version and compiler target triple and exit cleanly.
    Version,
    /// Validate a scenario JSON file, its Sobol coordinate transforms, and its SHA-256 dataset pins.
    Validate {
        /// Repository root directory containing `configuration/` and `data/`.
        repo_root: PathBuf,
        /// Repository-relative path to the CLI runtime policy JSON file.
        policy_rel_path: String,
        /// Repository-relative path to the scenario JSON file.
        scenario_rel_path: String,
        /// Optional output file path for the JSON validation receipt (`None` writes stdout).
        output_path: Option<PathBuf>,
    },
    /// Execute a parallel `rayon` coupled Monte Carlo simulation and emit a provenance-hashed receipt.
    Simulate {
        /// Repository root directory containing `configuration/` and `data/`.
        repo_root: PathBuf,
        /// Repository-relative path to the CLI runtime policy JSON file.
        policy_rel_path: String,
        /// Repository-relative path to the scenario JSON file.
        scenario_rel_path: String,
        /// Optional explicit `rayon` thread count override (`None` uses `policy.rayon_threads`).
        threads: Option<usize>,
        /// Optional trajectory count override (`None` uses `simulation.monte_carlo_paths`).
        paths: Option<u32>,
        /// Optional horizon step cap (`None` uses `simulation.total_steps`).
        max_steps: Option<u64>,
        /// Whether to serialize individual per-path summaries inside the JSON receipt.
        include_paths: bool,
        /// Optional output file path for the JSON receipt (`None` writes stdout).
        output_path: Option<PathBuf>,
    },
    /// Execute a parallel bijective RQMC Owen-scrambled Sobol sensitivity analysis.
    Sobol {
        /// Repository root directory containing `configuration/` and `data/`.
        repo_root: PathBuf,
        /// Repository-relative path to the CLI runtime policy JSON file.
        policy_rel_path: String,
        /// Repository-relative path to the scenario JSON file.
        scenario_rel_path: String,
        /// Optional explicit `rayon` thread count override (`None` uses `policy.rayon_threads`).
        threads: Option<usize>,
        /// Optional Owen-scramble replicate count override (`>= 2`).
        replicates: Option<u32>,
        /// Optional power-of-two base sample count override (`>= 16`).
        samples: Option<u32>,
        /// Optional common-random-number inner path count override (`>= 1`).
        inner_paths: Option<u32>,
        /// Optional horizon step cap (`None` uses `simulation.total_steps`).
        max_steps: Option<u64>,
        /// Optional two-sided confidence level override in `(0.5, 1.0)`.
        confidence_level: Option<f64>,
        /// Optional output file path for the JSON receipt (`None` writes stdout).
        output_path: Option<PathBuf>,
    },
    /// Execute Gate `M3.4` Regime 2 hindcast, Table 3 scorecard, Engine 1–5 ablation, 3-pillar
    /// early-warning validation, and deterministic vector SVG figure generation.
    Backtest {
        /// Repository root directory containing `configuration/` and `data/`.
        repo_root: PathBuf,
        /// Repository-relative path to the CLI runtime policy JSON file.
        policy_rel_path: String,
        /// Repository-relative path to the backtest policy JSON file.
        backtest_policy_rel_path: String,
        /// Optional scenario JSON path overriding `backtest-policy.json`.
        scenario_rel_path: Option<String>,
        /// Optional explicit `rayon` thread count override (`None` uses `policy.rayon_threads`).
        threads: Option<usize>,
        /// Optional hindcast trajectory count override (`None` uses `default_hindcast_paths`).
        paths: Option<u32>,
        /// Optional ablation trajectory count override (`None` uses `default_ablation_paths`).
        ablation_paths: Option<u32>,
        /// Required destination directory for deterministic JSON, CSV, and SVG artifacts.
        output_dir: PathBuf,
        /// Optional output file path for the master `backtest-manifest.json` receipt.
        output_path: Option<PathBuf>,
    },
}

/// Returns the deterministic human-readable CLI usage manual.
#[must_use]
pub fn usage_text() -> String {
    format!(
        "powsec-cli {ver} ({target})\n\
Coupled PoW Security Models v2 simulation runner and RQMC Sobol analyzer.\n\n\
USAGE:\n\
  powsec-cli <COMMAND> [OPTIONS]\n\n\
COMMANDS:\n\
  validate   Verify scenario schema, Sobol transforms, and SHA-256 dataset pins\n\
  simulate   Run parallel coupled six-stage Monte Carlo trajectories\n\
  sobol      Run bijective RQMC Owen-scrambled Sobol global sensitivity analysis\n\
  backtest   Run Regime 2 hindcast, Table 3 scorecard, ablation, early warning, and SVGs\n\
  help       Print this usage message\n\
  version    Print version and target triple\n\n\
SHARED OPTIONS:\n\
  --scenario <REL_PATH>         Repository-relative scenario JSON path (required for validate/simulate/sobol)\n\
  --repo-root <DIR>             Repository root directory (default: \".\")\n\
  --policy <REL_PATH>           Repository-relative CLI policy JSON (default: {DEFAULT_POLICY_REL_PATH})\n\
  --output <PATH>               Write JSON receipt to PATH instead of stdout\n\n\
SIMULATE OPTIONS:\n\
  --threads <N>                 Override Rayon worker thread count (0 = automatic)\n\
  --paths <M>                   Override Monte Carlo trajectory count\n\
  --max-steps <STEPS>           Cap executed steps per trajectory\n\
  --include-paths               Include individual per-trajectory summaries in JSON output\n\n\
SOBOL OPTIONS:\n\
  --threads <N>                 Override Rayon worker thread count (0 = automatic)\n\
  --replicates <R>              Override Owen-scramble replicate count (>= 2)\n\
  --samples <N>                 Override power-of-two Sobol sample count (>= 16)\n\
  --inner-paths <M>             Override common-random-number inner path count (>= 1)\n\
  --max-steps <STEPS>           Cap executed steps per inner trajectory\n\
  --confidence-level <C>        Override two-sided Student-t confidence level in (0.5, 1.0)\n\n\
BACKTEST OPTIONS:\n\
  --backtest-policy <REL_PATH>  Repository-relative backtest policy JSON (default: {DEFAULT_BACKTEST_POLICY_REL_PATH})\n\
  --scenario <REL_PATH>         Optional ex-ante scenario path overriding backtest policy\n\
  --threads <N>                 Override Rayon worker thread count (0 = automatic)\n\
  --paths <M>                   Override Regime 2 hindcast path count\n\
  --ablation-paths <M>          Override per-coalition ablation path count\n\
  --output-dir <DIR>            Destination directory for JSON, CSV, and SVG artifacts (required)\n",
        ver = crate_version(),
        target = crate_target_triple(),
    )
}

/// Parses raw command-line tokens (excluding `argv[0]`) into a typed [`CliCommand`].
///
/// # Errors
///
/// Returns [`CliError::Usage`] on unknown subcommands, unrecognized or duplicate flags, missing
/// required `--scenario`, or malformed numeric arguments.
///
/// # Examples
///
/// ```
/// use powsec_cli::{CliCommand, parse_cli_args};
///
/// let cmd = parse_cli_args(&[
///     String::from("validate"),
///     String::from("--scenario"),
///     String::from("configuration/baseline-bitcoin-2026.json"),
/// ])?;
/// assert!(matches!(cmd, CliCommand::Validate { .. }));
/// # Ok::<(), powsec_cli::CliError>(())
/// ```
pub fn parse_cli_args(args: &[String]) -> Result<CliCommand, CliError> {
    let Some(sub) = args.first().map(String::as_str) else {
        return Err(CliError::Usage {
            detail: String::from("missing subcommand; run `powsec-cli --help` for usage"),
        });
    };
    match sub {
        "--help" | "-h" | "help" => {
            if args.len() > 1 {
                return Err(CliError::Usage {
                    detail: String::from("`help` accepts no extra arguments"),
                });
            }
            Ok(CliCommand::Help)
        }
        "--version" | "-V" | "version" => {
            if args.len() > 1 {
                return Err(CliError::Usage {
                    detail: String::from("`version` accepts no extra arguments"),
                });
            }
            Ok(CliCommand::Version)
        }
        "validate" => parse_validate_flags(&args[1..]),
        "simulate" => parse_simulate_flags(&args[1..]),
        "sobol" => parse_sobol_flags(&args[1..]),
        "backtest" => parse_backtest_flags(&args[1..]),
        other => Err(CliError::Usage {
            detail: format!(
                "unknown subcommand `{other}`; expected `validate`, `simulate`, `sobol`, or `backtest`"
            ),
        }),
    }
}

fn split_flag_tokens(tokens: &[String]) -> Vec<String> {
    let mut flat = Vec::with_capacity(tokens.len());
    for tok in tokens {
        if let Some((flag, val)) = tok.split_once('=')
            && flag.starts_with("--")
        {
            flat.push(String::from(flag));
            flat.push(String::from(val));
        } else {
            flat.push(tok.clone());
        }
    }
    flat
}

fn next_flag_value<'a>(
    iter: &mut std::slice::Iter<'a, String>,
    flag: &str,
    seen: &mut BTreeSet<String>,
) -> Result<&'a str, CliError> {
    if !seen.insert(String::from(flag)) {
        return Err(CliError::Usage {
            detail: format!("duplicate option `{flag}`"),
        });
    }
    let Some(val) = iter.next() else {
        return Err(CliError::Usage {
            detail: format!("option `{flag}` requires a value"),
        });
    };
    if val.is_empty() {
        return Err(CliError::Usage {
            detail: format!("option `{flag}` value cannot be empty"),
        });
    }
    Ok(val.as_str())
}

fn parse_validate_flags(raw_tokens: &[String]) -> Result<CliCommand, CliError> {
    let tokens = split_flag_tokens(raw_tokens);
    let mut iter = tokens.iter();
    let mut seen = BTreeSet::new();
    let mut repo_root: Option<PathBuf> = None;
    let mut policy_rel_path: Option<String> = None;
    let mut scenario_rel_path: Option<String> = None;
    let mut output_path: Option<PathBuf> = None;

    while let Some(tok) = iter.next().map(String::as_str) {
        match tok {
            "--help" | "-h" => return Ok(CliCommand::Help),
            "--repo-root" => {
                repo_root = Some(PathBuf::from(next_flag_value(
                    &mut iter,
                    "--repo-root",
                    &mut seen,
                )?));
            }
            "--policy" => {
                policy_rel_path = Some(String::from(next_flag_value(
                    &mut iter, "--policy", &mut seen,
                )?));
            }
            "--scenario" => {
                scenario_rel_path = Some(String::from(next_flag_value(
                    &mut iter,
                    "--scenario",
                    &mut seen,
                )?));
            }
            "--output" => {
                output_path = Some(PathBuf::from(next_flag_value(
                    &mut iter, "--output", &mut seen,
                )?));
            }
            other => {
                return Err(CliError::Usage {
                    detail: format!("unrecognized option `{other}` for `validate`"),
                });
            }
        }
    }

    let scenario_rel_path = scenario_rel_path.ok_or_else(|| CliError::Usage {
        detail: String::from("`validate` requires `--scenario <REL_PATH>`"),
    })?;
    Ok(CliCommand::Validate {
        repo_root: repo_root.unwrap_or_else(|| PathBuf::from(".")),
        policy_rel_path: policy_rel_path.unwrap_or_else(|| String::from(DEFAULT_POLICY_REL_PATH)),
        scenario_rel_path,
        output_path,
    })
}

fn parse_simulate_flags(raw_tokens: &[String]) -> Result<CliCommand, CliError> {
    let tokens = split_flag_tokens(raw_tokens);
    let mut iter = tokens.iter();
    let mut seen = BTreeSet::new();
    let mut repo_root: Option<PathBuf> = None;
    let mut policy_rel_path: Option<String> = None;
    let mut scenario_rel_path: Option<String> = None;
    let mut threads: Option<usize> = None;
    let mut paths: Option<u32> = None;
    let mut max_steps: Option<u64> = None;
    let mut include_paths = false;
    let mut output_path: Option<PathBuf> = None;

    while let Some(tok) = iter.next().map(String::as_str) {
        match tok {
            "--help" | "-h" => return Ok(CliCommand::Help),
            "--repo-root" => {
                repo_root = Some(PathBuf::from(next_flag_value(
                    &mut iter,
                    "--repo-root",
                    &mut seen,
                )?));
            }
            "--policy" => {
                policy_rel_path = Some(String::from(next_flag_value(
                    &mut iter, "--policy", &mut seen,
                )?));
            }
            "--scenario" => {
                scenario_rel_path = Some(String::from(next_flag_value(
                    &mut iter,
                    "--scenario",
                    &mut seen,
                )?));
            }
            "--threads" => {
                let raw = next_flag_value(&mut iter, "--threads", &mut seen)?;
                threads = Some(raw.parse::<usize>().map_err(|_| CliError::Usage {
                    detail: format!("`--threads` requires a non-negative integer, found `{raw}`"),
                })?);
            }
            "--paths" => {
                let raw = next_flag_value(&mut iter, "--paths", &mut seen)?;
                paths = Some(raw.parse::<u32>().map_err(|_| CliError::Usage {
                    detail: format!("`--paths` requires a u32 integer, found `{raw}`"),
                })?);
            }
            "--max-steps" => {
                let raw = next_flag_value(&mut iter, "--max-steps", &mut seen)?;
                max_steps = Some(raw.parse::<u64>().map_err(|_| CliError::Usage {
                    detail: format!("`--max-steps` requires a u64 integer, found `{raw}`"),
                })?);
            }
            "--include-paths" => {
                if !seen.insert(String::from("--include-paths")) {
                    return Err(CliError::Usage {
                        detail: String::from("duplicate option `--include-paths`"),
                    });
                }
                include_paths = true;
            }
            "--output" => {
                output_path = Some(PathBuf::from(next_flag_value(
                    &mut iter, "--output", &mut seen,
                )?));
            }
            other => {
                return Err(CliError::Usage {
                    detail: format!("unrecognized option `{other}` for `simulate`"),
                });
            }
        }
    }

    let scenario_rel_path = scenario_rel_path.ok_or_else(|| CliError::Usage {
        detail: String::from("`simulate` requires `--scenario <REL_PATH>`"),
    })?;
    Ok(CliCommand::Simulate {
        repo_root: repo_root.unwrap_or_else(|| PathBuf::from(".")),
        policy_rel_path: policy_rel_path.unwrap_or_else(|| String::from(DEFAULT_POLICY_REL_PATH)),
        scenario_rel_path,
        threads,
        paths,
        max_steps,
        include_paths,
        output_path,
    })
}

fn parse_sobol_flags(raw_tokens: &[String]) -> Result<CliCommand, CliError> {
    let tokens = split_flag_tokens(raw_tokens);
    let mut iter = tokens.iter();
    let mut seen = BTreeSet::new();
    let mut repo_root: Option<PathBuf> = None;
    let mut policy_rel_path: Option<String> = None;
    let mut scenario_rel_path: Option<String> = None;
    let mut threads: Option<usize> = None;
    let mut replicates: Option<u32> = None;
    let mut samples: Option<u32> = None;
    let mut inner_paths: Option<u32> = None;
    let mut max_steps: Option<u64> = None;
    let mut confidence_level: Option<f64> = None;
    let mut output_path: Option<PathBuf> = None;

    while let Some(tok) = iter.next().map(String::as_str) {
        match tok {
            "--help" | "-h" => return Ok(CliCommand::Help),
            "--repo-root" => {
                repo_root = Some(PathBuf::from(next_flag_value(
                    &mut iter,
                    "--repo-root",
                    &mut seen,
                )?));
            }
            "--policy" => {
                policy_rel_path = Some(String::from(next_flag_value(
                    &mut iter, "--policy", &mut seen,
                )?));
            }
            "--scenario" => {
                scenario_rel_path = Some(String::from(next_flag_value(
                    &mut iter,
                    "--scenario",
                    &mut seen,
                )?));
            }
            "--threads" => {
                let raw = next_flag_value(&mut iter, "--threads", &mut seen)?;
                threads = Some(raw.parse::<usize>().map_err(|_| CliError::Usage {
                    detail: format!("`--threads` requires a non-negative integer, found `{raw}`"),
                })?);
            }
            "--replicates" => {
                let raw = next_flag_value(&mut iter, "--replicates", &mut seen)?;
                replicates = Some(raw.parse::<u32>().map_err(|_| CliError::Usage {
                    detail: format!("`--replicates` requires a u32 integer, found `{raw}`"),
                })?);
            }
            "--samples" => {
                let raw = next_flag_value(&mut iter, "--samples", &mut seen)?;
                samples = Some(raw.parse::<u32>().map_err(|_| CliError::Usage {
                    detail: format!("`--samples` requires a u32 integer, found `{raw}`"),
                })?);
            }
            "--inner-paths" => {
                let raw = next_flag_value(&mut iter, "--inner-paths", &mut seen)?;
                inner_paths = Some(raw.parse::<u32>().map_err(|_| CliError::Usage {
                    detail: format!("`--inner-paths` requires a u32 integer, found `{raw}`"),
                })?);
            }
            "--max-steps" => {
                let raw = next_flag_value(&mut iter, "--max-steps", &mut seen)?;
                max_steps = Some(raw.parse::<u64>().map_err(|_| CliError::Usage {
                    detail: format!("`--max-steps` requires a u64 integer, found `{raw}`"),
                })?);
            }
            "--confidence-level" => {
                let raw = next_flag_value(&mut iter, "--confidence-level", &mut seen)?;
                let parsed = raw.parse::<f64>().map_err(|_| CliError::Usage {
                    detail: format!("`--confidence-level` requires a finite float, found `{raw}`"),
                })?;
                if !parsed.is_finite() {
                    return Err(CliError::Usage {
                        detail: String::from("`--confidence-level` must be finite"),
                    });
                }
                confidence_level = Some(parsed);
            }
            "--output" => {
                output_path = Some(PathBuf::from(next_flag_value(
                    &mut iter, "--output", &mut seen,
                )?));
            }
            other => {
                return Err(CliError::Usage {
                    detail: format!("unrecognized option `{other}` for `sobol`"),
                });
            }
        }
    }

    let scenario_rel_path = scenario_rel_path.ok_or_else(|| CliError::Usage {
        detail: String::from("`sobol` requires `--scenario <REL_PATH>`"),
    })?;
    Ok(CliCommand::Sobol {
        repo_root: repo_root.unwrap_or_else(|| PathBuf::from(".")),
        policy_rel_path: policy_rel_path.unwrap_or_else(|| String::from(DEFAULT_POLICY_REL_PATH)),
        scenario_rel_path,
        threads,
        replicates,
        samples,
        inner_paths,
        max_steps,
        confidence_level,
        output_path,
    })
}

fn parse_backtest_flags(raw_tokens: &[String]) -> Result<CliCommand, CliError> {
    let tokens = split_flag_tokens(raw_tokens);
    let mut iter = tokens.iter();
    let mut seen = BTreeSet::new();
    let mut repo_root: Option<PathBuf> = None;
    let mut policy_rel_path: Option<String> = None;
    let mut backtest_policy_rel_path: Option<String> = None;
    let mut scenario_rel_path: Option<String> = None;
    let mut threads: Option<usize> = None;
    let mut paths: Option<u32> = None;
    let mut ablation_paths: Option<u32> = None;
    let mut output_dir: Option<PathBuf> = None;
    let mut output_path: Option<PathBuf> = None;

    while let Some(tok) = iter.next().map(String::as_str) {
        match tok {
            "--help" | "-h" => return Ok(CliCommand::Help),
            "--repo-root" => {
                repo_root = Some(PathBuf::from(next_flag_value(
                    &mut iter,
                    "--repo-root",
                    &mut seen,
                )?));
            }
            "--policy" => {
                policy_rel_path = Some(String::from(next_flag_value(
                    &mut iter, "--policy", &mut seen,
                )?));
            }
            "--backtest-policy" => {
                backtest_policy_rel_path = Some(String::from(next_flag_value(
                    &mut iter,
                    "--backtest-policy",
                    &mut seen,
                )?));
            }
            "--scenario" => {
                scenario_rel_path = Some(String::from(next_flag_value(
                    &mut iter,
                    "--scenario",
                    &mut seen,
                )?));
            }
            "--threads" => {
                let raw = next_flag_value(&mut iter, "--threads", &mut seen)?;
                threads = Some(raw.parse::<usize>().map_err(|_| CliError::Usage {
                    detail: format!("`--threads` requires a non-negative integer, found `{raw}`"),
                })?);
            }
            "--paths" => {
                let raw = next_flag_value(&mut iter, "--paths", &mut seen)?;
                paths = Some(raw.parse::<u32>().map_err(|_| CliError::Usage {
                    detail: format!("`--paths` requires a u32 integer, found `{raw}`"),
                })?);
            }
            "--ablation-paths" => {
                let raw = next_flag_value(&mut iter, "--ablation-paths", &mut seen)?;
                ablation_paths = Some(raw.parse::<u32>().map_err(|_| CliError::Usage {
                    detail: format!("`--ablation-paths` requires a u32 integer, found `{raw}`"),
                })?);
            }
            "--output-dir" => {
                output_dir = Some(PathBuf::from(next_flag_value(
                    &mut iter,
                    "--output-dir",
                    &mut seen,
                )?));
            }
            "--output" => {
                output_path = Some(PathBuf::from(next_flag_value(
                    &mut iter, "--output", &mut seen,
                )?));
            }
            other => {
                return Err(CliError::Usage {
                    detail: format!("unrecognized option `{other}` for `backtest`"),
                });
            }
        }
    }

    let output_dir = output_dir.ok_or_else(|| CliError::Usage {
        detail: String::from("`backtest` requires `--output-dir <DIR>`"),
    })?;
    Ok(CliCommand::Backtest {
        repo_root: repo_root.unwrap_or_else(|| PathBuf::from(".")),
        policy_rel_path: policy_rel_path.unwrap_or_else(|| String::from(DEFAULT_POLICY_REL_PATH)),
        backtest_policy_rel_path: backtest_policy_rel_path
            .unwrap_or_else(|| String::from(DEFAULT_BACKTEST_POLICY_REL_PATH)),
        scenario_rel_path,
        threads,
        paths,
        ablation_paths,
        output_dir,
        output_path,
    })
}

/// Executes a parsed [`CliCommand`] and returns the rendered UTF-8 output payload (written to
/// `--output` if configured, or returned for stdout emission when `output_path` is `None`).
///
/// # Guarantees
///
/// - Enforces full `PSM-REQ-002` runtime policy validation, scenario schema validation, Sobol
///   image validation, and SHA-256 dataset manifest pin verification before any trajectory runs.
/// - Emits deterministic two-space-indented RFC 8259 UTF-8 JSON receipts carrying complete
///   `PSM-REQ-008` provenance metadata.
///
/// # Caller requirements
///
/// - `command` must specify a readable `repo_root`, `policy_rel_path`, and `scenario_rel_path`.
///
/// # Errors
///
/// Returns [`CliError`] if policy loading, scenario verification, simulation/Sobol execution, or
/// output file creation fails.
///
/// # Cancellation and commit point
///
/// When `output_path` is `Some(path)`, writes the rendered JSON receipt only after validation and
/// simulation complete without error.
///
/// # Non-guarantees
///
/// Does not write to stdout directly; returns `Ok(Some(text))` when stdout delivery is requested
/// and `Ok(None)` when the payload was written to `output_path`.
///
/// # Examples
///
/// ```no_run
/// use std::path::PathBuf;
/// use powsec_cli::{CliCommand, DEFAULT_POLICY_REL_PATH, execute_cli_command};
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let out = execute_cli_command(&CliCommand::Validate {
///     repo_root: PathBuf::from("../../.."),
///     policy_rel_path: String::from(DEFAULT_POLICY_REL_PATH),
///     scenario_rel_path: String::from("configuration/baseline-bitcoin-2026.json"),
///     output_path: None,
/// })?;
/// assert!(out.is_some());
/// # Ok(())
/// # }
/// ```
pub fn execute_cli_command(command: &CliCommand) -> Result<Option<String>, CliError> {
    match command {
        CliCommand::Help => Ok(Some(usage_text())),
        CliCommand::Version => Ok(Some(format!(
            "powsec-cli {} ({})\n",
            crate_version(),
            crate_target_triple()
        ))),
        CliCommand::Validate {
            repo_root,
            policy_rel_path,
            scenario_rel_path,
            output_path,
        } => {
            let policy = CliRuntimePolicy::load_from_repo(repo_root, policy_rel_path)?;
            let verified = load_verified_scenario_file(
                repo_root,
                scenario_rel_path,
                &policy.scenario_loader_policy(),
            )?;
            let provenance = RunProvenance::from_verified_scenario(&verified)
                .with_policy_sha256(policy.policy_sha256.clone());
            let dataset_mode = match verified.dataset_manifest.dataset_mode {
                DatasetMode::Synthetic => "synthetic",
                DatasetMode::Empirical => "empirical",
            };
            let mut map = BTreeMap::new();
            map.insert(
                String::from("dataset_cutoff_utc"),
                WireJsonValue::String(verified.dataset_manifest.cutoff_utc.clone()),
            );
            map.insert(
                String::from("dataset_mode"),
                WireJsonValue::String(String::from(dataset_mode)),
            );
            map.insert(
                String::from("policy_id"),
                WireJsonValue::String(policy.policy_id),
            );
            map.insert(
                String::from("policy_sha256"),
                WireJsonValue::String(policy.policy_sha256),
            );
            map.insert(String::from("provenance"), provenance.to_wire_json());
            map.insert(
                String::from("receipt_kind"),
                WireJsonValue::String(String::from("validation")),
            );
            map.insert(
                String::from("sobol_dimensions_count"),
                WireJsonValue::Number(WireJsonNumber::UnsignedInt(
                    verified.config.simulation.sobol_dimensions.len() as u64,
                )),
            );
            map.insert(
                String::from("total_steps"),
                WireJsonValue::Number(WireJsonNumber::UnsignedInt(
                    verified.config.simulation.total_steps,
                )),
            );
            map.insert(
                String::from("verified_dataset_sources_count"),
                WireJsonValue::Number(WireJsonNumber::UnsignedInt(
                    verified.dataset_manifest.sources.len() as u64,
                )),
            );
            let payload = WireJsonValue::Object(map)
                .to_pretty_json()
                .map_err(|err| CliError::Runner(RunnerError::JsonEncode(err)))?;
            deliver_payload(payload, output_path.as_deref())
        }
        CliCommand::Simulate {
            repo_root,
            policy_rel_path,
            scenario_rel_path,
            threads,
            paths,
            max_steps,
            include_paths,
            output_path,
        } => {
            let policy = CliRuntimePolicy::load_from_repo(repo_root, policy_rel_path)?;
            let verified = load_verified_scenario_file(
                repo_root,
                scenario_rel_path,
                &policy.scenario_loader_policy(),
            )?;
            let exec_policy = MonteCarloExecutionPolicy {
                rayon_threads: threads.unwrap_or(policy.rayon_threads),
                override_paths: *paths,
                override_max_steps: *max_steps,
                conservation_policy: policy.conservation_tolerances,
            };
            let mut receipt = execute_monte_carlo(&verified, &exec_policy)?;
            receipt.provenance = receipt.provenance.with_policy_sha256(policy.policy_sha256);
            let payload = receipt.to_pretty_json(*include_paths)?;
            deliver_payload(payload, output_path.as_deref())
        }
        CliCommand::Sobol {
            repo_root,
            policy_rel_path,
            scenario_rel_path,
            threads,
            replicates,
            samples,
            inner_paths,
            max_steps,
            confidence_level,
            output_path,
        } => {
            let policy = CliRuntimePolicy::load_from_repo(repo_root, policy_rel_path)?;
            let loader_policy = policy.scenario_loader_policy();
            let schema = ScenarioSchemaContract::from_file(
                repo_root,
                &loader_policy.schema_rel_path,
                loader_policy.dataset_policy.max_json_depth,
            )?;
            let verified =
                load_verified_scenario_file(repo_root, scenario_rel_path, &loader_policy)?;
            let exec_policy = SobolExecutionPolicy {
                rayon_threads: threads.unwrap_or(policy.rayon_threads),
                confidence_level: confidence_level.unwrap_or(policy.sobol_confidence_level),
                override_replicates: *replicates,
                override_samples: *samples,
                override_inner_paths: *inner_paths,
                override_max_steps: *max_steps,
                conservation_policy: policy.conservation_tolerances,
            };
            let mut receipt = execute_sobol_sensitivity(&verified, &schema, &exec_policy)?;
            receipt.provenance = receipt.provenance.with_policy_sha256(policy.policy_sha256);
            let payload = receipt.to_pretty_json()?;
            deliver_payload(payload, output_path.as_deref())
        }
        CliCommand::Backtest {
            repo_root,
            policy_rel_path,
            backtest_policy_rel_path,
            scenario_rel_path,
            threads,
            paths,
            ablation_paths,
            output_dir,
            output_path,
        } => {
            if let Some(out) = output_path.as_deref() {
                reject_backtest_output_collision(output_dir, out)?;
            }
            let payload = backtest::execute_backtest_pipeline(&backtest::BacktestRequest {
                repo_root,
                policy_rel_path,
                backtest_policy_rel_path,
                scenario_override_rel_path: scenario_rel_path.as_deref(),
                threads_override: *threads,
                paths_override: *paths,
                ablation_paths_override: *ablation_paths,
                output_dir,
            })?;
            let result = deliver_payload(payload, output_path.as_deref())?;
            if output_path.is_some() {
                backtest::verify_published_bundle(output_dir)?;
            }
            Ok(result)
        }
    }
}

fn resolve_path_stepwise_with_hops(path: &Path, hops_left: u8) -> (PathBuf, Vec<String>) {
    let abs = if path.is_absolute() {
        path.to_path_buf()
    } else {
        std::env::current_dir()
            .map(|cwd| cwd.join(path))
            .unwrap_or_else(|_| path.to_path_buf())
    };
    let mut existing = PathBuf::new();
    let mut trailing: Vec<String> = Vec::new();
    for comp in abs.components() {
        match comp {
            Component::Prefix(p) => {
                if trailing.is_empty() {
                    existing.push(p.as_os_str());
                }
            }
            Component::RootDir => {
                if trailing.is_empty() {
                    existing.push(Component::RootDir.as_os_str());
                }
            }
            Component::CurDir => {}
            Component::ParentDir => {
                if let Some(_popped) = trailing.pop() {
                    // Pop non-existent trailing component.
                } else {
                    if let Ok(canon) = fs::canonicalize(&existing) {
                        existing = canon;
                    }
                    existing.pop();
                }
            }
            Component::Normal(seg) => {
                if trailing.is_empty() {
                    let next = existing.join(seg);
                    if let Ok(canon) = fs::canonicalize(&next) {
                        existing = canon;
                    } else if hops_left > 0
                        && let Ok(meta) = fs::symlink_metadata(&next)
                        && meta.file_type().is_symlink()
                        && let Ok(target) = fs::read_link(&next)
                    {
                        let joined = if target.is_absolute() {
                            target
                        } else {
                            existing.join(target)
                        };
                        let (res_base, res_tail) =
                            resolve_path_stepwise_with_hops(&joined, hops_left - 1);
                        existing = res_base;
                        trailing = res_tail;
                    } else {
                        trailing.push(seg.to_string_lossy().into_owned());
                    }
                } else {
                    trailing.push(seg.to_string_lossy().into_owned());
                }
            }
        }
    }
    if trailing.is_empty()
        && let Ok(canon) = fs::canonicalize(&existing)
    {
        existing = canon;
    }
    (existing, trailing)
}

fn path_components_vec(base: &Path, tail: &[String]) -> Vec<String> {
    let mut parts: Vec<String> = base
        .components()
        .map(|c| c.as_os_str().to_string_lossy().into_owned())
        .collect();
    parts.extend(tail.iter().cloned());
    parts
}

fn segment_names_alias(a: &str, b: &str) -> bool {
    a == b || a.eq_ignore_ascii_case(b) || a.to_lowercase() == b.to_lowercase()
}

fn paths_alias_case_insensitive(a: &[String], b: &[String]) -> bool {
    a.len() == b.len()
        && a.iter()
            .zip(b.iter())
            .all(|(x, y)| segment_names_alias(x, y))
}

#[cfg(unix)]
fn same_existing_file(a: &Path, b: &Path) -> bool {
    use std::os::unix::fs::MetadataExt;
    match (fs::metadata(a), fs::metadata(b)) {
        (Ok(ma), Ok(mb)) => ma.dev() == mb.dev() && ma.ino() == mb.ino(),
        _ => false,
    }
}

#[cfg(not(unix))]
fn same_existing_file(_a: &Path, _b: &Path) -> bool {
    false
}

/// Rejects any `--output` destination that aliases a reserved artifact filename inside
/// `output_dir` (including `backtest-manifest.json`, symlinks, `..` traversal across symlinks,
/// and ASCII/Unicode case variants of absent components on case-insensitive filesystems) before
/// running the backtest pipeline.
pub fn reject_backtest_output_collision(
    output_dir: &Path,
    output_path: &Path,
) -> Result<(), CliError> {
    let (out_base, out_tail) = resolve_path_stepwise_with_hops(output_path, 16);
    let (dir_base, dir_tail) = resolve_path_stepwise_with_hops(output_dir, 16);
    let out_parts = path_components_vec(&out_base, &out_tail);
    let dir_parts = path_components_vec(&dir_base, &dir_tail);

    for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
        let mut reserved_parts = dir_parts.clone();
        reserved_parts.push(String::from(*reserved));
        let reserved_path = output_dir.join(reserved);
        if paths_alias_case_insensitive(&out_parts, &reserved_parts)
            || same_existing_file(output_path, &reserved_path)
        {
            return Err(CliError::Usage {
                detail: format!(
                    "`--output` (`{}`) collides with reserved backtest artifact `{}` inside `--output-dir` (`{}`)",
                    output_path.display(),
                    reserved,
                    output_dir.display(),
                ),
            });
        }
    }
    Ok(())
}

fn deliver_payload(
    payload: String,
    output_path: Option<&Path>,
) -> Result<Option<String>, CliError> {
    if let Some(dest) = output_path {
        if dest.is_dir() {
            return Err(CliError::OutputIo {
                destination: dest.display().to_string(),
                detail: String::from("destination path is a directory"),
            });
        }
        let parent = match dest.parent() {
            Some(p) if !p.as_os_str().is_empty() => p,
            _ => Path::new("."),
        };
        fs::create_dir_all(parent).map_err(|err| CliError::OutputIo {
            destination: dest.display().to_string(),
            detail: err.to_string(),
        })?;
        let fname = dest
            .file_name()
            .and_then(|s| s.to_str())
            .unwrap_or("output");
        let pid = std::process::id();
        let mut owned_tmp: Option<(PathBuf, fs::File)> = None;
        for _ in 0..1024 {
            let seq = TEMP_FILE_SEQ.fetch_add(1, Ordering::Relaxed);
            let candidate = parent.join(format!(".{fname}.tmp.{pid}.{seq}"));
            match fs::OpenOptions::new()
                .write(true)
                .create_new(true)
                .open(&candidate)
            {
                Ok(file) => {
                    owned_tmp = Some((candidate, file));
                    break;
                }
                Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => continue,
                Err(err) => {
                    return Err(CliError::OutputIo {
                        destination: candidate.display().to_string(),
                        detail: err.to_string(),
                    });
                }
            }
        }
        let Some((tmp, mut file)) = owned_tmp else {
            return Err(CliError::OutputIo {
                destination: dest.display().to_string(),
                detail: String::from("exhausted attempts creating exclusive temporary file"),
            });
        };
        let write_res = file
            .write_all(payload.as_bytes())
            .and_then(|()| file.sync_all());
        drop(file);
        if let Err(err) = write_res {
            let _ = fs::remove_file(&tmp);
            return Err(CliError::OutputIo {
                destination: tmp.display().to_string(),
                detail: err.to_string(),
            });
        }
        if let Err(err) = fs::rename(&tmp, dest) {
            let _ = fs::remove_file(&tmp);
            return Err(CliError::OutputIo {
                destination: dest.display().to_string(),
                detail: err.to_string(),
            });
        }
        Ok(None)
    } else {
        Ok(Some(payload))
    }
}

/// Runs `powsec-cli` over `args` (excluding `argv[0]`) and writes any stdout output to `stdout`.
///
/// # Errors
///
/// Returns [`CliError`] on invalid arguments, validation/simulation errors, or stdout write errors.
pub fn run_cli_with_writer<W: Write>(args: &[String], mut stdout: W) -> Result<(), CliError> {
    let command = parse_cli_args(args)?;
    if let Some(text) = execute_cli_command(&command)? {
        stdout
            .write_all(text.as_bytes())
            .and_then(|()| stdout.flush())
            .map_err(|err| CliError::OutputIo {
                destination: String::from("stdout"),
                detail: err.to_string(),
            })?;
    }
    Ok(())
}

impl From<WireJsonError> for CliError {
    fn from(value: WireJsonError) -> Self {
        Self::Runner(RunnerError::JsonEncode(value))
    }
}

#[cfg(test)]
mod tests {
    use std::fs;
    use std::path::PathBuf;

    use super::*;

    fn repo_root() -> PathBuf {
        PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
    }

    fn vec_s(items: &[&str]) -> Vec<String> {
        items.iter().map(|s| String::from(*s)).collect()
    }

    #[test]
    fn cli_parser_rejects_missing_duplicate_empty_and_malformed_flags() {
        assert!(matches!(parse_cli_args(&[]), Err(CliError::Usage { .. })));
        assert!(matches!(
            parse_cli_args(&vec_s(&["help", "extra"])),
            Err(CliError::Usage { .. })
        ));
        assert!(matches!(
            parse_cli_args(&vec_s(&["version", "extra"])),
            Err(CliError::Usage { .. })
        ));
        assert_eq!(
            parse_cli_args(&vec_s(&["validate", "-h"])),
            Ok(CliCommand::Help)
        );
        assert_eq!(
            parse_cli_args(&vec_s(&["simulate", "--help"])),
            Ok(CliCommand::Help)
        );
        assert_eq!(
            parse_cli_args(&vec_s(&["sobol", "-h"])),
            Ok(CliCommand::Help)
        );

        let bad_cases: &[&[&str]] = &[
            &["validate"],
            &["validate", "--unknown"],
            &["validate", "--scenario"],
            &["validate", "--scenario="],
            &["validate", "--scenario", "a.json", "--scenario", "b.json"],
            &["simulate"],
            &["simulate", "--bad"],
            &["simulate", "--scenario", "a.json", "--threads", "abc"],
            &["simulate", "--scenario", "a.json", "--paths", "-1"],
            &["simulate", "--scenario", "a.json", "--max-steps", "nan"],
            &[
                "simulate",
                "--scenario",
                "a.json",
                "--include-paths",
                "--include-paths",
            ],
            &["sobol"],
            &["sobol", "--bad"],
            &["sobol", "--scenario", "a.json", "--threads", "bad"],
            &["sobol", "--scenario", "a.json", "--replicates", "bad"],
            &["sobol", "--scenario", "a.json", "--samples", "bad"],
            &["sobol", "--scenario", "a.json", "--inner-paths", "bad"],
            &["sobol", "--scenario", "a.json", "--max-steps", "bad"],
            &["sobol", "--scenario", "a.json", "--confidence-level", "bad"],
            &["sobol", "--scenario", "a.json", "--confidence-level", "NaN"],
        ];
        for case in bad_cases {
            let res = parse_cli_args(&vec_s(case));
            assert!(
                matches!(res, Err(CliError::Usage { .. })),
                "expected usage error for {case:?}, got {res:?}"
            );
        }
    }

    #[test]
    fn cli_parser_accepts_all_validate_simulate_and_sobol_options_and_formats_errors() {
        let val_cmd = parse_cli_args(&vec_s(&[
            "validate",
            "--repo-root=..",
            "--policy=configuration/cli-runtime-policy.json",
            "--scenario=configuration/baseline-bitcoin-2026.json",
            "--output=/tmp/out.json",
        ]))
        .expect("parse validate");
        assert!(matches!(val_cmd, CliCommand::Validate { .. }));

        let sim_cmd = parse_cli_args(&vec_s(&[
            "simulate",
            "--repo-root",
            "..",
            "--policy",
            "configuration/cli-runtime-policy.json",
            "--scenario",
            "configuration/baseline-bitcoin-2026.json",
            "--threads=2",
            "--paths=4",
            "--max-steps=8",
            "--include-paths",
            "--output=/tmp/sim.json",
        ]))
        .expect("parse simulate");
        assert!(matches!(sim_cmd, CliCommand::Simulate { .. }));

        let sob_cmd = parse_cli_args(&vec_s(&[
            "sobol",
            "--repo-root",
            "..",
            "--policy",
            "configuration/cli-runtime-policy.json",
            "--scenario",
            "configuration/baseline-bitcoin-2026.json",
            "--threads",
            "2",
            "--replicates",
            "3",
            "--samples",
            "16",
            "--inner-paths",
            "2",
            "--max-steps",
            "4",
            "--confidence-level",
            "0.90",
            "--output",
            "/tmp/sobol.json",
        ]))
        .expect("parse sobol");
        assert!(matches!(sob_cmd, CliCommand::Sobol { .. }));

        // Exercise CliError Display and From impls.
        let errs = [
            CliError::Usage {
                detail: String::from("bad arg"),
            },
            CliError::InvalidRuntimePolicy {
                path: String::from("p.json"),
                detail: String::from("bad policy"),
            },
            CliError::from(ScenarioError::InvalidLoaderPolicy),
            CliError::from(RunnerError::ZeroPathsRequested),
            CliError::from(SobolError::ZeroInnerPaths),
            CliError::from(WireJsonError::ZeroMaxDepth),
            CliError::OutputIo {
                destination: String::from("stdout"),
                detail: String::from("broken pipe"),
            },
        ];
        for e in errs {
            assert!(!e.to_string().is_empty());
        }
    }

    #[test]
    fn runtime_policy_loader_rejects_malformed_and_out_of_range_policies() {
        let root = repo_root();
        // Path traversal rejected.
        assert!(CliRuntimePolicy::load_from_repo(&root, "../bad.json").is_err());
        // Missing file rejected.
        assert!(
            CliRuntimePolicy::load_from_repo(&root, "configuration/nonexistent-policy.json")
                .is_err()
        );

        let schema_bytes =
            fs::read(root.join(DEFAULT_POLICY_SCHEMA_REL_PATH)).expect("read policy schema");
        let schema_wire =
            parse_wire_json_bytes(&schema_bytes, POLICY_SCHEMA_AST_MAX_DEPTH).expect("schema");

        let invalid_payloads = [
            r#"{"$schema":"bad","schema_version":"0.1.0","policy_id":"abc","scenario_schema_rel_path":"configuration/scenario.schema.json","max_json_depth":32,"signaling_share_abs_tol":1e-6,"rayon_threads":0,"sobol_confidence_level":0.95,"conservation_tolerances":{"btc_abs_tol":1e-9,"btc_rel_tol":1e-12,"usd_abs_tol":1e-4,"usd_rel_tol":1e-12}}"#,
            r#"{"$schema":"cli-runtime-policy.schema.json","schema_version":"9.9.9","policy_id":"abc","scenario_schema_rel_path":"configuration/scenario.schema.json","max_json_depth":32,"signaling_share_abs_tol":1e-6,"rayon_threads":0,"sobol_confidence_level":0.95,"conservation_tolerances":{"btc_abs_tol":1e-9,"btc_rel_tol":1e-12,"usd_abs_tol":1e-4,"usd_rel_tol":1e-12}}"#,
            r#"{"$schema":"cli-runtime-policy.schema.json","schema_version":"0.1.0","policy_id":"BAD_SLUG","scenario_schema_rel_path":"configuration/scenario.schema.json","max_json_depth":32,"signaling_share_abs_tol":1e-6,"rayon_threads":0,"sobol_confidence_level":0.95,"conservation_tolerances":{"btc_abs_tol":1e-9,"btc_rel_tol":1e-12,"usd_abs_tol":1e-4,"usd_rel_tol":1e-12}}"#,
            r#"{"$schema":"cli-runtime-policy.schema.json","schema_version":"0.1.0","policy_id":"abc","scenario_schema_rel_path":"data/other.json","max_json_depth":32,"signaling_share_abs_tol":1e-6,"rayon_threads":0,"sobol_confidence_level":0.95,"conservation_tolerances":{"btc_abs_tol":1e-9,"btc_rel_tol":1e-12,"usd_abs_tol":1e-4,"usd_rel_tol":1e-12}}"#,
            r#"{"$schema":"cli-runtime-policy.schema.json","schema_version":"0.1.0","policy_id":"abc","scenario_schema_rel_path":"configuration/scenario.schema.json","max_json_depth":2,"signaling_share_abs_tol":1e-6,"rayon_threads":0,"sobol_confidence_level":0.95,"conservation_tolerances":{"btc_abs_tol":1e-9,"btc_rel_tol":1e-12,"usd_abs_tol":1e-4,"usd_rel_tol":1e-12}}"#,
            r#"{"$schema":"cli-runtime-policy.schema.json","schema_version":"0.1.0","policy_id":"abc","scenario_schema_rel_path":"configuration/scenario.schema.json","max_json_depth":32,"signaling_share_abs_tol":0.0,"rayon_threads":0,"sobol_confidence_level":0.95,"conservation_tolerances":{"btc_abs_tol":1e-9,"btc_rel_tol":1e-12,"usd_abs_tol":1e-4,"usd_rel_tol":1e-12}}"#,
            r#"{"$schema":"cli-runtime-policy.schema.json","schema_version":"0.1.0","policy_id":"abc","scenario_schema_rel_path":"configuration/scenario.schema.json","max_json_depth":32,"signaling_share_abs_tol":1e-6,"rayon_threads":9999,"sobol_confidence_level":0.95,"conservation_tolerances":{"btc_abs_tol":1e-9,"btc_rel_tol":1e-12,"usd_abs_tol":1e-4,"usd_rel_tol":1e-12}}"#,
        ];
        for payload in invalid_payloads {
            let wire = parse_wire_json_bytes(payload.as_bytes(), 16).expect("wire");
            assert!(
                validate_and_decode_policy(&schema_wire, &wire, "test.json", String::from("00"))
                    .is_err()
            );
        }

        let max_bound_payload = r#"{"$schema":"cli-runtime-policy.schema.json","schema_version":"0.1.0","policy_id":"abc-123","scenario_schema_rel_path":"configuration/scenario.schema.json","max_json_depth":256,"signaling_share_abs_tol":1e-3,"rayon_threads":1024,"sobol_confidence_level":0.95,"conservation_tolerances":{"btc_abs_tol":1e-3,"btc_rel_tol":1e-6,"usd_abs_tol":1.0,"usd_rel_tol":1e-6}}"#;
        let max_wire = parse_wire_json_bytes(max_bound_payload.as_bytes(), 16).expect("max wire");
        let max_pol =
            validate_and_decode_policy(&schema_wire, &max_wire, "test.json", String::from("00"))
                .expect("exact inclusive upper bounds are valid");
        assert_eq!(max_pol.max_json_depth, 256);
        assert_eq!(max_pol.rayon_threads, 1024);

        for bad_slug in ["ab", "-abc", "ab_c"] {
            let val = WireJsonValue::String(String::from(bad_slug));
            assert!(
                validate_slug_id(Some(&val), "policy_id", "test.json").is_err(),
                "expected slug `{bad_slug}` to be rejected"
            );
        }
        let long_slug = WireJsonValue::String("a".repeat(65));
        assert!(validate_slug_id(Some(&long_slug), "policy_id", "test.json").is_err());

        let unique_dir = std::env::temp_dir().join(format!(
            "powsec-cli-deliver-{}-{}",
            std::process::id(),
            "nested"
        ));
        let _ = fs::remove_dir_all(&unique_dir);
        let nested_file = unique_dir.join("sub_a").join("sub_b").join("receipt.json");
        let delivered =
            deliver_payload(String::from("{\"ok\":true}\n"), Some(&nested_file)).expect("deliver");
        assert_eq!(delivered, None);
        assert_eq!(
            fs::read_to_string(&nested_file).expect("read nested receipt"),
            "{\"ok\":true}\n"
        );
        let _ = fs::remove_dir_all(&unique_dir);
    }

    #[test]
    fn deliver_payload_preserves_preexisting_temp_file() {
        let unique_dir =
            std::env::temp_dir().join(format!("powsec-cli-tmp-sentinel-{}", std::process::id()));
        let _ = fs::remove_dir_all(&unique_dir);
        fs::create_dir_all(&unique_dir).expect("mkdir");
        let dest = unique_dir.join("target.json");
        let next_seq = TEMP_FILE_SEQ.load(Ordering::Relaxed);
        let sentinel_path = unique_dir.join(format!(
            ".target.json.tmp.{}.{next_seq}",
            std::process::id()
        ));
        let sentinel_bytes = b"do-not-truncate-or-delete";
        fs::write(&sentinel_path, sentinel_bytes).expect("write sentinel");

        deliver_payload(String::from("{\"fresh\":true}\n"), Some(&dest)).expect("deliver");

        assert_eq!(
            fs::read_to_string(&dest).expect("read dest"),
            "{\"fresh\":true}\n"
        );
        assert_eq!(
            fs::read(&sentinel_path).expect("sentinel survived"),
            sentinel_bytes
        );
        let _ = fs::remove_dir_all(&unique_dir);
    }
}
