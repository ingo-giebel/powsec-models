//! Metadata-driven Draft 2020-12 `scenario.schema.json` validator and RFC 6901 pointer resolver.
//!
//! To satisfy `PSM-REQ-002` (zero hard-coded tuning constants), all structural parameter bounds,
//! string formats, required-field sets, closed-object policies, and conditional `allOf` rules are
//! loaded directly from the authoritative `configuration/scenario.schema.json` metadata artifact
//! rather than embedded as magic literals in Rust source code.

use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

use crate::scenario::ScenarioError;
use crate::sha256::sha256_hex;
use crate::wire_json::{WireJsonNumber, WireJsonValue, parse_wire_json_bytes};

const EXPECTED_SCENARIO_SCHEMA_ID: &str = "urn:powsec-models:schema:scenario:2";

/// Loaded Draft 2020-12 scenario schema contract (`urn:powsec-models:schema:scenario:2`).
///
/// Constructed from `configuration/scenario.schema.json` (or in-memory schema bytes) so structural
/// validation and Sobol target-pointer resolution derive every bound from declared metadata.
#[derive(Debug, Clone, PartialEq)]
pub struct ScenarioSchemaContract {
    root: WireJsonValue,
    schema_sha256: String,
}

impl ScenarioSchemaContract {
    /// Loads and verifies a `scenario.schema.json` contract from a repository-relative path.
    ///
    /// # Guarantees
    ///
    /// Reads the raw UTF-8 JSON bytes at `repo_root.join(schema_rel_path)` after rejecting path
    /// traversal, parses with duplicate-key rejection up to `max_json_depth`, verifies `$id`
    /// equals `"urn:powsec-models:schema:scenario:2"`, and records the raw-file SHA-256 digest.
    ///
    /// # Caller Requirements
    ///
    /// `schema_rel_path` must be a safe repository-relative `.json` path without `..`, leading
    /// `/`, `\`, or CR/LF characters, and `max_json_depth` must be at least `1`.
    ///
    /// # Errors
    ///
    /// Returns [`ScenarioError::InvalidLoaderPolicy`] if `max_json_depth == 0`,
    /// [`ScenarioError::UnsafeRelativePath`] if `schema_rel_path` is unsafe,
    /// [`ScenarioError::IoError`] if reading fails, [`ScenarioError::WireJson`] if wire-JSON
    /// parsing fails, or [`ScenarioError::InvalidSchemaDocument`] if the document lacks the
    /// expected `$id` or `$defs` structure.
    ///
    /// # Cancellation and Commit Point
    ///
    /// Pure read-only verification; performs no file writes or external mutations.
    ///
    /// # Non-Guarantees
    ///
    /// Validates the `powsec-models` Draft 2020-12 scenario schema vocabulary rather than
    /// arbitrary remote `$ref` network schemas.
    pub fn from_file(
        repo_root: &Path,
        schema_rel_path: &str,
        max_json_depth: usize,
    ) -> Result<Self, ScenarioError> {
        if max_json_depth == 0 {
            return Err(ScenarioError::InvalidLoaderPolicy);
        }
        validate_safe_rel_json_path(schema_rel_path)?;
        let full_path = repo_root.join(schema_rel_path);
        let raw_bytes = match fs::read(&full_path) {
            Ok(bytes) => bytes,
            Err(err) => {
                return Err(ScenarioError::IoError {
                    path: String::from(schema_rel_path),
                    detail: err.to_string(),
                });
            }
        };
        Self::from_json_bytes(&raw_bytes, max_json_depth)
    }

    /// Parses and verifies a `scenario.schema.json` contract from raw UTF-8 JSON bytes.
    ///
    /// # Examples
    ///
    /// ```
    /// use powsec_core::scenario_schema::ScenarioSchemaContract;
    /// use powsec_core::wire_json::parse_wire_json;
    ///
    /// let raw_schema = br#"{
    ///   "$id": "urn:powsec-models:schema:scenario:2",
    ///   "type": "object",
    ///   "additionalProperties": false,
    ///   "required": ["alpha"],
    ///   "properties": { "alpha": { "type": "number", "minimum": 0.0, "maximum": 1.0 } }
    /// }"#;
    /// let contract = ScenarioSchemaContract::from_json_bytes(raw_schema, 8)?;
    /// assert_eq!(contract.schema_sha256().len(), 64);
    /// let good = parse_wire_json(r#"{"alpha": 0.5}"#, 4).expect("valid json");
    /// assert!(contract.validate_scenario_wire(&good).is_ok());
    /// # Ok::<(), powsec_core::scenario::ScenarioError>(())
    /// ```
    ///
    /// # Errors
    ///
    /// Returns [`ScenarioError::InvalidLoaderPolicy`] if `max_json_depth == 0`,
    /// [`ScenarioError::WireJson`] if UTF-8 or duplicate-free JSON parsing fails, or
    /// [`ScenarioError::InvalidSchemaDocument`] if `$id` or `$defs` is missing or incompatible.
    pub fn from_json_bytes(raw_bytes: &[u8], max_json_depth: usize) -> Result<Self, ScenarioError> {
        if max_json_depth == 0 {
            return Err(ScenarioError::InvalidLoaderPolicy);
        }
        let schema_sha256 = sha256_hex(raw_bytes);
        let root = match parse_wire_json_bytes(raw_bytes, max_json_depth) {
            Ok(val) => val,
            Err(source) => {
                return Err(ScenarioError::WireJson {
                    context: String::from("scenario.schema.json"),
                    source,
                });
            }
        };
        let obj = schema_obj(&root, "root of scenario.schema.json must be a JSON object")?;
        let Some(id_val) = obj.get("$id") else {
            return Err(ScenarioError::InvalidSchemaDocument {
                detail: String::from("scenario.schema.json is missing `$id`"),
            });
        };
        let id = schema_str(id_val, "scenario.schema.json `$id` must be a string")?;
        if id != EXPECTED_SCENARIO_SCHEMA_ID {
            return Err(ScenarioError::InvalidSchemaDocument {
                detail: format!(
                    "unexpected schema `$id` `{id}` (expected `{EXPECTED_SCENARIO_SCHEMA_ID}`)"
                ),
            });
        }
        if let Some(defs) = obj.get("$defs") {
            schema_obj(defs, "`$defs` in scenario.schema.json must be an object")?;
        }
        Ok(Self {
            root,
            schema_sha256,
        })
    }

    /// Returns the 64-character lowercase hexadecimal SHA-256 digest of the loaded schema bytes.
    #[must_use]
    pub fn schema_sha256(&self) -> &str {
        &self.schema_sha256
    }

    /// Validates a parsed wire-JSON scenario document against all structural rules declared in
    /// `scenario.schema.json`.
    ///
    /// # Errors
    ///
    /// Returns [`ScenarioError::SchemaViolation`] naming the offending RFC 6901 pointer and failed
    /// constraint, or [`ScenarioError::InvalidSchemaDocument`] if the schema contains an
    /// unresolvable local `$ref` or unsupported pattern keyword.
    pub fn validate_scenario_wire(&self, instance: &WireJsonValue) -> Result<(), ScenarioError> {
        let root_obj = schema_obj(&self.root, "schema root is not an object")?;
        let empty_defs = BTreeMap::new();
        let defs = match root_obj.get("$defs") {
            Some(v) => schema_obj(v, "`$defs` is not an object")?,
            None => &empty_defs,
        };
        validate_node(root_obj, defs, instance, "")
    }

    /// Resolves an RFC 6901 JSON Pointer on `instance` and confirms via `scenario.schema.json`
    /// that the target parameter exists and has JSON Schema `"type": "number"` (continuous float,
    /// rejecting `"integer"`, `"boolean"`, `"string"`, `"object"`, and `"array"` targets).
    ///
    /// # Errors
    ///
    /// Returns [`ScenarioError::InvalidSobolTargetPointer`] if `pointer` is malformed, points
    /// outside `/exogenous_factors` and `/engine1_daa..engine5_liquidity_cascade`, traverses an
    /// out-of-bounds or non-canonical array index, or resolves to a non-`number` field.
    pub fn resolve_number_pointer(
        &self,
        dimension_id: &str,
        pointer: &str,
        instance: &WireJsonValue,
    ) -> Result<f64, ScenarioError> {
        let tokens = parse_rfc6901_pointer(dimension_id, pointer)?;
        if tokens.len() < 2
            || !matches!(
                tokens[0].as_str(),
                "exogenous_factors"
                    | "engine1_daa"
                    | "engine2_miners"
                    | "engine3_pool_governance"
                    | "engine4_fee_thermostat"
                    | "engine5_liquidity_cascade"
            )
        {
            return Err(ScenarioError::InvalidSobolTargetPointer {
                dimension_id: String::from(dimension_id),
                target_pointer: String::from(pointer),
                detail: String::from(
                    "target_pointer must address a leaf under exogenous_factors or engine1_daa..engine5_liquidity_cascade",
                ),
            });
        }

        let root_obj = schema_obj(&self.root, "schema root is not an object")?;
        let empty_defs = BTreeMap::new();
        let defs = match root_obj.get("$defs") {
            Some(v) => schema_obj(v, "`$defs` is not an object")?,
            None => &empty_defs,
        };

        let mut cur_schema = deref_schema(root_obj, defs)?;
        let mut cur_val = instance;
        for tok in &tokens {
            let schema_type = cur_schema.get("type").and_then(|v| v.as_str().ok());
            match (schema_type, cur_val) {
                (Some("object"), WireJsonValue::Object(map)) => {
                    let Some(next_val) = map.get(tok.as_str()) else {
                        return Err(ScenarioError::InvalidSobolTargetPointer {
                            dimension_id: String::from(dimension_id),
                            target_pointer: String::from(pointer),
                            detail: format!("object member `{tok}` does not exist in scenario"),
                        });
                    };
                    let next_schema_val = if let Some(props) = cur_schema
                        .get("properties")
                        .and_then(|p| p.as_object().ok())
                        && let Some(prop_schema) = props.get(tok.as_str())
                    {
                        prop_schema
                    } else if let Some(add_props) = cur_schema.get("additionalProperties")
                        && add_props.as_object().is_ok()
                    {
                        add_props
                    } else {
                        return Err(ScenarioError::InvalidSobolTargetPointer {
                            dimension_id: String::from(dimension_id),
                            target_pointer: String::from(pointer),
                            detail: format!(
                                "schema does not declare property `{tok}` at target path"
                            ),
                        });
                    };
                    let next_schema_obj =
                        schema_obj(next_schema_val, "property subschema must be an object")?;
                    cur_schema = deref_schema(next_schema_obj, defs)?;
                    cur_val = next_val;
                }
                (Some("array"), WireJsonValue::Array(items)) => {
                    let Some(idx) = parse_rfc6901_array_index(tok) else {
                        return Err(ScenarioError::InvalidSobolTargetPointer {
                            dimension_id: String::from(dimension_id),
                            target_pointer: String::from(pointer),
                            detail: format!("invalid RFC 6901 array index `{tok}`"),
                        });
                    };
                    let Some(next_val) = items.get(idx) else {
                        return Err(ScenarioError::InvalidSobolTargetPointer {
                            dimension_id: String::from(dimension_id),
                            target_pointer: String::from(pointer),
                            detail: format!(
                                "array index {idx} out of bounds (len {})",
                                items.len()
                            ),
                        });
                    };
                    let Some(items_val) = cur_schema.get("items") else {
                        return Err(ScenarioError::InvalidSobolTargetPointer {
                            dimension_id: String::from(dimension_id),
                            target_pointer: String::from(pointer),
                            detail: String::from("array schema lacks `items` subschema"),
                        });
                    };
                    let items_schema =
                        schema_obj(items_val, "`items` subschema must be an object")?;
                    cur_schema = deref_schema(items_schema, defs)?;
                    cur_val = next_val;
                }
                _ => {
                    return Err(ScenarioError::InvalidSobolTargetPointer {
                        dimension_id: String::from(dimension_id),
                        target_pointer: String::from(pointer),
                        detail: format!(
                            "cannot traverse segment `{tok}` through non-container leaf"
                        ),
                    });
                }
            }
        }

        let leaf_schema_type = cur_schema.get("type").and_then(|v| v.as_str().ok());
        if leaf_schema_type != Some("number") {
            return Err(ScenarioError::InvalidSobolTargetPointer {
                dimension_id: String::from(dimension_id),
                target_pointer: String::from(pointer),
                detail: format!(
                    "target leaf must have schema type `number` (continuous float), found `{}`",
                    leaf_schema_type.unwrap_or("non-numeric")
                ),
            });
        }
        let Ok(num) = cur_val.as_f64_finite() else {
            return Err(ScenarioError::InvalidSobolTargetPointer {
                dimension_id: String::from(dimension_id),
                target_pointer: String::from(pointer),
                detail: String::from("target leaf in scenario is not a finite number"),
            });
        };
        Ok(num)
    }
}

/// Validates that `rel_path` is a safe repository-relative `.json` path without traversal or
/// newline characters.
///
/// # Errors
///
/// Returns [`ScenarioError::UnsafeRelativePath`] if `rel_path` is empty, absolute, contains `\`,
/// `\r`, `\n`, `.` or `..` segments, or does not end with `.json`.
pub fn validate_safe_rel_json_path(rel_path: &str) -> Result<(), ScenarioError> {
    if rel_path.contains('\\')
        || rel_path.contains('\r')
        || rel_path.contains('\n')
        || !Path::new(rel_path)
            .extension()
            .is_some_and(|ext| ext.eq_ignore_ascii_case("json"))
    {
        return Err(ScenarioError::UnsafeRelativePath {
            path: String::from(rel_path),
        });
    }
    for segment in rel_path.split('/') {
        if segment.is_empty() || segment == "." || segment == ".." {
            return Err(ScenarioError::UnsafeRelativePath {
                path: String::from(rel_path),
            });
        }
    }
    Ok(())
}

/// Mutates a floating-point leaf in `instance` addressed by an RFC 6901 `pointer`.
pub(crate) fn mutate_wire_number_pointer(
    dimension_id: &str,
    pointer: &str,
    instance: &mut WireJsonValue,
    new_value: f64,
) -> Result<(), ScenarioError> {
    if !new_value.is_finite() {
        return Err(ScenarioError::InvalidSobolTargetPointer {
            dimension_id: String::from(dimension_id),
            target_pointer: String::from(pointer),
            detail: String::from("transformed Sobol value is not finite"),
        });
    }
    let tokens = parse_rfc6901_pointer(dimension_id, pointer)?;
    let mut cur = instance;
    for tok in &tokens {
        cur = match cur {
            WireJsonValue::Object(map) => {
                let Some(next) = map.get_mut(tok.as_str()) else {
                    return Err(ScenarioError::InvalidSobolTargetPointer {
                        dimension_id: String::from(dimension_id),
                        target_pointer: String::from(pointer),
                        detail: format!("missing object member `{tok}` during mutation"),
                    });
                };
                next
            }
            WireJsonValue::Array(items) => {
                let Some(idx) = parse_rfc6901_array_index(tok) else {
                    return Err(ScenarioError::InvalidSobolTargetPointer {
                        dimension_id: String::from(dimension_id),
                        target_pointer: String::from(pointer),
                        detail: format!("invalid array index `{tok}` during mutation"),
                    });
                };
                let Some(next) = items.get_mut(idx) else {
                    return Err(ScenarioError::InvalidSobolTargetPointer {
                        dimension_id: String::from(dimension_id),
                        target_pointer: String::from(pointer),
                        detail: format!("array index {idx} out of bounds during mutation"),
                    });
                };
                next
            }
            _ => {
                return Err(ScenarioError::InvalidSobolTargetPointer {
                    dimension_id: String::from(dimension_id),
                    target_pointer: String::from(pointer),
                    detail: format!("cannot traverse `{tok}` through scalar value"),
                });
            }
        };
    }
    if !matches!(cur, WireJsonValue::Number(_)) {
        return Err(ScenarioError::InvalidSobolTargetPointer {
            dimension_id: String::from(dimension_id),
            target_pointer: String::from(pointer),
            detail: String::from("target leaf is not a JSON number"),
        });
    }
    *cur = WireJsonValue::Number(WireJsonNumber::Float {
        value: new_value,
        has_fraction_or_exponent: true,
    });
    Ok(())
}

fn schema_obj<'a>(
    val: &'a WireJsonValue,
    detail: &'static str,
) -> Result<&'a BTreeMap<String, WireJsonValue>, ScenarioError> {
    match val.as_object() {
        Ok(map) => Ok(map),
        Err(_) => Err(ScenarioError::InvalidSchemaDocument {
            detail: String::from(detail),
        }),
    }
}

fn schema_arr<'a>(
    val: &'a WireJsonValue,
    detail: &'static str,
) -> Result<&'a [WireJsonValue], ScenarioError> {
    match val.as_array() {
        Ok(arr) => Ok(arr),
        Err(_) => Err(ScenarioError::InvalidSchemaDocument {
            detail: String::from(detail),
        }),
    }
}

fn schema_str<'a>(val: &'a WireJsonValue, detail: &'static str) -> Result<&'a str, ScenarioError> {
    match val.as_str() {
        Ok(s) => Ok(s),
        Err(_) => Err(ScenarioError::InvalidSchemaDocument {
            detail: String::from(detail),
        }),
    }
}

fn schema_u64(val: &WireJsonValue, detail: &'static str) -> Result<u64, ScenarioError> {
    match val.as_u64_exact() {
        Ok(n) => Ok(n),
        Err(_) => Err(ScenarioError::InvalidSchemaDocument {
            detail: String::from(detail),
        }),
    }
}

fn schema_f64(val: &WireJsonValue, detail: &'static str) -> Result<f64, ScenarioError> {
    match val.as_f64_finite() {
        Ok(n) => Ok(n),
        Err(_) => Err(ScenarioError::InvalidSchemaDocument {
            detail: String::from(detail),
        }),
    }
}

fn parse_rfc6901_pointer(dimension_id: &str, pointer: &str) -> Result<Vec<String>, ScenarioError> {
    if !pointer.starts_with('/') || pointer.contains('\r') || pointer.contains('\n') {
        return Err(ScenarioError::InvalidSobolTargetPointer {
            dimension_id: String::from(dimension_id),
            target_pointer: String::from(pointer),
            detail: String::from("RFC 6901 pointer must start with `/` and contain no newlines"),
        });
    }
    let mut tokens = Vec::new();
    for raw_seg in &pointer.split('/').collect::<Vec<_>>()[1..] {
        if raw_seg.is_empty() {
            return Err(ScenarioError::InvalidSobolTargetPointer {
                dimension_id: String::from(dimension_id),
                target_pointer: String::from(pointer),
                detail: String::from("empty RFC 6901 reference token is forbidden"),
            });
        }
        let mut unescaped = String::with_capacity(raw_seg.len());
        let mut chars = raw_seg.chars();
        while let Some(ch) = chars.next() {
            if ch == '~' {
                match chars.next() {
                    Some('0') => unescaped.push('~'),
                    Some('1') => unescaped.push('/'),
                    _ => {
                        return Err(ScenarioError::InvalidSobolTargetPointer {
                            dimension_id: String::from(dimension_id),
                            target_pointer: String::from(pointer),
                            detail: format!("invalid RFC 6901 tilde escape in segment `{raw_seg}`"),
                        });
                    }
                }
            } else {
                unescaped.push(ch);
            }
        }
        tokens.push(unescaped);
    }
    Ok(tokens)
}

fn parse_rfc6901_array_index(token: &str) -> Option<usize> {
    if token.is_empty() || (token.len() > 1 && token.starts_with('0')) {
        return None;
    }
    if !token.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    token.parse::<usize>().ok()
}

fn escape_pointer_token(token: &str) -> String {
    token.replace('~', "~0").replace('/', "~1")
}

fn deref_schema<'a>(
    schema_obj_in: &'a BTreeMap<String, WireJsonValue>,
    defs: &'a BTreeMap<String, WireJsonValue>,
) -> Result<&'a BTreeMap<String, WireJsonValue>, ScenarioError> {
    if let Some(ref_val) = schema_obj_in.get("$ref") {
        let ref_str = schema_str(ref_val, "`$ref` value must be a string")?;
        let Some(def_name) = ref_str.strip_prefix("#/$defs/") else {
            return Err(ScenarioError::InvalidSchemaDocument {
                detail: format!("unsupported `$ref` target `{ref_str}`"),
            });
        };
        let Some(def_val) = defs.get(def_name) else {
            return Err(ScenarioError::InvalidSchemaDocument {
                detail: format!("missing `$defs/{def_name}`"),
            });
        };
        return schema_obj(def_val, "target `$defs` entry must be an object");
    }
    Ok(schema_obj_in)
}

fn validate_node(
    raw_schema: &BTreeMap<String, WireJsonValue>,
    defs: &BTreeMap<String, WireJsonValue>,
    instance: &WireJsonValue,
    pointer: &str,
) -> Result<(), ScenarioError> {
    let schema = deref_schema(raw_schema, defs)?;

    if let Some(type_val) = schema.get("type") {
        let expected_type = schema_str(type_val, "schema `type` must be a string")?;
        validate_instance_type(expected_type, instance, pointer)?;
    }

    if let Some(const_val) = schema.get("const")
        && !wire_values_schema_equal(instance, const_val)
    {
        return Err(ScenarioError::SchemaViolation {
            pointer: String::from(pointer),
            detail: String::from("value does not match schema `const` constraint"),
        });
    }

    if let Some(enum_val) = schema.get("enum") {
        let arr = schema_arr(enum_val, "schema `enum` must be an array")?;
        if !arr
            .iter()
            .any(|candidate| wire_values_schema_equal(instance, candidate))
        {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: String::from("value is not a member of schema `enum`"),
            });
        }
    }

    if let Ok(num) = instance.as_f64_finite() {
        validate_numeric_bounds(schema, num, pointer)?;
    }

    if let Ok(text) = instance.as_str() {
        validate_string_constraints(schema, text, pointer)?;
    }

    if let Ok(items) = instance.as_array() {
        validate_array_constraints(schema, defs, items, pointer)?;
    }

    if let Ok(obj) = instance.as_object() {
        validate_object_constraints(schema, defs, obj, pointer)?;
    }

    if let Some(not_val) = schema.get("not") {
        let not_obj = schema_obj(not_val, "schema `not` must be an object")?;
        if validate_node(not_obj, defs, instance, pointer).is_ok() {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: String::from("value matched forbidden `not` subschema"),
            });
        }
    }

    if let Some(all_of_val) = schema.get("allOf") {
        for clause in schema_arr(all_of_val, "schema `allOf` must be an array")? {
            let clause_obj = schema_obj(clause, "`allOf` entry must be an object")?;
            validate_node(clause_obj, defs, instance, pointer)?;
        }
    }

    if let Some(if_val) = schema.get("if") {
        let if_obj = schema_obj(if_val, "schema `if` must be an object")?;
        if validate_node(if_obj, defs, instance, pointer).is_ok()
            && let Some(then_val) = schema.get("then")
        {
            let then_obj = schema_obj(then_val, "schema `then` must be an object")?;
            validate_node(then_obj, defs, instance, pointer)?;
        }
    }

    Ok(())
}

fn validate_instance_type(
    expected_type: &str,
    instance: &WireJsonValue,
    pointer: &str,
) -> Result<(), ScenarioError> {
    let valid = match expected_type {
        "object" => instance.as_object().is_ok(),
        "array" => instance.as_array().is_ok(),
        "string" => instance.as_str().is_ok(),
        "boolean" => instance.as_bool().is_ok(),
        "number" => instance.as_f64_finite().is_ok(),
        "integer" => match instance {
            WireJsonValue::Number(
                WireJsonNumber::UnsignedInt(_) | WireJsonNumber::SignedInt(_),
            ) => true,
            WireJsonValue::Number(WireJsonNumber::Float {
                has_fraction_or_exponent,
                ..
            }) => !has_fraction_or_exponent,
            _ => false,
        },
        other => {
            return Err(ScenarioError::InvalidSchemaDocument {
                detail: format!("unsupported JSON Schema `type` `{other}`"),
            });
        }
    };
    if !valid {
        return Err(ScenarioError::SchemaViolation {
            pointer: String::from(pointer),
            detail: format!(
                "expected JSON `{expected_type}`, found `{}`",
                instance.kind_name()
            ),
        });
    }
    Ok(())
}

fn wire_values_schema_equal(lhs: &WireJsonValue, rhs: &WireJsonValue) -> bool {
    match (lhs.as_f64_finite(), rhs.as_f64_finite()) {
        (Ok(a), Ok(b)) => a == b,
        _ => lhs == rhs,
    }
}

fn validate_numeric_bounds(
    schema: &BTreeMap<String, WireJsonValue>,
    num: f64,
    pointer: &str,
) -> Result<(), ScenarioError> {
    if let Some(min_v) = schema.get("minimum") {
        let bound = schema_f64(min_v, "schema `minimum` must be numeric")?;
        if num < bound {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("value {num} is below `minimum` {bound}"),
            });
        }
    }
    if let Some(max_v) = schema.get("maximum") {
        let bound = schema_f64(max_v, "schema `maximum` must be numeric")?;
        if num > bound {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("value {num} exceeds `maximum` {bound}"),
            });
        }
    }
    if let Some(ex_min_v) = schema.get("exclusiveMinimum") {
        let bound = schema_f64(ex_min_v, "schema `exclusiveMinimum` must be numeric")?;
        if num <= bound {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("value {num} must be strictly greater than {bound}"),
            });
        }
    }
    if let Some(ex_max_v) = schema.get("exclusiveMaximum") {
        let bound = schema_f64(ex_max_v, "schema `exclusiveMaximum` must be numeric")?;
        if num >= bound {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("value {num} must be strictly less than {bound}"),
            });
        }
    }
    Ok(())
}

fn validate_string_constraints(
    schema: &BTreeMap<String, WireJsonValue>,
    text: &str,
    pointer: &str,
) -> Result<(), ScenarioError> {
    let char_count = text.chars().count() as u64;
    if let Some(min_len_v) = schema.get("minLength") {
        let min_len = schema_u64(min_len_v, "schema `minLength` must be an unsigned integer")?;
        if char_count < min_len {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("string length {char_count} is below `minLength` {min_len}"),
            });
        }
    }
    if let Some(max_len_v) = schema.get("maxLength") {
        let max_len = schema_u64(max_len_v, "schema `maxLength` must be an unsigned integer")?;
        if char_count > max_len {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("string length {char_count} exceeds `maxLength` {max_len}"),
            });
        }
    }
    if let Some(pat_v) = schema.get("pattern") {
        let pat = schema_str(pat_v, "schema `pattern` must be a string")?;
        if !matches_declared_schema_pattern(pat, text)? {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("string `{text}` does not match schema pattern `{pat}`"),
            });
        }
    }
    Ok(())
}

fn matches_declared_schema_pattern(pattern: &str, text: &str) -> Result<bool, ScenarioError> {
    match pattern {
        r"[\r\n]" => Ok(text.contains('\r') || text.contains('\n')),
        r"[\r\n]|\.\." => Ok(text.contains('\r') || text.contains('\n') || text.contains("..")),
        r"^[0-9a-f]{64}$" => Ok(text.len() == 64
            && text
                .bytes()
                .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))),
        r"^[a-z0-9][a-z0-9-]{1,63}$" => Ok(matches_ascii_slug(text, 2, 64)),
        r"^[a-z0-9][a-z0-9-]{2,63}$" => Ok(matches_ascii_slug(text, 3, 64)),
        r"^data/[a-z0-9][a-z0-9._/-]{2,120}\.json$" => Ok(matches_manifest_rel_path(text)),
        r"^/(exogenous_factors|engine1_daa|engine2_miners|engine3_pool_governance|engine4_fee_thermostat|engine5_liquidity_cascade)(/[a-z0-9_]+)+$" => {
            Ok(matches_sobol_pointer_pattern(text))
        }
        other => Err(ScenarioError::InvalidSchemaDocument {
            detail: format!("unrecognized regex pattern `{other}` in scenario.schema.json"),
        }),
    }
}

fn matches_ascii_slug(text: &str, min_bytes: usize, max_bytes: usize) -> bool {
    let bytes = text.as_bytes();
    if bytes.len() < min_bytes || bytes.len() > max_bytes {
        return false;
    }
    let first = bytes[0];
    if !(first.is_ascii_lowercase() || first.is_ascii_digit()) {
        return false;
    }
    bytes[1..]
        .iter()
        .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'-')
}

fn matches_manifest_rel_path(text: &str) -> bool {
    let Some(rest) = text.strip_prefix("data/") else {
        return false;
    };
    let Some(stem) = rest.strip_suffix(".json") else {
        return false;
    };
    let bytes = stem.as_bytes();
    if bytes.len() < 3 || bytes.len() > 121 {
        return false;
    }
    let first = bytes[0];
    if !(first.is_ascii_lowercase() || first.is_ascii_digit()) {
        return false;
    }
    bytes[1..].iter().all(|b| {
        b.is_ascii_lowercase() || b.is_ascii_digit() || matches!(*b, b'.' | b'_' | b'/' | b'-')
    })
}

fn matches_sobol_pointer_pattern(text: &str) -> bool {
    let Some(rest) = text.strip_prefix('/') else {
        return false;
    };
    let mut parts = rest.split('/');
    let Some(section) = parts.next() else {
        return false;
    };
    if !matches!(
        section,
        "exogenous_factors"
            | "engine1_daa"
            | "engine2_miners"
            | "engine3_pool_governance"
            | "engine4_fee_thermostat"
            | "engine5_liquidity_cascade"
    ) {
        return false;
    }
    let tail: Vec<&str> = parts.collect();
    !tail.is_empty()
        && tail.iter().all(|seg| {
            !seg.is_empty()
                && seg
                    .bytes()
                    .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'_')
        })
}

fn validate_array_constraints(
    schema: &BTreeMap<String, WireJsonValue>,
    defs: &BTreeMap<String, WireJsonValue>,
    items: &[WireJsonValue],
    pointer: &str,
) -> Result<(), ScenarioError> {
    let len = items.len() as u64;
    if let Some(min_v) = schema.get("minItems") {
        let min_items = schema_u64(min_v, "schema `minItems` must be an unsigned integer")?;
        if len < min_items {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("array length {len} is below `minItems` {min_items}"),
            });
        }
    }
    if let Some(max_v) = schema.get("maxItems") {
        let max_items = schema_u64(max_v, "schema `maxItems` must be an unsigned integer")?;
        if len > max_items {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!("array length {len} exceeds `maxItems` {max_items}"),
            });
        }
    }
    if let Some(item_schema_v) = schema.get("items") {
        let item_schema = schema_obj(item_schema_v, "schema `items` must be an object")?;
        for (idx, item) in items.iter().enumerate() {
            let child_ptr = format!("{pointer}/{idx}");
            validate_node(item_schema, defs, item, &child_ptr)?;
        }
    }
    if let Some(contains_v) = schema.get("contains") {
        let contains_schema = schema_obj(contains_v, "schema `contains` must be an object")?;
        let mut matched = false;
        for (idx, item) in items.iter().enumerate() {
            let child_ptr = format!("{pointer}/{idx}");
            if validate_node(contains_schema, defs, item, &child_ptr).is_ok() {
                matched = true;
                break;
            }
        }
        if !matched {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: String::from("no array element satisfied `contains` constraint"),
            });
        }
    }
    Ok(())
}

fn validate_object_constraints(
    schema: &BTreeMap<String, WireJsonValue>,
    defs: &BTreeMap<String, WireJsonValue>,
    obj: &BTreeMap<String, WireJsonValue>,
    pointer: &str,
) -> Result<(), ScenarioError> {
    if let Some(min_props_v) = schema.get("minProperties") {
        let min_props = schema_u64(
            min_props_v,
            "schema `minProperties` must be an unsigned integer",
        )?;
        if (obj.len() as u64) < min_props {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from(pointer),
                detail: format!(
                    "object property count {} is below `minProperties` {min_props}",
                    obj.len()
                ),
            });
        }
    }
    if let Some(req_v) = schema.get("required") {
        for key_val in schema_arr(req_v, "schema `required` must be an array")? {
            let key = schema_str(key_val, "schema `required` entry must be a string")?;
            if !obj.contains_key(key) {
                return Err(ScenarioError::SchemaViolation {
                    pointer: String::from(pointer),
                    detail: format!("missing required property `{key}`"),
                });
            }
        }
    }
    if let Some(prop_names_v) = schema.get("propertyNames") {
        let prop_names_schema =
            schema_obj(prop_names_v, "schema `propertyNames` must be an object")?;
        for key in obj.keys() {
            let key_wire = WireJsonValue::String(key.clone());
            let child_ptr = format!("{pointer}/{}", escape_pointer_token(key));
            validate_node(prop_names_schema, defs, &key_wire, &child_ptr)?;
        }
    }

    let props_map = match schema.get("properties") {
        Some(v) => Some(schema_obj(v, "schema `properties` must be an object")?),
        None => None,
    };

    for (key, val) in obj {
        let child_ptr = format!("{pointer}/{}", escape_pointer_token(key));
        if let Some(props) = props_map
            && let Some(prop_schema_v) = props.get(key)
        {
            let prop_schema = schema_obj(prop_schema_v, "property subschema must be an object")?;
            validate_node(prop_schema, defs, val, &child_ptr)?;
        } else if let Some(add_v) = schema.get("additionalProperties") {
            match add_v {
                WireJsonValue::Bool(false) => {
                    return Err(ScenarioError::SchemaViolation {
                        pointer: child_ptr,
                        detail: format!("undeclared additional property `{key}` is forbidden"),
                    });
                }
                WireJsonValue::Bool(true) => {}
                WireJsonValue::Object(add_schema) => {
                    validate_node(add_schema, defs, val, &child_ptr)?;
                }
                _ => {
                    return Err(ScenarioError::InvalidSchemaDocument {
                        detail: String::from(
                            "schema `additionalProperties` must be boolean or object",
                        ),
                    });
                }
            }
        }
    }

    Ok(())
}

#[cfg(test)]
mod tests {
    use super::{
        ScenarioSchemaContract, matches_ascii_slug, matches_declared_schema_pattern,
        matches_manifest_rel_path, matches_sobol_pointer_pattern, mutate_wire_number_pointer,
        parse_rfc6901_pointer, validate_safe_rel_json_path, wire_values_schema_equal,
    };
    use crate::scenario::ScenarioError;
    use crate::wire_json::{WireJsonValue, parse_wire_json};

    #[test]
    fn validate_safe_rel_json_path_rejects_every_unsafe_condition() {
        assert_eq!(validate_safe_rel_json_path("a/b.json"), Ok(()));
        assert_eq!(validate_safe_rel_json_path("a/b.JSON"), Ok(()));
        assert_eq!(validate_safe_rel_json_path("scenario.json"), Ok(()));

        for bad in [
            "",
            "/a/b.json",
            "a/b\\c.json",
            "a/b\rc.json",
            "a/b\nc.json",
            "a/b.txt",
            "a//b.json",
            "a/./b.json",
            "a/../b.json",
        ] {
            assert!(
                matches!(
                    validate_safe_rel_json_path(bad),
                    Err(ScenarioError::UnsafeRelativePath { .. })
                ),
                "expected UnsafeRelativePath for {bad:?}"
            );
        }
    }

    #[test]
    fn parse_rfc6901_pointer_handles_escapes_and_rejects_invalid_tokens() {
        assert_eq!(
            parse_rfc6901_pointer("d1", "/a~0b/c~1d"),
            Ok(vec![String::from("a~b"), String::from("c/d")])
        );

        for bad in ["a/b", "/a\rb", "/a\nb", "/a//b", "/a~2b", "/a~"] {
            assert!(
                matches!(
                    parse_rfc6901_pointer("d1", bad),
                    Err(ScenarioError::InvalidSobolTargetPointer { .. })
                ),
                "expected InvalidSobolTargetPointer for {bad:?}"
            );
        }

        let schema_bytes = br#"{
          "$id": "urn:powsec-models:schema:scenario:2",
          "type": "object",
          "properties": {
            "exogenous_factors": {
              "type": "object",
              "properties": {
                "a~b": {
                  "type": "object",
                  "properties": { "c/d": { "type": "number" } }
                }
              }
            }
          }
        }"#;
        let contract = ScenarioSchemaContract::from_json_bytes(schema_bytes, 16).unwrap();
        let mut instance =
            parse_wire_json(r#"{"exogenous_factors":{"a~b":{"c/d":1.5}}}"#, 16).unwrap();
        let resolved = contract
            .resolve_number_pointer("d1", "/exogenous_factors/a~0b/c~1d", &instance)
            .unwrap();
        assert!((resolved - 1.5).abs() < f64::EPSILON);
        mutate_wire_number_pointer("d1", "/exogenous_factors/a~0b/c~1d", &mut instance, 2.5)
            .unwrap();
        let updated = contract
            .resolve_number_pointer("d1", "/exogenous_factors/a~0b/c~1d", &instance)
            .unwrap();
        assert!((updated - 2.5).abs() < f64::EPSILON);
    }

    #[test]
    fn validate_instance_type_and_wire_equality_cover_big_int_and_numeric_equivalence() {
        let schema_bytes = br#"{
          "$id": "urn:powsec-models:schema:scenario:2",
          "type": "object",
          "properties": {
            "big_int": { "type": "integer" },
            "const_num": { "const": 1.0 },
            "enum_num": { "enum": [1.0, 2.5] }
          }
        }"#;
        let contract = ScenarioSchemaContract::from_json_bytes(schema_bytes, 16).unwrap();

        let valid = parse_wire_json(
            r#"{"big_int":18446744073709551616,"const_num":1,"enum_num":1}"#,
            16,
        )
        .unwrap();
        assert_eq!(contract.validate_scenario_wire(&valid), Ok(()));

        let frac_int = parse_wire_json(r#"{"big_int":2016.0}"#, 16).unwrap();
        assert!(matches!(
            contract.validate_scenario_wire(&frac_int),
            Err(ScenarioError::SchemaViolation { .. })
        ));

        let bad_const = parse_wire_json(r#"{"const_num":2}"#, 16).unwrap();
        assert!(matches!(
            contract.validate_scenario_wire(&bad_const),
            Err(ScenarioError::SchemaViolation { .. })
        ));

        let bad_enum = parse_wire_json(r#"{"enum_num":2}"#, 16).unwrap();
        assert!(matches!(
            contract.validate_scenario_wire(&bad_enum),
            Err(ScenarioError::SchemaViolation { .. })
        ));

        let one_int = parse_wire_json("1", 4).unwrap();
        let one_float = parse_wire_json("1.0", 4).unwrap();
        let two_int = parse_wire_json("2", 4).unwrap();
        let str_a = WireJsonValue::String(String::from("a"));
        let str_b = WireJsonValue::String(String::from("b"));
        assert!(wire_values_schema_equal(&one_int, &one_float));
        assert!(!wire_values_schema_equal(&one_int, &two_int));
        assert!(wire_values_schema_equal(&str_a, &str_a));
        assert!(!wire_values_schema_equal(&str_a, &str_b));
        assert!(!wire_values_schema_equal(&one_int, &str_a));
    }

    #[test]
    fn pattern_matchers_cover_every_branch_and_boundary() {
        assert_eq!(matches_declared_schema_pattern(r"[\r\n]", "a\rb"), Ok(true));
        assert_eq!(matches_declared_schema_pattern(r"[\r\n]", "a\nb"), Ok(true));
        assert_eq!(matches_declared_schema_pattern(r"[\r\n]", "ab"), Ok(false));

        assert_eq!(
            matches_declared_schema_pattern(r"[\r\n]|\.\.", "a\rb"),
            Ok(true)
        );
        assert_eq!(
            matches_declared_schema_pattern(r"[\r\n]|\.\.", "a\nb"),
            Ok(true)
        );
        assert_eq!(
            matches_declared_schema_pattern(r"[\r\n]|\.\.", "a..b"),
            Ok(true)
        );
        assert_eq!(
            matches_declared_schema_pattern(r"[\r\n]|\.\.", "ab"),
            Ok(false)
        );

        assert_eq!(
            matches_declared_schema_pattern(r"^[0-9a-f]{64}$", "0"),
            Ok(false)
        );
        assert_eq!(
            matches_declared_schema_pattern(r"^[0-9a-f]{64}$", &"0".repeat(63)),
            Ok(false)
        );
        assert_eq!(
            matches_declared_schema_pattern(r"^[0-9a-f]{64}$", &format!("{}g", "0".repeat(63))),
            Ok(false)
        );
        assert_eq!(
            matches_declared_schema_pattern(r"^[0-9a-f]{64}$", &format!("{}A", "0".repeat(63))),
            Ok(false)
        );
        assert_eq!(
            matches_declared_schema_pattern(r"^[0-9a-f]{64}$", &"0123456789abcdef".repeat(4)),
            Ok(true)
        );

        assert!(!matches_ascii_slug("", 2, 64));
        assert!(!matches_ascii_slug("a", 2, 64));
        assert!(matches_ascii_slug("ab", 2, 64));
        assert!(!matches_ascii_slug("ab", 3, 64));
        assert!(matches_ascii_slug("abc", 3, 64));
        assert!(matches_ascii_slug("a0-b9", 2, 64));
        assert!(matches_ascii_slug(&"a".repeat(64), 2, 64));
        assert!(!matches_ascii_slug(&"a".repeat(65), 2, 64));
        assert!(!matches_ascii_slug(&"a".repeat(66), 2, 64));
        assert!(!matches_ascii_slug("-a", 2, 64));
        assert!(!matches_ascii_slug("a_b", 2, 64));

        assert!(!matches_manifest_rel_path("other/abc.json"));
        assert!(!matches_manifest_rel_path("data/abc.txt"));
        assert!(!matches_manifest_rel_path("data/a.json"));
        assert!(!matches_manifest_rel_path("data/ab.json"));
        assert!(matches_manifest_rel_path("data/abc.json"));
        assert!(matches_manifest_rel_path("data/a0._/-b.json"));
        assert!(matches_manifest_rel_path(&format!(
            "data/{}.json",
            "a".repeat(121)
        )));
        assert!(!matches_manifest_rel_path(&format!(
            "data/{}.json",
            "a".repeat(122)
        )));
        assert!(!matches_manifest_rel_path(&format!(
            "data/{}.json",
            "a".repeat(123)
        )));
        assert!(!matches_manifest_rel_path("data/-bc.json"));
        assert!(!matches_manifest_rel_path("data/ab$c.json"));

        assert!(!matches_sobol_pointer_pattern("exogenous_factors/a"));
        assert!(!matches_sobol_pointer_pattern("/unknown/a"));
        assert!(!matches_sobol_pointer_pattern("/exogenous_factors"));
        assert!(!matches_sobol_pointer_pattern("/exogenous_factors/"));
        assert!(!matches_sobol_pointer_pattern("/exogenous_factors//a"));
        assert!(!matches_sobol_pointer_pattern("/exogenous_factors/BAD"));
        assert!(matches_sobol_pointer_pattern("/engine1_daa/sub_0/x"));
    }

    #[test]
    fn array_and_object_constraints_cover_boundaries_and_additional_properties_true() {
        let schema_bytes = br#"{
          "$id": "urn:powsec-models:schema:scenario:2",
          "type": "object",
          "properties": {
            "arr": {
              "type": "array",
              "minItems": 1,
              "maxItems": 2,
              "items": { "type": "integer" }
            },
            "obj": {
              "type": "object",
              "minProperties": 2,
              "additionalProperties": true,
              "properties": { "a": { "type": "number" } }
            }
          }
        }"#;
        let contract = ScenarioSchemaContract::from_json_bytes(schema_bytes, 16).unwrap();

        let valid =
            parse_wire_json(r#"{"arr":[1,2],"obj":{"a":1.0,"extra":"allowed"}}"#, 16).unwrap();
        assert_eq!(contract.validate_scenario_wire(&valid), Ok(()));

        let arr_min_ok = parse_wire_json(r#"{"arr":[1]}"#, 16).unwrap();
        assert_eq!(contract.validate_scenario_wire(&arr_min_ok), Ok(()));

        for bad in [
            r#"{"arr":[]}"#,
            r#"{"arr":[1,2,3]}"#,
            r#"{"obj":{}}"#,
            r#"{"obj":{"a":1.0}}"#,
        ] {
            let wire = parse_wire_json(bad, 16).unwrap();
            assert!(
                matches!(
                    contract.validate_scenario_wire(&wire),
                    Err(ScenarioError::SchemaViolation { .. })
                ),
                "expected SchemaViolation for {bad}"
            );
        }
    }
}
