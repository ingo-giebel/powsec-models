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
use std::path::{Path, PathBuf};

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
            // Resolve and validate destination once in filesystem component order so preflight,
            // collision checking, atomic publication, standalone `--output` copy, and post-write
            // verification all operate on the exact same canonical paths.
            let resolved_output_dir = backtest::validate_and_resolve_output_dir(output_dir)?;
            let resolved_output_path = match output_path.as_deref() {
                Some(out) => {
                    let resolved_out = backtest::resolve_output_file_path(out)?;
                    reject_backtest_output_collision(&resolved_output_dir.target, &resolved_out)?;
                    Some(resolved_out)
                }
                None => None,
            };
            let payload = backtest::execute_backtest_pipeline(&backtest::BacktestRequest {
                repo_root,
                policy_rel_path,
                backtest_policy_rel_path,
                scenario_override_rel_path: scenario_rel_path.as_deref(),
                threads_override: *threads,
                paths_override: *paths,
                ablation_paths_override: *ablation_paths,
                output_dir: &resolved_output_dir.target,
            })?;
            // Live post-install, pre-copy inode guard: refuse to write `--output` if it aliases
            // the installed bundle directory or any of the 12 reserved artifact files.
            if let Some(out_dest) = resolved_output_path.as_deref() {
                verify_output_file_disjoint_from_installed_bundle(
                    &resolved_output_dir.target,
                    out_dest,
                )?;
            }
            let result = deliver_payload(payload, resolved_output_path.as_deref())?;
            if resolved_output_path.is_some() {
                backtest::verify_published_bundle(&resolved_output_dir.target)?;
            }
            Ok(result)
        }
    }
}

/// Canonical binary decompositions `(codepoint, first, second)` for precomposed characters in
/// Latin-1 Supplement (`U+00C0..=U+00FF`), Latin Extended-A (`U+0100..=U+017F`), and Latin
/// Extended-B (`U+0180..=U+024F`). Sorted by `codepoint`.
const LATIN_CANON_DECOMPS: &[(u32, u32, u32)] = &[
    (0x00C0, 0x0041, 0x0300),
    (0x00C1, 0x0041, 0x0301),
    (0x00C2, 0x0041, 0x0302),
    (0x00C3, 0x0041, 0x0303),
    (0x00C4, 0x0041, 0x0308),
    (0x00C5, 0x0041, 0x030A),
    (0x00C7, 0x0043, 0x0327),
    (0x00C8, 0x0045, 0x0300),
    (0x00C9, 0x0045, 0x0301),
    (0x00CA, 0x0045, 0x0302),
    (0x00CB, 0x0045, 0x0308),
    (0x00CC, 0x0049, 0x0300),
    (0x00CD, 0x0049, 0x0301),
    (0x00CE, 0x0049, 0x0302),
    (0x00CF, 0x0049, 0x0308),
    (0x00D1, 0x004E, 0x0303),
    (0x00D2, 0x004F, 0x0300),
    (0x00D3, 0x004F, 0x0301),
    (0x00D4, 0x004F, 0x0302),
    (0x00D5, 0x004F, 0x0303),
    (0x00D6, 0x004F, 0x0308),
    (0x00D9, 0x0055, 0x0300),
    (0x00DA, 0x0055, 0x0301),
    (0x00DB, 0x0055, 0x0302),
    (0x00DC, 0x0055, 0x0308),
    (0x00DD, 0x0059, 0x0301),
    (0x00E0, 0x0061, 0x0300),
    (0x00E1, 0x0061, 0x0301),
    (0x00E2, 0x0061, 0x0302),
    (0x00E3, 0x0061, 0x0303),
    (0x00E4, 0x0061, 0x0308),
    (0x00E5, 0x0061, 0x030A),
    (0x00E7, 0x0063, 0x0327),
    (0x00E8, 0x0065, 0x0300),
    (0x00E9, 0x0065, 0x0301),
    (0x00EA, 0x0065, 0x0302),
    (0x00EB, 0x0065, 0x0308),
    (0x00EC, 0x0069, 0x0300),
    (0x00ED, 0x0069, 0x0301),
    (0x00EE, 0x0069, 0x0302),
    (0x00EF, 0x0069, 0x0308),
    (0x00F1, 0x006E, 0x0303),
    (0x00F2, 0x006F, 0x0300),
    (0x00F3, 0x006F, 0x0301),
    (0x00F4, 0x006F, 0x0302),
    (0x00F5, 0x006F, 0x0303),
    (0x00F6, 0x006F, 0x0308),
    (0x00F9, 0x0075, 0x0300),
    (0x00FA, 0x0075, 0x0301),
    (0x00FB, 0x0075, 0x0302),
    (0x00FC, 0x0075, 0x0308),
    (0x00FD, 0x0079, 0x0301),
    (0x00FF, 0x0079, 0x0308),
    (0x0100, 0x0041, 0x0304),
    (0x0101, 0x0061, 0x0304),
    (0x0102, 0x0041, 0x0306),
    (0x0103, 0x0061, 0x0306),
    (0x0104, 0x0041, 0x0328),
    (0x0105, 0x0061, 0x0328),
    (0x0106, 0x0043, 0x0301),
    (0x0107, 0x0063, 0x0301),
    (0x0108, 0x0043, 0x0302),
    (0x0109, 0x0063, 0x0302),
    (0x010A, 0x0043, 0x0307),
    (0x010B, 0x0063, 0x0307),
    (0x010C, 0x0043, 0x030C),
    (0x010D, 0x0063, 0x030C),
    (0x010E, 0x0044, 0x030C),
    (0x010F, 0x0064, 0x030C),
    (0x0112, 0x0045, 0x0304),
    (0x0113, 0x0065, 0x0304),
    (0x0114, 0x0045, 0x0306),
    (0x0115, 0x0065, 0x0306),
    (0x0116, 0x0045, 0x0307),
    (0x0117, 0x0065, 0x0307),
    (0x0118, 0x0045, 0x0328),
    (0x0119, 0x0065, 0x0328),
    (0x011A, 0x0045, 0x030C),
    (0x011B, 0x0065, 0x030C),
    (0x011C, 0x0047, 0x0302),
    (0x011D, 0x0067, 0x0302),
    (0x011E, 0x0047, 0x0306),
    (0x011F, 0x0067, 0x0306),
    (0x0120, 0x0047, 0x0307),
    (0x0121, 0x0067, 0x0307),
    (0x0122, 0x0047, 0x0327),
    (0x0123, 0x0067, 0x0327),
    (0x0124, 0x0048, 0x0302),
    (0x0125, 0x0068, 0x0302),
    (0x0128, 0x0049, 0x0303),
    (0x0129, 0x0069, 0x0303),
    (0x012A, 0x0049, 0x0304),
    (0x012B, 0x0069, 0x0304),
    (0x012C, 0x0049, 0x0306),
    (0x012D, 0x0069, 0x0306),
    (0x012E, 0x0049, 0x0328),
    (0x012F, 0x0069, 0x0328),
    (0x0130, 0x0049, 0x0307),
    (0x0134, 0x004A, 0x0302),
    (0x0135, 0x006A, 0x0302),
    (0x0136, 0x004B, 0x0327),
    (0x0137, 0x006B, 0x0327),
    (0x0139, 0x004C, 0x0301),
    (0x013A, 0x006C, 0x0301),
    (0x013B, 0x004C, 0x0327),
    (0x013C, 0x006C, 0x0327),
    (0x013D, 0x004C, 0x030C),
    (0x013E, 0x006C, 0x030C),
    (0x0143, 0x004E, 0x0301),
    (0x0144, 0x006E, 0x0301),
    (0x0145, 0x004E, 0x0327),
    (0x0146, 0x006E, 0x0327),
    (0x0147, 0x004E, 0x030C),
    (0x0148, 0x006E, 0x030C),
    (0x014C, 0x004F, 0x0304),
    (0x014D, 0x006F, 0x0304),
    (0x014E, 0x004F, 0x0306),
    (0x014F, 0x006F, 0x0306),
    (0x0150, 0x004F, 0x030B),
    (0x0151, 0x006F, 0x030B),
    (0x0154, 0x0052, 0x0301),
    (0x0155, 0x0072, 0x0301),
    (0x0156, 0x0052, 0x0327),
    (0x0157, 0x0072, 0x0327),
    (0x0158, 0x0052, 0x030C),
    (0x0159, 0x0072, 0x030C),
    (0x015A, 0x0053, 0x0301),
    (0x015B, 0x0073, 0x0301),
    (0x015C, 0x0053, 0x0302),
    (0x015D, 0x0073, 0x0302),
    (0x015E, 0x0053, 0x0327),
    (0x015F, 0x0073, 0x0327),
    (0x0160, 0x0053, 0x030C),
    (0x0161, 0x0073, 0x030C),
    (0x0162, 0x0054, 0x0327),
    (0x0163, 0x0074, 0x0327),
    (0x0164, 0x0054, 0x030C),
    (0x0165, 0x0074, 0x030C),
    (0x0168, 0x0055, 0x0303),
    (0x0169, 0x0075, 0x0303),
    (0x016A, 0x0055, 0x0304),
    (0x016B, 0x0075, 0x0304),
    (0x016C, 0x0055, 0x0306),
    (0x016D, 0x0075, 0x0306),
    (0x016E, 0x0055, 0x030A),
    (0x016F, 0x0075, 0x030A),
    (0x0170, 0x0055, 0x030B),
    (0x0171, 0x0075, 0x030B),
    (0x0172, 0x0055, 0x0328),
    (0x0173, 0x0075, 0x0328),
    (0x0174, 0x0057, 0x0302),
    (0x0175, 0x0077, 0x0302),
    (0x0176, 0x0059, 0x0302),
    (0x0177, 0x0079, 0x0302),
    (0x0178, 0x0059, 0x0308),
    (0x0179, 0x005A, 0x0301),
    (0x017A, 0x007A, 0x0301),
    (0x017B, 0x005A, 0x0307),
    (0x017C, 0x007A, 0x0307),
    (0x017D, 0x005A, 0x030C),
    (0x017E, 0x007A, 0x030C),
    (0x01A0, 0x004F, 0x031B),
    (0x01A1, 0x006F, 0x031B),
    (0x01AF, 0x0055, 0x031B),
    (0x01B0, 0x0075, 0x031B),
    (0x01CD, 0x0041, 0x030C),
    (0x01CE, 0x0061, 0x030C),
    (0x01CF, 0x0049, 0x030C),
    (0x01D0, 0x0069, 0x030C),
    (0x01D1, 0x004F, 0x030C),
    (0x01D2, 0x006F, 0x030C),
    (0x01D3, 0x0055, 0x030C),
    (0x01D4, 0x0075, 0x030C),
    (0x01D5, 0x00DC, 0x0304),
    (0x01D6, 0x00FC, 0x0304),
    (0x01D7, 0x00DC, 0x0301),
    (0x01D8, 0x00FC, 0x0301),
    (0x01D9, 0x00DC, 0x030C),
    (0x01DA, 0x00FC, 0x030C),
    (0x01DB, 0x00DC, 0x0300),
    (0x01DC, 0x00FC, 0x0300),
    (0x01DE, 0x00C4, 0x0304),
    (0x01DF, 0x00E4, 0x0304),
    (0x01E0, 0x0226, 0x0304),
    (0x01E1, 0x0227, 0x0304),
    (0x01E2, 0x00C6, 0x0304),
    (0x01E3, 0x00E6, 0x0304),
    (0x01E6, 0x0047, 0x030C),
    (0x01E7, 0x0067, 0x030C),
    (0x01E8, 0x004B, 0x030C),
    (0x01E9, 0x006B, 0x030C),
    (0x01EA, 0x004F, 0x0328),
    (0x01EB, 0x006F, 0x0328),
    (0x01EC, 0x01EA, 0x0304),
    (0x01ED, 0x01EB, 0x0304),
    (0x01EE, 0x01B7, 0x030C),
    (0x01EF, 0x0292, 0x030C),
    (0x01F0, 0x006A, 0x030C),
    (0x01F4, 0x0047, 0x0301),
    (0x01F5, 0x0067, 0x0301),
    (0x01F8, 0x004E, 0x0300),
    (0x01F9, 0x006E, 0x0300),
    (0x01FA, 0x00C5, 0x0301),
    (0x01FB, 0x00E5, 0x0301),
    (0x01FC, 0x00C6, 0x0301),
    (0x01FD, 0x00E6, 0x0301),
    (0x01FE, 0x00D8, 0x0301),
    (0x01FF, 0x00F8, 0x0301),
    (0x0200, 0x0041, 0x030F),
    (0x0201, 0x0061, 0x030F),
    (0x0202, 0x0041, 0x0311),
    (0x0203, 0x0061, 0x0311),
    (0x0204, 0x0045, 0x030F),
    (0x0205, 0x0065, 0x030F),
    (0x0206, 0x0045, 0x0311),
    (0x0207, 0x0065, 0x0311),
    (0x0208, 0x0049, 0x030F),
    (0x0209, 0x0069, 0x030F),
    (0x020A, 0x0049, 0x0311),
    (0x020B, 0x0069, 0x0311),
    (0x020C, 0x004F, 0x030F),
    (0x020D, 0x006F, 0x030F),
    (0x020E, 0x004F, 0x0311),
    (0x020F, 0x006F, 0x0311),
    (0x0210, 0x0052, 0x030F),
    (0x0211, 0x0072, 0x030F),
    (0x0212, 0x0052, 0x0311),
    (0x0213, 0x0072, 0x0311),
    (0x0214, 0x0055, 0x030F),
    (0x0215, 0x0075, 0x030F),
    (0x0216, 0x0055, 0x0311),
    (0x0217, 0x0075, 0x0311),
    (0x0218, 0x0053, 0x0326),
    (0x0219, 0x0073, 0x0326),
    (0x021A, 0x0054, 0x0326),
    (0x021B, 0x0074, 0x0326),
    (0x021E, 0x0048, 0x030C),
    (0x021F, 0x0068, 0x030C),
    (0x0226, 0x0041, 0x0307),
    (0x0227, 0x0061, 0x0307),
    (0x0228, 0x0045, 0x0327),
    (0x0229, 0x0065, 0x0327),
    (0x022A, 0x00D6, 0x0304),
    (0x022B, 0x00F6, 0x0304),
    (0x022C, 0x00D5, 0x0304),
    (0x022D, 0x00F5, 0x0304),
    (0x022E, 0x004F, 0x0307),
    (0x022F, 0x006F, 0x0307),
    (0x0230, 0x022E, 0x0304),
    (0x0231, 0x022F, 0x0304),
    (0x0232, 0x0059, 0x0304),
    (0x0233, 0x0079, 0x0304),
];

/// Canonical Combining Classes for Combining Diacritical Marks (`U+0300..=U+036F`).
/// Sorted by `codepoint`.
const CCC_0300_036F: &[(u32, u8)] = &[
    (0x0300, 230),
    (0x0301, 230),
    (0x0302, 230),
    (0x0303, 230),
    (0x0304, 230),
    (0x0305, 230),
    (0x0306, 230),
    (0x0307, 230),
    (0x0308, 230),
    (0x0309, 230),
    (0x030A, 230),
    (0x030B, 230),
    (0x030C, 230),
    (0x030D, 230),
    (0x030E, 230),
    (0x030F, 230),
    (0x0310, 230),
    (0x0311, 230),
    (0x0312, 230),
    (0x0313, 230),
    (0x0314, 230),
    (0x0315, 232),
    (0x0316, 220),
    (0x0317, 220),
    (0x0318, 220),
    (0x0319, 220),
    (0x031A, 232),
    (0x031B, 216),
    (0x031C, 220),
    (0x031D, 220),
    (0x031E, 220),
    (0x031F, 220),
    (0x0320, 220),
    (0x0321, 202),
    (0x0322, 202),
    (0x0323, 220),
    (0x0324, 220),
    (0x0325, 220),
    (0x0326, 220),
    (0x0327, 202),
    (0x0328, 202),
    (0x0329, 220),
    (0x032A, 220),
    (0x032B, 220),
    (0x032C, 220),
    (0x032D, 220),
    (0x032E, 220),
    (0x032F, 220),
    (0x0330, 220),
    (0x0331, 220),
    (0x0332, 220),
    (0x0333, 220),
    (0x0334, 1),
    (0x0335, 1),
    (0x0336, 1),
    (0x0337, 1),
    (0x0338, 1),
    (0x0339, 220),
    (0x033A, 220),
    (0x033B, 220),
    (0x033C, 220),
    (0x033D, 230),
    (0x033E, 230),
    (0x033F, 230),
    (0x0340, 230),
    (0x0341, 230),
    (0x0342, 230),
    (0x0343, 230),
    (0x0344, 230),
    (0x0345, 240),
    (0x0346, 230),
    (0x0347, 220),
    (0x0348, 220),
    (0x0349, 220),
    (0x034A, 230),
    (0x034B, 230),
    (0x034C, 230),
    (0x034D, 220),
    (0x034E, 220),
    (0x0350, 230),
    (0x0351, 230),
    (0x0352, 230),
    (0x0353, 220),
    (0x0354, 220),
    (0x0355, 220),
    (0x0356, 220),
    (0x0357, 230),
    (0x0358, 232),
    (0x0359, 220),
    (0x035A, 220),
    (0x035B, 230),
    (0x035C, 233),
    (0x035D, 234),
    (0x035E, 234),
    (0x035F, 233),
    (0x0360, 234),
    (0x0361, 234),
    (0x0362, 233),
    (0x0363, 230),
    (0x0364, 230),
    (0x0365, 230),
    (0x0366, 230),
    (0x0367, 230),
    (0x0368, 230),
    (0x0369, 230),
    (0x036A, 230),
    (0x036B, 230),
    (0x036C, 230),
    (0x036D, 230),
    (0x036E, 230),
    (0x036F, 230),
];

fn unicode_ccc(ch: char) -> u8 {
    let cp = ch as u32;
    if !(0x0300..=0x036F).contains(&cp) {
        return 0;
    }
    CCC_0300_036F
        .binary_search_by_key(&cp, |&(k, _)| k)
        .map_or(0, |idx| CCC_0300_036F[idx].1)
}

fn decompose_char_nfd(ch: char, out: &mut Vec<char>) {
    let cp = ch as u32;
    // Hangul syllable canonical decomposition (Unicode Standard §3.12).
    if (0xAC00..=0xD7A3).contains(&cp) {
        let s_idx = cp - 0xAC00;
        let l_idx = s_idx / 588;
        let v_idx = (s_idx % 588) / 28;
        let t_idx = s_idx % 28;
        if let Some(l) = char::from_u32(0x1100 + l_idx) {
            out.push(l);
        }
        if let Some(v) = char::from_u32(0x1161 + v_idx) {
            out.push(v);
        }
        if t_idx > 0
            && let Some(t) = char::from_u32(0x11A7 + t_idx)
        {
            out.push(t);
        }
        return;
    }
    if let Ok(idx) = LATIN_CANON_DECOMPS.binary_search_by_key(&cp, |&(k, _, _)| k) {
        let (_, a, b) = LATIN_CANON_DECOMPS[idx];
        if let Some(ca) = char::from_u32(a) {
            decompose_char_nfd(ca, out);
        }
        if let Some(cb) = char::from_u32(b) {
            decompose_char_nfd(cb, out);
        }
        return;
    }
    out.push(ch);
}

/// Pure-Rust Unicode canonical decomposition (NFD) covering Latin-1, Latin Extended-A/B, and
/// Hangul syllables, canonical combining class ordering (`U+0300..=U+036F`), and full Unicode
/// lowercase folding. Zero external dependencies.
fn fold_unicode_nfd_lower(s: &str) -> String {
    if s.is_ascii() {
        return s.to_ascii_lowercase();
    }
    let mut decomposed = Vec::with_capacity(s.len());
    for ch in s.chars() {
        decompose_char_nfd(ch, &mut decomposed);
    }
    let mut folded = Vec::with_capacity(decomposed.len());
    for ch in decomposed {
        for lc in ch.to_lowercase() {
            decompose_char_nfd(lc, &mut folded);
        }
    }
    for marks in folded.split_mut(|&c| unicode_ccc(c) == 0) {
        marks.sort_by_key(|&c| unicode_ccc(c));
    }
    folded.into_iter().collect()
}

fn path_components_vec(path: &Path) -> Vec<String> {
    path.components()
        .map(|c| c.as_os_str().to_string_lossy().into_owned())
        .collect()
}

fn segment_names_alias(a: &str, b: &str) -> bool {
    a == b || a.eq_ignore_ascii_case(b) || fold_unicode_nfd_lower(a) == fold_unicode_nfd_lower(b)
}

fn paths_alias_case_insensitive(a: &[String], b: &[String]) -> bool {
    a.len() == b.len()
        && a.iter()
            .zip(b.iter())
            .all(|(x, y)| segment_names_alias(x, y))
}

#[cfg(unix)]
fn same_existing_inode(a: &Path, b: &Path) -> bool {
    use std::os::unix::fs::MetadataExt;
    match (fs::metadata(a), fs::metadata(b)) {
        (Ok(ma), Ok(mb)) => ma.dev() == mb.dev() && ma.ino() == mb.ino(),
        _ => false,
    }
}

#[cfg(not(unix))]
fn same_existing_inode(a: &Path, b: &Path) -> bool {
    a == b
}

#[cfg(unix)]
fn same_existing_symlink_or_target(a: &Path, b: &Path) -> bool {
    use std::os::unix::fs::MetadataExt;
    let sym_match = match (fs::symlink_metadata(a), fs::symlink_metadata(b)) {
        (Ok(ma), Ok(mb)) => ma.dev() == mb.dev() && ma.ino() == mb.ino(),
        _ => false,
    };
    sym_match || same_existing_inode(a, b)
}

#[cfg(not(unix))]
fn same_existing_symlink_or_target(a: &Path, b: &Path) -> bool {
    a == b
}

/// Ephemeral exclusive probe directory removed unconditionally on drop.
struct AliasProbeGuard {
    dir: PathBuf,
}

impl AliasProbeGuard {
    fn create_exclusive(parent: &Path) -> Option<Self> {
        let pid = std::process::id();
        for _ in 0..1024 {
            let seq = TEMP_FILE_SEQ.fetch_add(1, Ordering::Relaxed);
            let candidate = parent.join(format!(".powsec-alias-probe-{pid}-{seq}"));
            match fs::create_dir(&candidate) {
                Ok(()) => return Some(Self { dir: candidate }),
                Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => continue,
                // Gracefully skip FS probe on read-only / non-writable parents; Layers (a) and (c)
                // still guard against aliasing.
                Err(_) => return None,
            }
        }
        None
    }

    fn path(&self) -> &Path {
        &self.dir
    }
}

impl Drop for AliasProbeGuard {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.dir);
    }
}

/// Checks via the OS kernel whether two absent child names `seg_dir` and `seg_out` alias inside
/// `parent_dir`, and if `out_leaf` is supplied, whether it aliases any reserved artifact filename
/// inside that same probed directory. Unconditionally removes the ephemeral probe directory.
fn probe_absent_segments_alias_on_fs(
    parent_dir: &Path,
    seg_dir: &str,
    seg_out: &str,
    out_leaf: Option<&str>,
) -> Option<&'static str> {
    let probe = AliasProbeGuard::create_exclusive(parent_dir)?;
    let dir_entry = probe.path().join(seg_dir);
    fs::create_dir(&dir_entry).ok()?;
    let out_entry = probe.path().join(seg_out);
    let dir_aliases =
        fs::symlink_metadata(&out_entry).is_ok() && same_existing_inode(&dir_entry, &out_entry);
    if !dir_aliases {
        return None;
    }
    let Some(leaf) = out_leaf else {
        return Some("<output-dir>");
    };
    for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
        if segment_names_alias(leaf, reserved) {
            return Some(*reserved);
        }
    }
    let leaf_path = dir_entry.join(leaf);
    if fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(&leaf_path)
        .is_ok()
    {
        for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
            let cand = dir_entry.join(reserved);
            if fs::symlink_metadata(&cand).is_ok() && same_existing_inode(&leaf_path, &cand) {
                return Some(*reserved);
            }
        }
    }
    None
}

/// Layer (c): Post-install, pre-`deliver_payload` live inode guard.
/// Refuses to write `--output` if its path or parent directory resolves to the installed bundle
/// directory or any of the 12 reserved artifact files.
fn verify_output_file_disjoint_from_installed_bundle(
    bundle_dir: &Path,
    output_dest: &Path,
) -> Result<(), CliError> {
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        let bundle_meta = fs::metadata(bundle_dir).map_err(|err| CliError::OutputIo {
            destination: bundle_dir.display().to_string(),
            detail: format!("failed inspecting installed bundle directory: {err}"),
        })?;
        let bundle_id = (bundle_meta.dev(), bundle_meta.ino());
        let mut reserved_ids: Vec<(&'static str, (u64, u64))> =
            Vec::with_capacity(backtest::BACKTEST_ALL_ARTIFACT_FILES.len());
        for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
            let p = bundle_dir.join(reserved);
            if let Ok(m) = fs::symlink_metadata(&p) {
                reserved_ids.push((*reserved, (m.dev(), m.ino())));
            }
        }
        // Check existing destination inode (both symlink itself and resolved target).
        for m in [fs::symlink_metadata(output_dest), fs::metadata(output_dest)]
            .into_iter()
            .flatten()
        {
            let id = (m.dev(), m.ino());
            if id == bundle_id {
                return Err(CliError::Usage {
                    detail: format!(
                        "`--output` (`{}`) aliases installed `--output-dir` (`{}`)",
                        output_dest.display(),
                        bundle_dir.display(),
                    ),
                });
            }
            if let Some((reserved, _)) = reserved_ids.iter().find(|&&(_, rid)| rid == id) {
                return Err(CliError::Usage {
                    detail: format!(
                        "`--output` (`{}`) aliases installed reserved artifact `{reserved}` inside `{}`",
                        output_dest.display(),
                        bundle_dir.display(),
                    ),
                });
            }
        }
        // Check whether `--output`'s parent directory is the installed bundle directory (same
        // `(dev, ino)`), catching NFC/NFD/case/volume-equivalent leaf aliases before write.
        if let Some(parent) = output_dest.parent().filter(|p| !p.as_os_str().is_empty())
            && let Ok(pm) = fs::metadata(parent)
            && (pm.dev(), pm.ino()) == bundle_id
            && let Some(leaf) = output_dest.file_name()
        {
            let leaf_str = leaf.to_string_lossy();
            for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
                if segment_names_alias(&leaf_str, reserved) {
                    return Err(CliError::Usage {
                        detail: format!(
                            "`--output` (`{}`) aliases reserved artifact `{reserved}` inside installed bundle `{}`",
                            output_dest.display(),
                            bundle_dir.display(),
                        ),
                    });
                }
            }
            let via_bundle = bundle_dir.join(leaf);
            if let Ok(lm) = fs::symlink_metadata(&via_bundle) {
                let lid = (lm.dev(), lm.ino());
                if let Some((reserved, _)) = reserved_ids.iter().find(|&&(_, rid)| rid == lid) {
                    return Err(CliError::Usage {
                        detail: format!(
                            "`--output` (`{}`) aliases installed reserved artifact `{reserved}` inside `{}`",
                            output_dest.display(),
                            bundle_dir.display(),
                        ),
                    });
                }
            }
        }
    }
    #[cfg(not(unix))]
    {
        if let Some(parent) = output_dest.parent().filter(|p| !p.as_os_str().is_empty())
            && parent == bundle_dir
            && let Some(leaf) = output_dest.file_name()
        {
            let leaf_str = leaf.to_string_lossy();
            for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
                if segment_names_alias(&leaf_str, reserved) {
                    return Err(CliError::Usage {
                        detail: format!(
                            "`--output` (`{}`) aliases reserved artifact `{reserved}` inside installed bundle `{}`",
                            output_dest.display(),
                            bundle_dir.display(),
                        ),
                    });
                }
            }
        }
    }
    Ok(())
}

/// Rejects any `--output` destination that aliases `--output-dir` or a reserved artifact filename
/// inside `output_dir` (including `backtest-manifest.json`, symlinks, `..` traversal across
/// symlinks, invalid terminal syntax, ENOTDIR traversal, Unicode NFC/NFD and case variants of
/// absent components, and host-volume aliases verified via an ephemeral OS probe) before running
/// the backtest pipeline.
pub fn reject_backtest_output_collision(
    output_dir: &Path,
    output_path: &Path,
) -> Result<(), CliError> {
    let (dir_base, dir_tail, dir_sym) =
        backtest::resolve_path_fs_order_split(output_dir, false, false)?;
    if dir_sym {
        return Err(CliError::Usage {
            detail: String::from("output directory path must not be a symlink"),
        });
    }
    let (out_base, out_tail, out_sym) =
        backtest::resolve_path_fs_order_split(output_path, false, true)?;
    if out_sym {
        return Err(CliError::Usage {
            detail: format!(
                "file output path `{}` must not be a symlink",
                output_path.display()
            ),
        });
    }
    if out_tail.is_empty() && fs::metadata(&out_base).is_ok_and(|m| m.is_dir()) {
        return Err(CliError::Usage {
            detail: format!(
                "file output path `{}` resolves to an existing directory",
                output_path.display()
            ),
        });
    }
    let mut resolved_dir = dir_base.clone();
    for seg in &dir_tail {
        resolved_dir.push(seg);
    }
    let mut resolved_out = out_base.clone();
    for seg in &out_tail {
        resolved_out.push(seg);
    }
    let out_parts = path_components_vec(&resolved_out);
    let dir_parts = path_components_vec(&resolved_dir);

    // Direct directory collision (`--output` aliases `--output-dir` itself).
    if paths_alias_case_insensitive(&out_parts, &dir_parts)
        || same_existing_symlink_or_target(&resolved_out, &resolved_dir)
    {
        return Err(CliError::Usage {
            detail: format!(
                "`--output` (`{}`) collides with `--output-dir` (`{}`)",
                output_path.display(),
                output_dir.display(),
            ),
        });
    }

    // Layer (a): Pure-memory Unicode NFD + case-folded segment comparison + live inode check.
    for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
        let mut reserved_parts = dir_parts.clone();
        reserved_parts.push(String::from(*reserved));
        let reserved_path = resolved_dir.join(reserved);
        if paths_alias_case_insensitive(&out_parts, &reserved_parts)
            || same_existing_symlink_or_target(&resolved_out, &reserved_path)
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

    // Layer (b): OS-kernel equivalence probe on shared existing ancestor directory when both paths
    // have absent child segments (catches volume normalization rules outside our static tables).
    if same_existing_inode(&dir_base, &out_base)
        && !dir_tail.is_empty()
        && !out_tail.is_empty()
        && dir_tail.len() <= out_tail.len()
        && out_tail.len() <= dir_tail.len() + 1
    {
        let out_leaf = if out_tail.len() == dir_tail.len() + 1 {
            out_tail.last().map(String::as_str)
        } else {
            None
        };
        if dir_tail.len() == 1
            && let Some(hit) =
                probe_absent_segments_alias_on_fs(&dir_base, &dir_tail[0], &out_tail[0], out_leaf)
        {
            return Err(CliError::Usage {
                detail: format!(
                    "`--output` (`{}`) aliases `{hit}` inside `--output-dir` (`{}`) on the target filesystem",
                    output_path.display(),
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

    // Keep TEMP_FILE_SEQ stable between seeding a collision and checking the retry.
    fn lock_temp_names() -> std::sync::MutexGuard<'static, ()> {
        static LOCK: std::sync::Mutex<()> = std::sync::Mutex::new(());
        LOCK.lock().unwrap_or_else(|e| e.into_inner())
    }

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
            CliError::InvalidBacktestPolicy {
                path: "p.json".into(),
                detail: "bad policy".into(),
            },
            CliError::Backtest {
                detail: "bad policy".into(),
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
        let mut messages = std::collections::BTreeSet::new();
        for e in errs {
            let message = e.to_string();
            assert!(!message.trim().is_empty());
            assert!(messages.insert(message), "duplicate diagnostic for {e:?}");
        }
    }

    #[test]
    fn runtime_policy_loader_rejects_malformed_and_out_of_range_policies() {
        let _names = lock_temp_names();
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
        let _names = lock_temp_names();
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
        assert_eq!(TEMP_FILE_SEQ.load(Ordering::Relaxed), next_seq + 2);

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

    #[test]
    fn bare_output_name_reports_the_first_invalid_temporary_path() {
        let _names = lock_temp_names();
        // A NUL fails before any file can be created, even in a writable working directory.
        let name = "bad\0name";
        let seq = TEMP_FILE_SEQ.load(Ordering::Relaxed);
        let candidate = Path::new(".").join(format!(".{name}.tmp.{}.{seq}", std::process::id()));
        let error = deliver_payload("payload".into(), Some(Path::new(name))).unwrap_err();
        assert!(matches!(error, CliError::OutputIo { destination, .. }
            if destination == candidate.display().to_string()));
        assert_eq!(TEMP_FILE_SEQ.load(Ordering::Relaxed), seq + 1);
    }

    #[cfg(unix)]
    #[test]
    fn failed_payload_rename_preserves_the_original_and_removes_the_temporary_file()
    -> std::io::Result<()> {
        let _names = lock_temp_names();
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let original = temp.path().join("report");
        fs::write(&original, b"keep")?;
        // A trailing slash requires a directory at rename time, not a regular file.
        let dest = temp.path().join("report/");
        let seq = TEMP_FILE_SEQ.load(Ordering::Relaxed);
        let error = deliver_payload("new".into(), Some(&dest)).unwrap_err();
        assert!(matches!(error, CliError::OutputIo { destination, .. }
            if destination == dest.display().to_string()));
        assert_eq!(TEMP_FILE_SEQ.load(Ordering::Relaxed), seq + 1);
        assert_eq!(fs::read(original)?, b"keep");
        assert_eq!(fs::read_dir(temp.path())?.count(), 1);
        Ok(())
    }

    #[test]
    fn unicode_nfd_folder_and_alias_guards_catch_nfc_nfd_and_case_variants() {
        let _names = lock_temp_names();
        let nfc_cafe = String::from("café");
        let nfc_cafe_upper = String::from("CAFÉ");
        let nfd_cafe = String::from("cafe\u{0301}");
        let nfd_cafe_upper = String::from("CAFE\u{0301}");
        // Pure-memory Layer (a): Latin-1, Latin Ext-A/B, Hangul, CCC ordering, uppercase folding.
        assert_eq!(
            fold_unicode_nfd_lower(&nfc_cafe),
            fold_unicode_nfd_lower(&nfd_cafe)
        );
        assert_eq!(
            fold_unicode_nfd_lower(&nfc_cafe_upper),
            fold_unicode_nfd_lower(&nfd_cafe)
        );
        assert!(segment_names_alias(&nfc_cafe, &nfd_cafe_upper));
        assert!(segment_names_alias("Report.CSV", "report.csv"));
        assert!(segment_names_alias("ÉTÉ.CSV", "ÉtÉ.csv"));
        assert!(!segment_names_alias("Report.CSV", "reports.csv"));
        assert!(segment_names_alias("\u{010c}esky", "c\u{030c}esky"));
        assert!(segment_names_alias("\u{0218}tefan", "s\u{0326}tefan"));
        assert!(segment_names_alias(
            "\u{d55c}글",
            "\u{1112}\u{1161}\u{11ab}글"
        ));
        assert!(segment_names_alias(
            "a\u{0327}\u{0301}",
            "a\u{0301}\u{0327}"
        ));
        assert!(!segment_names_alias(&nfc_cafe, "cafe"));

        // Layer (b) & Layer (c) against a real temp dir on the host filesystem.
        let base =
            std::env::temp_dir().join(format!("powsec-unicode-guard-{}", std::process::id()));
        let _ = fs::remove_dir_all(&base);
        fs::create_dir_all(&base).expect("mkdir");

        // Probe must leave zero .powsec-alias-probe-* residue.
        let probe_res = probe_absent_segments_alias_on_fs(
            &base,
            &nfc_cafe,
            &nfd_cafe,
            Some("TABLE3-SCORECARD.JSON"),
        );
        // Check if host filesystem is normalization-insensitive (e.g. macOS APFS).
        let check_dir = base.join("normcheck");
        fs::create_dir(&check_dir).expect("normcheck");
        fs::create_dir(check_dir.join(&nfc_cafe)).expect("create nfc");
        let fs_normalizes = fs::symlink_metadata(check_dir.join(&nfd_cafe)).is_ok();
        if fs_normalizes {
            assert_eq!(probe_res, Some("table3-scorecard.json"));
        }
        for entry in fs::read_dir(&base).expect("readdir") {
            let name = entry
                .expect("entry")
                .file_name()
                .to_string_lossy()
                .into_owned();
            assert!(
                !name.starts_with(".powsec-alias-probe-"),
                "leftover alias probe directory `{name}`"
            );
        }

        // Layer (c): live inode guard refuses NFC/NFD/case aliases pointing into an installed bundle.
        let bundle = base.join(&nfc_cafe);
        fs::create_dir_all(&bundle).expect("bundle dir");
        for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
            fs::write(bundle.join(reserved), b"bundle-data").expect("write reserved");
        }
        let nfd_alias_leaf = base.join(&nfd_cafe).join("TABLE3-SCORECARD.JSON");
        if fs_normalizes {
            assert!(matches!(
                verify_output_file_disjoint_from_installed_bundle(&bundle, &nfd_alias_leaf),
                Err(CliError::Usage { .. })
            ));
        }
        let direct_alias = bundle.join("TABLE3-SCORECARD.JSON");
        assert!(matches!(
            verify_output_file_disjoint_from_installed_bundle(&bundle, &direct_alias),
            Err(CliError::Usage { .. })
        ));
        let distinct_leaf = bundle.join("copy.json");
        assert!(verify_output_file_disjoint_from_installed_bundle(&bundle, &distinct_leaf).is_ok());
        // Direct directory collision.
        assert!(matches!(
            verify_output_file_disjoint_from_installed_bundle(&bundle, &bundle),
            Err(CliError::Usage { .. })
        ));

        let _ = fs::remove_dir_all(&base);
    }

    #[test]
    fn backtest_parser_retains_all_overrides_and_rejects_repeated_or_empty_options() {
        let flags = [
            "--repo-root",
            "--policy",
            "--backtest-policy",
            "--scenario",
            "--threads",
            "--paths",
            "--ablation-paths",
            "--output-dir",
            "--output",
        ];
        let values = [
            "repo",
            "runtime.json",
            "bt.json",
            "scenario.json",
            "0",
            "4294967295",
            "17",
            "out",
            "copy.json",
        ];
        let mut args = vec_s(&["backtest"]);
        args.extend(flags.iter().zip(values).map(|(k, v)| format!("{k}={v}")));
        let CliCommand::Backtest {
            repo_root,
            policy_rel_path,
            backtest_policy_rel_path,
            scenario_rel_path,
            threads,
            paths,
            ablation_paths,
            output_dir,
            output_path,
        } = parse_cli_args(&args).unwrap()
        else {
            panic!("backtest command");
        };
        assert_eq!(repo_root, Path::new("repo"));
        assert_eq!(policy_rel_path, "runtime.json");
        assert_eq!(backtest_policy_rel_path, "bt.json");
        assert_eq!(scenario_rel_path.as_deref(), Some("scenario.json"));
        assert_eq!(
            (threads, paths, ablation_paths),
            (Some(0), Some(u32::MAX), Some(17))
        );
        assert_eq!(output_dir, Path::new("out"));
        assert_eq!(output_path.as_deref(), Some(Path::new("copy.json")));
        for flag in flags {
            for (tokens, reason) in [
                (vec_s(&["backtest", flag]), "requires a value"),
                (vec_s(&["backtest", flag, ""]), "cannot be empty"),
                ([args.clone(), vec_s(&[flag, "1"])].concat(), "duplicate"),
            ] {
                let err = parse_cli_args(&tokens).unwrap_err();
                assert!(
                    matches!(err,CliError::Usage{detail} if detail.contains(flag) && detail.contains(reason))
                );
            }
        }
        for flag in ["--paths", "--ablation-paths"] {
            assert!(
                parse_cli_args(&vec_s(&[
                    "backtest",
                    "--output-dir=out",
                    flag,
                    "4294967296"
                ]))
                .unwrap_err()
                .to_string()
                .contains("u32")
            );
        }
        assert!(
            matches!(parse_cli_args(&vec_s(&["backtest","--output-dir=out"])),Ok(CliCommand::Backtest {repo_root,policy_rel_path,backtest_policy_rel_path,scenario_rel_path:None,threads:None,paths:None,ablation_paths:None,output_path:None,..}) if repo_root == Path::new(".") && policy_rel_path==DEFAULT_POLICY_REL_PATH && backtest_policy_rel_path==DEFAULT_BACKTEST_POLICY_REL_PATH)
        );
    }

    #[test]
    fn stdout_errors_propagate_from_both_write_and_flush() {
        struct Sink(bool);
        impl Write for Sink {
            fn write(&mut self, buf: &[u8]) -> std::io::Result<usize> {
                if self.0 {
                    Ok(buf.len())
                } else {
                    Err(std::io::Error::other("write failed"))
                }
            }
            fn flush(&mut self) -> std::io::Result<()> {
                Err(std::io::Error::other("flush failed"))
            }
        }
        for (ok, reason) in [(false, "write failed"), (true, "flush failed")] {
            let err = run_cli_with_writer(&vec_s(&["backtest", "-h"]), Sink(ok)).unwrap_err();
            assert_eq!(
                err.to_string(),
                format!("Failed writing output to `stdout`: {reason}")
            );
        }
    }

    #[test]
    fn unicode_decomposition_preserves_starter_boundaries_and_hangul_extremes() {
        assert_eq!(unicode_ccc('\u{300}'), 230);
        assert_eq!(unicode_ccc('\u{36f}'), 230);
        assert_eq!(unicode_ccc('A'), 0);
        assert_eq!(
            fold_unicode_nfd_lower("A\u{301}\u{327}B\u{300}"),
            "a\u{327}\u{301}b\u{300}"
        );
        assert_eq!(
            fold_unicode_nfd_lower("\u{ac00}\u{d7a3}"),
            "\u{1100}\u{1161}\u{1112}\u{1175}\u{11c2}"
        );
        assert_eq!(fold_unicode_nfd_lower("Ǻ"), "a\u{30a}\u{301}");
        assert!(!paths_alias_case_insensitive(
            &vec_s(&["x"]),
            &vec_s(&["X", "y"])
        ));
        assert!(!paths_alias_case_insensitive(
            &vec_s(&["x"]),
            &vec_s(&["y"])
        ));
        assert!(paths_alias_case_insensitive(
            &vec_s(&["x", "À"]),
            &vec_s(&["X", "a\u{300}"])
        ));
    }

    #[cfg(unix)]
    #[test]
    fn installed_bundle_inode_guard_rejects_live_aliases_and_allows_separate_copies()
    -> std::io::Result<()> {
        let _names = lock_temp_names();
        use std::os::unix::fs::symlink;
        let root = std::env::temp_dir().join(format!("powsec-inodes-{}", std::process::id()));
        fs::create_dir(&root)?;
        let dir = root.join("bundle");
        let copy = root.join("copy.json");
        let check = |file: &Path| verify_output_file_disjoint_from_installed_bundle(&dir, file);
        assert!(matches!(check(&copy), Err(CliError::OutputIo { .. })));
        assert_eq!(
            probe_absent_segments_alias_on_fs(&root, "a", "a", None),
            Some("<output-dir>")
        );
        assert_eq!(
            probe_absent_segments_alias_on_fs(&root, "a", "a", Some("BACKTEST-MANIFEST.JSON")),
            Some("backtest-manifest.json")
        );
        assert_eq!(
            probe_absent_segments_alias_on_fs(&root, "a", "a", Some("copy.json")),
            None
        );
        assert_eq!(fs::read_dir(&root)?.count(), 0);
        fs::create_dir(&dir)?;
        let reserved = dir.join("backtest-manifest.json");
        let hard = root.join("hard.json");
        let link = root.join("link.json");
        fs::write(&reserved, b"original")?;
        fs::hard_link(&reserved, &hard)?;
        symlink(&reserved, &link)?;
        fs::write(&copy, b"original")?;
        fs::copy(&reserved, dir.join("copy.json"))?;
        for dest in [
            &dir,
            &reserved,
            &hard,
            &link,
            &dir.join("TABLE3-SCORECARD.CSV"),
        ] {
            assert!(
                matches!(check(dest), Err(CliError::Usage { .. })),
                "{dest:?}"
            );
            assert!(reject_backtest_output_collision(&dir, dest).is_err());
        }
        assert!(same_existing_symlink_or_target(&reserved, &link));
        assert!(!same_existing_symlink_or_target(&reserved, &copy));
        for dest in [
            &copy,
            &dir.join("copy.json"),
            &root.join("table3-scorecard.csv"),
        ] {
            check(dest).unwrap();
            reject_backtest_output_collision(&dir, dest).unwrap();
        }
        fs::remove_dir_all(root)
    }

    #[test]
    fn error_conversions_preserve_typed_sources_and_display_context() {
        let scenario = ScenarioError::InvalidLoaderPolicy;
        let message = format!("Scenario validation error: {scenario}");
        let err = CliError::from(scenario);
        assert!(matches!(
            err,
            CliError::Scenario(ScenarioError::InvalidLoaderPolicy)
        ));
        assert_eq!(err.to_string(), message);
        let runner = RunnerError::ZeroPathsRequested;
        let message = format!("Monte Carlo runner error: {runner}");
        let err = CliError::from(runner);
        assert!(matches!(
            err,
            CliError::Runner(RunnerError::ZeroPathsRequested)
        ));
        assert_eq!(err.to_string(), message);
        let sobol = SobolError::InvalidExecutionPolicy {
            detail: "bad level",
        };
        let message = format!("Sobol sensitivity error: {sobol}");
        let err = CliError::from(sobol);
        assert!(matches!(
            err,
            CliError::Sobol(SobolError::InvalidExecutionPolicy {
                detail: "bad level"
            })
        ));
        assert_eq!(err.to_string(), message);
        let wire = parse_wire_json_bytes(b"[", 4).unwrap_err();
        let message = wire.to_string();
        assert!(
            matches!(CliError::from(wire),CliError::Runner(RunnerError::JsonEncode(source)) if source.to_string()==message)
        );
        assert_eq!(
            CliError::Backtest {
                detail: "bad clock".into()
            }
            .to_string(),
            "Backtest execution error: bad clock"
        );
        assert_eq!(
            CliError::InvalidBacktestPolicy {
                path: "p".into(),
                detail: "missing".into()
            }
            .to_string(),
            "Invalid backtest policy `p`: missing"
        );
    }

    #[test]
    fn flag_splitting_preserves_embedded_equals_and_numeric_widths() -> Result<(), CliError> {
        assert_eq!(
            split_flag_tokens(&vec_s(&["--a=b=c", "d=e", "--f=", "-g=h"])),
            ["--a", "b=c", "d=e", "--f", "", "-g=h"]
        );
        let args = vec_s(&[
            "backtest",
            "--output-dir=a=b",
            "--threads=0",
            "--paths=4294967295",
            "--ablation-paths=0",
        ]);
        assert!(
            matches!(parse_cli_args(&args)?,CliCommand::Backtest{output_dir,threads:Some(0),paths:Some(u32::MAX),ablation_paths:Some(0),..} if output_dir==Path::new("a=b"))
        );
        for (flag, value) in [
            ("--paths", "4294967296"),
            ("--ablation-paths", "4294967296"),
            ("--threads", "-1"),
        ] {
            assert!(
                matches!(parse_cli_args(&vec_s(&["backtest",flag,value])),Err(CliError::Usage{detail}) if detail.contains(flag)&&detail.contains(value))
            );
        }
        for alias in ["help", "-h", "--help", "version", "-V", "--version"] {
            parse_cli_args(&vec_s(&[alias]))?;
            assert!(
                matches!(parse_cli_args(&vec_s(&[alias,"x"])),Err(CliError::Usage{detail}) if detail.ends_with("accepts no extra arguments"))
            );
        }
        Ok(())
    }

    #[test]
    fn runtime_schema_distinguishes_invalid_definitions_from_invalid_instances()
    -> Result<(), Box<dyn std::error::Error>> {
        let parse = |text: &str| parse_wire_json_bytes(text.as_bytes(), 16);
        for (schema, instance, source, reason) in [
            ("{}", "{}", DEFAULT_POLICY_SCHEMA_REL_PATH, "properties"),
            (
                r#"{"properties":{}}"#,
                "{}",
                DEFAULT_POLICY_SCHEMA_REL_PATH,
                "required",
            ),
            (
                r#"{"properties":{},"required":[false]}"#,
                "{}",
                DEFAULT_POLICY_SCHEMA_REL_PATH,
                "string",
            ),
            (
                r#"{"properties":{},"required":["n"]}"#,
                "{}",
                "p",
                "missing required property `n`",
            ),
            (
                r#"{"properties":{},"required":[]}"#,
                r#"{"n":0}"#,
                "p",
                "unknown property `n`",
            ),
            ("{}", "[]", "p", "root must be a JSON object"),
        ] {
            let err =
                validate_and_decode_policy(&parse(schema)?, &parse(instance)?, "p", String::new())
                    .unwrap_err();
            assert!(
                matches!(&err,CliError::InvalidRuntimePolicy{path,detail} if path==source && detail.contains(reason)),
                "{err}"
            );
        }
        let empty = BTreeMap::new();
        let props = parse(r#"{"n":{}}"#)?;
        let invalid = parse(r#"{"n":"3"}"#)?;
        for (defs, obj, source, reason) in [
            (
                &empty,
                &empty,
                DEFAULT_POLICY_SCHEMA_REL_PATH,
                "missing schema definition",
            ),
            (props.as_object()?, &empty, "p", "missing `n`"),
            (props.as_object()?, invalid.as_object()?, "p", "must be"),
        ] {
            for err in [
                extract_bounded_u32(defs, obj, "n", "p").unwrap_err(),
                extract_bounded_f64(defs, obj, "n", "p").unwrap_err(),
            ] {
                assert!(
                    matches!(&err,CliError::InvalidRuntimePolicy{path,detail} if path==source && detail.contains(reason)),
                    "{err}"
                );
            }
        }
        Ok(())
    }

    #[test]
    fn runtime_numeric_and_slug_bounds_check_both_sides_of_each_endpoint()
    -> Result<(), Box<dyn std::error::Error>> {
        for (key, inclusive, lower) in [
            ("minimum", true, true),
            ("maximum", true, false),
            ("exclusiveMinimum", false, true),
            ("exclusiveMaximum", false, false),
        ] {
            let prop = parse_wire_json_bytes(format!("{{\"{key}\":1}}").as_bytes(), 8)?;
            let bounds = SchemaNumericBounds::from_prop(prop.as_object()?, "schema")?;
            for (value, ok) in [
                (1_f64.next_down(), !lower),
                (1., inclusive),
                (1_f64.next_up(), lower),
                (f64::NAN, false),
                (f64::INFINITY, false),
                (f64::NEG_INFINITY, false),
            ] {
                assert_eq!(bounds.check(value, "n", "p").is_ok(), ok, "{key} {value}");
            }
            let bad = BTreeMap::from([(key.into(), WireJsonValue::Null)]);
            assert!(
                matches!(SchemaNumericBounds::from_prop(&bad,"schema"),Err(CliError::InvalidRuntimePolicy{path,detail}) if path=="schema" && detail.contains(key))
            );
        }
        assert!(validate_slug_id(None, "id", "p").is_err());
        for (slug, ok) in [
            ("aa", false),
            ("1-a", true),
            ("-aa", false),
            ("a_b", false),
            (&"a".repeat(64), true),
            (&"a".repeat(65), false),
        ] {
            let value = WireJsonValue::String(slug.into());
            assert_eq!(validate_slug_id(Some(&value), "id", "p").is_ok(), ok);
        }
        Ok(())
    }

    #[test]
    fn runtime_loader_attributes_schema_and_policy_failures_and_output_errors()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_temp_names();
        let root =
            std::env::temp_dir().join(format!("powsec-runtime-check-{}", std::process::id()));
        fs::create_dir(&root)?;
        let schema = root.join(DEFAULT_POLICY_SCHEMA_REL_PATH);
        fs::create_dir_all(schema.parent().ok_or("schema parent")?)?;
        for bad in [None, Some(b"{".as_slice())] {
            if let Some(bytes) = bad {
                fs::write(&schema, bytes)?;
            }
            assert!(
                matches!(CliRuntimePolicy::load_from_repo(&root,"policy.json"),Err(CliError::InvalidRuntimePolicy{path,..}) if path==DEFAULT_POLICY_SCHEMA_REL_PATH)
            );
        }
        fs::copy(repo_root().join(DEFAULT_POLICY_SCHEMA_REL_PATH), &schema)?;
        let file = root.join("policy.json");
        fs::write(&file, b"[")?;
        assert!(
            matches!(CliRuntimePolicy::load_from_repo(&root,"policy.json"),Err(CliError::InvalidRuntimePolicy{path,..}) if path=="policy.json")
        );
        for dest in [&root, &file.join("result")] {
            assert!(
                matches!(deliver_payload("new".into(),Some(dest)),Err(CliError::OutputIo{destination,..}) if destination==dest.display().to_string())
            );
        }
        assert_eq!(fs::read(&file)?, b"[");
        fs::remove_dir_all(root)?;
        Ok(())
    }

    #[test]
    fn minimal_backtest_preserves_defaults_and_distinguishes_zero_from_absent_overrides()
    -> Result<(), CliError> {
        for raw in ["--threads=0", "--paths=0", "--ablation-paths=0"] {
            let cmd = parse_cli_args(&vec_s(&["backtest", "--output-dir=out=1", raw]))?;
            let CliCommand::Backtest {
                repo_root,
                policy_rel_path,
                backtest_policy_rel_path,
                scenario_rel_path,
                threads,
                paths,
                ablation_paths,
                output_dir,
                output_path,
            } = cmd
            else {
                panic!("expected backtest")
            };
            assert_eq!(repo_root, Path::new("."));
            assert_eq!(policy_rel_path, DEFAULT_POLICY_REL_PATH);
            assert_eq!(backtest_policy_rel_path, DEFAULT_BACKTEST_POLICY_REL_PATH);
            assert_eq!(output_dir, Path::new("out=1"));
            assert!(scenario_rel_path.is_none() && output_path.is_none());
            assert_eq!(threads, (raw == "--threads=0").then_some(0));
            assert_eq!(paths, (raw == "--paths=0").then_some(0));
            assert_eq!(ablation_paths, (raw == "--ablation-paths=0").then_some(0));
        }
        Ok(())
    }

    #[cfg(unix)]
    #[test]
    fn dangling_links_match_by_link_identity_not_by_missing_target() -> std::io::Result<()> {
        let _names = lock_temp_names();
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let a = temp.path().join("a");
        let b = temp.path().join("b");
        std::os::unix::fs::symlink("missing", &a)?;
        std::os::unix::fs::symlink("missing", &b)?;
        assert!(!same_existing_inode(&a, &a));
        assert!(same_existing_symlink_or_target(&a, &a));
        assert!(!same_existing_symlink_or_target(&a, &b));
        Ok(())
    }

    #[test]
    fn probe_retries_only_occupied_names_and_keeps_foreign_contents() -> std::io::Result<()> {
        let _names = lock_temp_names();
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let root = temp.path();
        let seq = TEMP_FILE_SEQ.load(Ordering::Relaxed);
        let name = |n| root.join(format!(".powsec-alias-probe-{}-{n}", std::process::id()));
        fs::create_dir(name(seq))?;
        let sentinel = name(seq).join("sentinel");
        fs::write(&sentinel, b"keep")?;
        let probe = AliasProbeGuard::create_exclusive(root).unwrap();
        assert_eq!(probe.path(), name(seq + 1));
        drop(probe);
        assert!(!name(seq + 1).try_exists()?);
        assert!(AliasProbeGuard::create_exclusive(&sentinel).is_none());
        assert_eq!(TEMP_FILE_SEQ.load(Ordering::Relaxed), seq + 3);
        assert_eq!(fs::read(sentinel)?, b"keep");
        Ok(())
    }

    #[test]
    fn probe_requires_identity_as_well_as_a_visible_name() {
        let _names = lock_temp_names();
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let probe = |out, leaf| probe_absent_segments_alias_on_fs(temp.path(), "dir", out, leaf);
        // The probe root exists, but it is not the child directory.
        assert_eq!(probe(".", None), None);
        // Reach a reserved filename without matching its spelling. Only the Unix
        // implementation follows the parent component when checking identity.
        let hit = probe("dir", Some("../dir/backtest-manifest.json"));
        #[cfg(unix)]
        assert_eq!(hit, Some(backtest::BACKTEST_MANIFEST_FILE));
        #[cfg(not(unix))]
        assert_eq!(hit, None);
    }

    #[cfg(unix)]
    #[test]
    fn absent_segment_probe_cleans_up_directory_and_reserved_leaf_checks() -> std::io::Result<()> {
        let _names = lock_temp_names();
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let parent = temp.path();
        let reserved = backtest::BACKTEST_ALL_ARTIFACT_FILES.last().unwrap();
        assert_eq!(
            probe_absent_segments_alias_on_fs(parent, "dir", "dir", None),
            Some("<output-dir>")
        );
        assert_eq!(
            probe_absent_segments_alias_on_fs(
                parent,
                "dir",
                "dir",
                Some(&reserved.to_ascii_uppercase())
            ),
            Some(*reserved)
        );
        assert_eq!(
            probe_absent_segments_alias_on_fs(parent, "dir", "other", Some(reserved)),
            None
        );
        assert_eq!(
            probe_absent_segments_alias_on_fs(parent, "dir", "dir", Some("separate.json")),
            None
        );
        assert_eq!(fs::read_dir(parent)?.count(), 0);
        Ok(())
    }

    #[cfg(unix)]
    #[test]
    fn preflight_detects_hardlinked_artifacts_and_rejects_each_terminal_link()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_temp_names();
        use std::os::unix::fs::symlink;
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let root = temp.path();
        let bundle = root.join("bundle");
        fs::create_dir(&bundle)?;
        let reserved = backtest::BACKTEST_ALL_ARTIFACT_FILES.last().unwrap();
        let artifact = bundle.join(reserved);
        fs::write(&artifact, "data")?;
        let hard = root.join("hard");
        fs::hard_link(&artifact, &hard)?;
        let file_link = root.join("file-link");
        let dir_link = root.join("dir-link");
        symlink(&artifact, &file_link)?;
        symlink(&bundle, &dir_link)?;
        let copy = root.join("copy");
        fs::copy(&artifact, &copy)?;
        reject_backtest_output_collision(&bundle, &copy)?;
        for (dir, out, reason) in [
            (&bundle, &hard, *reserved),
            (&bundle, &file_link, "file output path"),
            (&dir_link, &copy, "output directory path"),
            (&bundle, &bundle, "existing directory"),
        ] {
            assert!(
                matches!(reject_backtest_output_collision(dir,out),Err(CliError::Usage{detail}) if detail.contains(reason)),
                "{reason}"
            );
        }
        Ok(())
    }

    #[test]
    fn preflight_probes_only_a_single_missing_directory_and_its_direct_children()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_temp_names();
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let root = temp.path();
        // A successful probe removes itself, leaving only its sequence increment.
        for (dir, out, attempts) in [
            ("bundle", "other", 1),
            ("bundle", "bundle/copy.json", 1),
            ("bundle", "bundle/nested/copy.json", 0),
            ("bundle/nested", "bundle/copy.json", 0),
            ("bundle/nested", "bundle", 0),
            ("bundle/nested", "bundle/nested/copy.json", 0),
        ] {
            let seq = TEMP_FILE_SEQ.load(Ordering::Relaxed);
            reject_backtest_output_collision(&root.join(dir), &root.join(out))?;
            assert_eq!(
                TEMP_FILE_SEQ.load(Ordering::Relaxed) - seq,
                attempts,
                "{dir}, {out}"
            );
            assert_eq!(fs::read_dir(root)?.count(), 0);
        }
        Ok(())
    }

    #[test]
    fn installed_reserved_name_is_scoped_to_its_parent() -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_temp_names();
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let dir = temp.path().join("bundle");
        fs::create_dir(&dir)?;
        let leaf = "BACKTEST-MANIFEST.JSON";
        let check = |out: &Path| verify_output_file_disjoint_from_installed_bundle(&dir, out);
        assert!(
            matches!(check(&dir.join(leaf)), Err(CliError::Usage { detail })
            if detail.contains(backtest::BACKTEST_MANIFEST_FILE))
        );
        check(&temp.path().join(leaf))?;
        check(Path::new(leaf))?;
        Ok(())
    }

    #[test]
    fn collision_preflight_compares_all_absent_components_not_only_the_leaf()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_temp_names();
        let temp = AliasProbeGuard::create_exclusive(&std::env::temp_dir()).unwrap();
        let root = temp.path();
        let bundle = root.join("New/Résult");
        let alias = root.join("NEW/re\u{301}sult");
        assert!(
            matches!(reject_backtest_output_collision(&bundle,&alias),Err(CliError::Usage{detail}) if detail.contains("collides with `--output-dir`"))
        );
        for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
            assert!(
                matches!(reject_backtest_output_collision(&bundle,&alias.join(reserved.to_ascii_uppercase())),Err(CliError::Usage{detail}) if detail.contains(reserved))
            );
            reject_backtest_output_collision(&bundle, &root.join("Other/Résult").join(reserved))?;
            reject_backtest_output_collision(&bundle, &bundle.join("deeper").join(reserved))?;
        }
        assert_eq!(fs::read_dir(root)?.count(), 0);
        Ok(())
    }

    #[test]
    fn cli_diagnostics_preserve_variant_label_destination_and_detail() {
        let scenario = ScenarioError::InvalidLoaderPolicy;
        let runner = RunnerError::ZeroPathsRequested;
        let sobol = SobolError::InvalidExecutionPolicy {
            detail: "bad level",
        };
        let messages = [
            (
                format!("Scenario validation error: {scenario}"),
                CliError::Scenario(scenario),
            ),
            (
                format!("Monte Carlo runner error: {runner}"),
                CliError::Runner(runner),
            ),
            (
                format!("Sobol sensitivity error: {sobol}"),
                CliError::Sobol(sobol),
            ),
            (
                "CLI usage error: usage".into(),
                CliError::Usage {
                    detail: "usage".into(),
                },
            ),
            (
                "Invalid CLI runtime policy `p`: runtime".into(),
                CliError::InvalidRuntimePolicy {
                    path: "p".into(),
                    detail: "runtime".into(),
                },
            ),
            (
                "Invalid backtest policy `b`: invalid".into(),
                CliError::InvalidBacktestPolicy {
                    path: "b".into(),
                    detail: "invalid".into(),
                },
            ),
            (
                "Backtest execution error: failed".into(),
                CliError::Backtest {
                    detail: "failed".into(),
                },
            ),
            (
                "Failed writing output to `d`: io".into(),
                CliError::OutputIo {
                    destination: "d".into(),
                    detail: "io".into(),
                },
            ),
        ];
        for (expected, err) in messages {
            assert_eq!(err.to_string(), expected);
        }
    }

    #[test]
    fn duplicate_flags_do_not_consume_the_next_argument() -> Result<(), CliError> {
        let args = vec_s(&["value", "", "next"]);
        let mut iter = args.iter();
        let mut seen = BTreeSet::new();
        assert_eq!(next_flag_value(&mut iter, "--a", &mut seen)?, "value");
        for (flag, reason) in [
            ("--a", "duplicate option `--a`"),
            ("--b", "option `--b` value cannot be empty"),
        ] {
            assert!(
                matches!(next_flag_value(&mut iter,flag,&mut seen),Err(CliError::Usage{detail}) if detail==reason)
            );
        }
        assert_eq!(next_flag_value(&mut iter, "--c", &mut seen)?, "next");
        assert!(
            matches!(next_flag_value(&mut iter,"--d",&mut seen),Err(CliError::Usage{detail}) if detail=="option `--d` requires a value")
        );
        let mut runtime = CliRuntimePolicy::load_from_repo(&repo_root(), DEFAULT_POLICY_REL_PATH)?;
        runtime.scenario_schema_rel_path = "custom.json".into();
        runtime.max_json_depth = 13;
        runtime.signaling_share_abs_tol = 0.00025;
        let loader = runtime.scenario_loader_policy();
        assert_eq!(loader.schema_rel_path, "custom.json");
        assert_eq!(loader.dataset_policy.max_json_depth, 13);
        assert_eq!(loader.dataset_policy.signaling_share_abs_tol, 0.00025);
        Ok(())
    }

    #[test]
    fn decomposition_appends_exact_jamo_and_latin_combining_marks() {
        let mut out = vec!['/'];
        for c in ['\u{ac00}', '\u{ac01}', '\u{ae4c}', 'é', 'Ω'] {
            decompose_char_nfd(c, &mut out);
        }
        assert_eq!(
            out.iter().collect::<String>(),
            "/\u{1100}\u{1161}\u{1100}\u{1161}\u{11a8}\u{1101}\u{1161}e\u{301}Ω"
        );
    }

    #[test]
    fn inode_comparison_and_probe_drop_handle_nonempty_directories()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_temp_names();
        let guard =
            AliasProbeGuard::create_exclusive(&std::env::temp_dir()).ok_or("probe directory")?;
        let root = guard.path().to_owned();
        let a = root.join("a");
        let b = root.join("b");
        fs::write(&a, b"same")?;
        assert!(same_existing_inode(&a, &a));
        assert!(!same_existing_inode(&a, &b));
        fs::write(&b, b"same")?;
        assert!(!same_existing_inode(&a, &b));
        assert!(same_existing_symlink_or_target(&a, &a));
        assert!(!same_existing_symlink_or_target(&a, &b));
        #[cfg(unix)]
        {
            let link = root.join("alias");
            fs::hard_link(&a, &link)?;
            assert!(same_existing_inode(&link, &a));
        }
        drop(guard);
        assert!(!root.try_exists()?);
        Ok(())
    }
}
