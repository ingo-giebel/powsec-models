//! Strict RFC 8259 UTF-8 wire-JSON parser enforcing duplicate-key and exact-integer rules.
//!
//! Gate `M2.1` (`SCENARIO-CONTRACT.md` §1.1) requires wire-level JSON parsing that:
//! 1. Rejects non-UTF-8 byte streams and trailing tokens,
//! 2. Rejects duplicate object member names at every nesting depth instead of overwriting them,
//! 3. Distinguishes integer tokens (`2016`) from floating-point or exponent tokens (`2016.0`,
//!    `2.016e3`) so integer schema fields deterministically reject fractional tokens, and
//! 4. Enforces finite IEEE-754 `f64` bounds on all numeric values.

use core::fmt;
use std::collections::BTreeMap;

/// Wire-level JSON parsing and type-extraction errors (`SCENARIO-CONTRACT.md` §1.1).
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum WireJsonError {
    /// Maximum nesting depth supplied by the caller must be at least `1`.
    ZeroMaxDepth,
    /// Input bytes are not valid UTF-8.
    InvalidUtf8,
    /// Parser encountered unexpected end of input.
    UnexpectedEof,
    /// Parser encountered an unexpected byte at `offset`.
    UnexpectedByte {
        /// Zero-based byte offset in the input stream.
        offset: usize,
    },
    /// Additional non-whitespace bytes appeared after the root JSON value.
    TrailingBytes {
        /// Zero-based byte offset of the first trailing token.
        offset: usize,
    },
    /// Nesting depth of arrays/objects exceeded the caller-configured `max_depth`.
    MaxDepthExceeded {
        /// Zero-based byte offset where the depth limit was exceeded.
        offset: usize,
    },
    /// An object contained the same decoded member name more than once.
    DuplicateObjectKey {
        /// Decoded object member name that appeared twice in the same object.
        key: String,
    },
    /// A JSON string contained an unescaped control character, invalid escape, or lone surrogate.
    InvalidStringEscape {
        /// Zero-based byte offset where string decoding failed.
        offset: usize,
    },
    /// A JSON number violated RFC 8259 syntax or overflowed finite IEEE-754 `f64` bounds.
    InvalidNumber {
        /// Zero-based byte offset of the malformed or non-finite numeric token.
        offset: usize,
    },
    /// Accessor expected a different JSON value kind (`object`, `array`, `string`, `boolean`, etc.).
    UnexpectedType {
        /// Expected JSON type description.
        expected: &'static str,
        /// Actual JSON type encountered.
        actual: &'static str,
    },
    /// An integer field received a fractional or scientific-notation float token such as `2016.0`.
    FractionalTokenForInteger,
    /// An exact integer token lay outside the target Rust integer domain (`u32`, `u64`, `i64`).
    IntegerOutOfRange,
}

impl fmt::Display for WireJsonError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::ZeroMaxDepth => {
                f.write_str("Caller-supplied JSON maximum nesting depth must be at least 1.")
            }
            Self::InvalidUtf8 => f.write_str("JSON wire input is not valid UTF-8."),
            Self::UnexpectedEof => f.write_str("Unexpected end of JSON input."),
            Self::UnexpectedByte { offset } => {
                write!(f, "Unexpected byte in JSON input at byte offset {offset}.")
            }
            Self::TrailingBytes { offset } => {
                write!(
                    f,
                    "Unexpected trailing bytes after root JSON value at byte offset {offset}."
                )
            }
            Self::MaxDepthExceeded { offset } => {
                write!(
                    f,
                    "JSON nesting depth exceeded configured limit at byte offset {offset}."
                )
            }
            Self::DuplicateObjectKey { key } => {
                write!(f, "Duplicate JSON object member name `{key}` is forbidden.")
            }
            Self::InvalidStringEscape { offset } => {
                write!(
                    f,
                    "Invalid JSON string character or escape sequence at byte offset {offset}."
                )
            }
            Self::InvalidNumber { offset } => {
                write!(
                    f,
                    "Invalid or non-finite JSON number token at byte offset {offset}."
                )
            }
            Self::UnexpectedType { expected, actual } => {
                write!(f, "Expected JSON {expected}, found {actual}.")
            }
            Self::FractionalTokenForInteger => f.write_str(
                "Fractional or exponent float token is forbidden on an exact integer field.",
            ),
            Self::IntegerOutOfRange => {
                f.write_str("Exact integer token lies outside the target integer range.")
            }
        }
    }
}

impl std::error::Error for WireJsonError {}

/// Numeric token preserving wire-level distinction between integer and float/exponent syntax.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum WireJsonNumber {
    /// Non-negative integer literal without decimal point or exponent (`0`, `2016`).
    UnsignedInt(u64),
    /// Negative integer literal without decimal point or exponent (`-5`).
    SignedInt(i64),
    /// Floating-point or scientific-notation literal (or integer exceeding `u64`/`i64` width),
    /// guaranteed finite in IEEE-754 `f64`.
    Float {
        /// Parsed finite IEEE-754 `f64` value.
        value: f64,
        /// True when the wire token carried `.`, `e`, or `E` (rejecting exact-integer extraction).
        has_fraction_or_exponent: bool,
    },
}

/// Parsed RFC 8259 JSON value with duplicate-free `BTreeMap` objects and exact number tokens.
#[derive(Debug, Clone, PartialEq)]
pub enum WireJsonValue {
    /// JSON `null`.
    Null,
    /// JSON `true` or `false`.
    Bool(bool),
    /// JSON numeric literal.
    Number(WireJsonNumber),
    /// Decoded UTF-8 JSON string.
    String(String),
    /// Ordered JSON array.
    Array(Vec<WireJsonValue>),
    /// Duplicate-checked JSON object keyed by decoded member name.
    Object(BTreeMap<String, WireJsonValue>),
}

impl WireJsonValue {
    /// Returns the static JSON type name of this value.
    #[must_use]
    pub const fn kind_name(&self) -> &'static str {
        match self {
            Self::Null => "null",
            Self::Bool(_) => "boolean",
            Self::Number(_) => "number",
            Self::String(_) => "string",
            Self::Array(_) => "array",
            Self::Object(_) => "object",
        }
    }

    /// Returns `true` when this value is `WireJsonValue::Null`.
    #[must_use]
    pub const fn is_null(&self) -> bool {
        matches!(self, Self::Null)
    }

    /// Borrows this value as a JSON object map.
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::UnexpectedType` when `self` is not a JSON object.
    pub const fn as_object(&self) -> Result<&BTreeMap<String, WireJsonValue>, WireJsonError> {
        match self {
            Self::Object(map) => Ok(map),
            other => Err(WireJsonError::UnexpectedType {
                expected: "object",
                actual: other.kind_name(),
            }),
        }
    }

    /// Borrows this value as a JSON array slice.
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::UnexpectedType` when `self` is not a JSON array.
    pub fn as_array(&self) -> Result<&[WireJsonValue], WireJsonError> {
        match self {
            Self::Array(items) => Ok(items.as_slice()),
            other => Err(WireJsonError::UnexpectedType {
                expected: "array",
                actual: other.kind_name(),
            }),
        }
    }

    /// Borrows this value as a UTF-8 string slice.
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::UnexpectedType` when `self` is not a JSON string.
    pub fn as_str(&self) -> Result<&str, WireJsonError> {
        match self {
            Self::String(text) => Ok(text.as_str()),
            other => Err(WireJsonError::UnexpectedType {
                expected: "string",
                actual: other.kind_name(),
            }),
        }
    }

    /// Extracts a boolean value.
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::UnexpectedType` when `self` is not a JSON boolean.
    pub const fn as_bool(&self) -> Result<bool, WireJsonError> {
        match self {
            Self::Bool(flag) => Ok(*flag),
            other => Err(WireJsonError::UnexpectedType {
                expected: "boolean",
                actual: other.kind_name(),
            }),
        }
    }

    /// Extracts an exact `u64` from an integer token, rejecting fractional float tokens (`2016.0`).
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::UnexpectedType` if not a number,
    /// `WireJsonError::FractionalTokenForInteger` if the token contained `.` or an exponent, or
    /// `WireJsonError::IntegerOutOfRange` if negative or larger than `u64::MAX`.
    pub const fn as_u64_exact(&self) -> Result<u64, WireJsonError> {
        match self {
            Self::Number(WireJsonNumber::UnsignedInt(v)) => Ok(*v),
            Self::Number(WireJsonNumber::SignedInt(_)) => Err(WireJsonError::IntegerOutOfRange),
            Self::Number(WireJsonNumber::Float {
                has_fraction_or_exponent: true,
                ..
            }) => Err(WireJsonError::FractionalTokenForInteger),
            Self::Number(WireJsonNumber::Float {
                has_fraction_or_exponent: false,
                ..
            }) => Err(WireJsonError::IntegerOutOfRange),
            other => Err(WireJsonError::UnexpectedType {
                expected: "integer",
                actual: other.kind_name(),
            }),
        }
    }

    /// Extracts an exact `u32` from an integer token, rejecting fractional float tokens (`2016.0`).
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::UnexpectedType`, `WireJsonError::FractionalTokenForInteger`, or
    /// `WireJsonError::IntegerOutOfRange`.
    pub fn as_u32_exact(&self) -> Result<u32, WireJsonError> {
        let raw = self.as_u64_exact()?;
        u32::try_from(raw).map_err(|_| WireJsonError::IntegerOutOfRange)
    }

    /// Extracts an exact `i64` from an integer token, rejecting fractional float tokens (`-5.0`).
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::UnexpectedType`, `WireJsonError::FractionalTokenForInteger`, or
    /// `WireJsonError::IntegerOutOfRange`.
    pub fn as_i64_exact(&self) -> Result<i64, WireJsonError> {
        match self {
            Self::Number(WireJsonNumber::UnsignedInt(v)) => {
                i64::try_from(*v).map_err(|_| WireJsonError::IntegerOutOfRange)
            }
            Self::Number(WireJsonNumber::SignedInt(v)) => Ok(*v),
            Self::Number(WireJsonNumber::Float {
                has_fraction_or_exponent: true,
                ..
            }) => Err(WireJsonError::FractionalTokenForInteger),
            Self::Number(WireJsonNumber::Float {
                has_fraction_or_exponent: false,
                ..
            }) => Err(WireJsonError::IntegerOutOfRange),
            other => Err(WireJsonError::UnexpectedType {
                expected: "integer",
                actual: other.kind_name(),
            }),
        }
    }

    /// Extracts any finite JSON number as IEEE-754 `f64`.
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::UnexpectedType` when `self` is not a JSON number.
    #[allow(clippy::cast_precision_loss)]
    pub const fn as_f64_finite(&self) -> Result<f64, WireJsonError> {
        match self {
            Self::Number(WireJsonNumber::UnsignedInt(v)) => Ok(*v as f64),
            Self::Number(WireJsonNumber::SignedInt(v)) => Ok(*v as f64),
            Self::Number(WireJsonNumber::Float { value, .. }) => Ok(*value),
            other => Err(WireJsonError::UnexpectedType {
                expected: "number",
                actual: other.kind_name(),
            }),
        }
    }

    /// Constructs a finite IEEE-754 `f64` JSON number, canonicalizing `-0.0` to `+0.0`.
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::InvalidNumber` if `value` is `NaN` or infinite.
    pub const fn float_finite(value: f64) -> Result<Self, WireJsonError> {
        if !value.is_finite() {
            return Err(WireJsonError::InvalidNumber { offset: 0 });
        }
        let canonical = if value == 0.0 { 0.0 } else { value };
        Ok(Self::Number(WireJsonNumber::Float {
            value: canonical,
            has_fraction_or_exponent: true,
        }))
    }

    /// Formats this JSON value as deterministic two-space-indented RFC 8259 UTF-8 JSON with a
    /// trailing newline, preserving lexicographic `BTreeMap` key ordering.
    ///
    /// # Errors
    ///
    /// Returns `WireJsonError::InvalidNumber` if any nested `Float` value is non-finite.
    pub fn to_pretty_json(&self) -> Result<String, WireJsonError> {
        let mut out = String::new();
        write_pretty_value(self, 0, &mut out)?;
        out.push('\n');
        Ok(out)
    }
}

fn write_json_escaped_str(raw: &str, out: &mut String) {
    use core::fmt::Write as _;
    out.push('"');
    for ch in raw.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\u{0008}' => out.push_str("\\b"),
            '\u{000C}' => out.push_str("\\f"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                let _ = write!(out, "\\u{:04x}", c as u32);
            }
            c => out.push(c),
        }
    }
    out.push('"');
}

fn write_pretty_value(
    value: &WireJsonValue,
    indent: usize,
    out: &mut String,
) -> Result<(), WireJsonError> {
    use core::fmt::Write as _;
    match value {
        WireJsonValue::Null => out.push_str("null"),
        WireJsonValue::Bool(flag) => out.push_str(if *flag { "true" } else { "false" }),
        WireJsonValue::Number(num) => match num {
            WireJsonNumber::UnsignedInt(v) => {
                let _ = write!(out, "{v}");
            }
            WireJsonNumber::SignedInt(v) => {
                let _ = write!(out, "{v}");
            }
            WireJsonNumber::Float { value, .. } => {
                if !value.is_finite() {
                    return Err(WireJsonError::InvalidNumber { offset: 0 });
                }
                let canonical = if *value == 0.0 { 0.0 } else { *value };
                let rendered = format!("{canonical}");
                out.push_str(&rendered);
                if !rendered.contains('.') && !rendered.contains('e') && !rendered.contains('E') {
                    out.push_str(".0");
                }
            }
        },
        WireJsonValue::String(s) => write_json_escaped_str(s, out),
        WireJsonValue::Array(items) => {
            if items.is_empty() {
                out.push_str("[]");
            } else {
                out.push_str("[\n");
                let child_indent = indent.saturating_add(2);
                for (idx, item) in items.iter().enumerate() {
                    for _ in 0..child_indent {
                        out.push(' ');
                    }
                    write_pretty_value(item, child_indent, out)?;
                    if idx + 1 < items.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                for _ in 0..indent {
                    out.push(' ');
                }
                out.push(']');
            }
        }
        WireJsonValue::Object(map) => {
            if map.is_empty() {
                out.push_str("{}");
            } else {
                out.push_str("{\n");
                let child_indent = indent.saturating_add(2);
                let total = map.len();
                for (idx, (key, val)) in map.iter().enumerate() {
                    for _ in 0..child_indent {
                        out.push(' ');
                    }
                    write_json_escaped_str(key, out);
                    out.push_str(": ");
                    write_pretty_value(val, child_indent, out)?;
                    if idx + 1 < total {
                        out.push(',');
                    }
                    out.push('\n');
                }
                for _ in 0..indent {
                    out.push(' ');
                }
                out.push('}');
            }
        }
    }
    Ok(())
}

/// Parses a raw byte slice as UTF-8 RFC 8259 JSON with duplicate-key rejection.
///
/// # Errors
///
/// Returns `WireJsonError::InvalidUtf8` if `bytes` is not valid UTF-8, or any syntax, depth,
/// duplicate-key, or non-finite-number `WireJsonError` returned by [`parse_wire_json`].
pub fn parse_wire_json_bytes(
    bytes: &[u8],
    max_depth: usize,
) -> Result<WireJsonValue, WireJsonError> {
    let text = core::str::from_utf8(bytes).map_err(|_| WireJsonError::InvalidUtf8)?;
    parse_wire_json(text, max_depth)
}

/// Parses a UTF-8 string as RFC 8259 JSON with duplicate-key rejection and `max_depth` protection.
///
/// # Errors
///
/// Returns `WireJsonError` when `max_depth == 0`, when `input` violates RFC 8259 syntax, contains
/// trailing non-whitespace bytes, exceeds `max_depth`, repeats any object member name, or contains
/// a numeric token that overflows finite IEEE-754 `f64`.
pub fn parse_wire_json(input: &str, max_depth: usize) -> Result<WireJsonValue, WireJsonError> {
    if max_depth == 0 {
        return Err(WireJsonError::ZeroMaxDepth);
    }
    let mut parser = Parser {
        input,
        bytes: input.as_bytes(),
        pos: 0,
        max_depth,
    };
    parser.skip_ws();
    let root = parser.parse_value(1)?;
    parser.skip_ws();
    if parser.pos != parser.bytes.len() {
        return Err(WireJsonError::TrailingBytes { offset: parser.pos });
    }
    Ok(root)
}

struct Parser<'a> {
    input: &'a str,
    bytes: &'a [u8],
    pos: usize,
    max_depth: usize,
}

impl Parser<'_> {
    fn skip_ws(&mut self) {
        while let Some(&b) = self.bytes.get(self.pos) {
            if matches!(b, b' ' | b'\t' | b'\n' | b'\r') {
                self.pos = self.pos.saturating_add(1);
            } else {
                break;
            }
        }
    }

    fn peek(&self) -> Option<u8> {
        self.bytes.get(self.pos).copied()
    }

    fn parse_value(&mut self, depth: usize) -> Result<WireJsonValue, WireJsonError> {
        let Some(first) = self.peek() else {
            return Err(WireJsonError::UnexpectedEof);
        };
        match first {
            b'n' => self.parse_literal(b"null", WireJsonValue::Null),
            b't' => self.parse_literal(b"true", WireJsonValue::Bool(true)),
            b'f' => self.parse_literal(b"false", WireJsonValue::Bool(false)),
            b'"' => self.parse_string().map(WireJsonValue::String),
            b'[' => self.parse_array(depth),
            b'{' => self.parse_object(depth),
            b'-' | b'0'..=b'9' => self.parse_number().map(WireJsonValue::Number),
            _ => Err(WireJsonError::UnexpectedByte { offset: self.pos }),
        }
    }

    fn parse_literal(
        &mut self,
        expected: &[u8],
        value: WireJsonValue,
    ) -> Result<WireJsonValue, WireJsonError> {
        let end = self.pos.saturating_add(expected.len());
        let Some(slice) = self.bytes.get(self.pos..end) else {
            return Err(WireJsonError::UnexpectedEof);
        };
        if slice == expected {
            self.pos = end;
            Ok(value)
        } else {
            Err(WireJsonError::UnexpectedByte { offset: self.pos })
        }
    }

    fn parse_array(&mut self, depth: usize) -> Result<WireJsonValue, WireJsonError> {
        if depth > self.max_depth {
            return Err(WireJsonError::MaxDepthExceeded { offset: self.pos });
        }
        self.pos = self.pos.saturating_add(1); // consume '['
        self.skip_ws();
        let mut items = Vec::new();
        if self.peek() == Some(b']') {
            self.pos = self.pos.saturating_add(1);
            return Ok(WireJsonValue::Array(items));
        }
        loop {
            let next_depth = depth.saturating_add(1);
            items.push(self.parse_value(next_depth)?);
            self.skip_ws();
            match self.peek() {
                Some(b',') => {
                    self.pos = self.pos.saturating_add(1);
                    self.skip_ws();
                }
                Some(b']') => {
                    self.pos = self.pos.saturating_add(1);
                    return Ok(WireJsonValue::Array(items));
                }
                Some(_) => return Err(WireJsonError::UnexpectedByte { offset: self.pos }),
                None => return Err(WireJsonError::UnexpectedEof),
            }
        }
    }

    fn parse_object(&mut self, depth: usize) -> Result<WireJsonValue, WireJsonError> {
        if depth > self.max_depth {
            return Err(WireJsonError::MaxDepthExceeded { offset: self.pos });
        }
        self.pos = self.pos.saturating_add(1); // consume '{'
        self.skip_ws();
        let mut map = BTreeMap::new();
        if self.peek() == Some(b'}') {
            self.pos = self.pos.saturating_add(1);
            return Ok(WireJsonValue::Object(map));
        }
        loop {
            match self.peek() {
                Some(b'"') => {}
                Some(_) => return Err(WireJsonError::UnexpectedByte { offset: self.pos }),
                None => return Err(WireJsonError::UnexpectedEof),
            }
            let key = self.parse_string()?;
            self.skip_ws();
            match self.peek() {
                Some(b':') => self.pos = self.pos.saturating_add(1),
                Some(_) => return Err(WireJsonError::UnexpectedByte { offset: self.pos }),
                None => return Err(WireJsonError::UnexpectedEof),
            }
            self.skip_ws();
            let next_depth = depth.saturating_add(1);
            let value = self.parse_value(next_depth)?;
            if map.contains_key(&key) {
                return Err(WireJsonError::DuplicateObjectKey { key });
            }
            map.insert(key, value);
            self.skip_ws();
            match self.peek() {
                Some(b',') => {
                    self.pos = self.pos.saturating_add(1);
                    self.skip_ws();
                }
                Some(b'}') => {
                    self.pos = self.pos.saturating_add(1);
                    return Ok(WireJsonValue::Object(map));
                }
                Some(_) => return Err(WireJsonError::UnexpectedByte { offset: self.pos }),
                None => return Err(WireJsonError::UnexpectedEof),
            }
        }
    }

    fn parse_hex4(&mut self, err_offset: usize) -> Result<u16, WireJsonError> {
        let end = self.pos.saturating_add(4);
        let Some(hex_bytes) = self.bytes.get(self.pos..end) else {
            return Err(WireJsonError::UnexpectedEof);
        };
        let mut acc: u16 = 0;
        for &b in hex_bytes {
            let nibble = match b {
                b'0'..=b'9' => u16::from(b - b'0'),
                b'a'..=b'f' => u16::from(b - b'a' + 10),
                b'A'..=b'F' => u16::from(b - b'A' + 10),
                _ => return Err(WireJsonError::InvalidStringEscape { offset: err_offset }),
            };
            acc = (acc << 4) + nibble;
        }
        self.pos = end;
        Ok(acc)
    }

    fn parse_string(&mut self) -> Result<String, WireJsonError> {
        self.pos = self.pos.saturating_add(1); // consume opening '"'
        let mut out = String::new();
        let mut seg_start = self.pos;

        while let Some(&b) = self.bytes.get(self.pos) {
            if b == b'"' {
                if let Some(chunk) = self.input.get(seg_start..self.pos) {
                    out.push_str(chunk);
                }
                self.pos = self.pos.saturating_add(1);
                return Ok(out);
            }
            if b < 0x20 {
                return Err(WireJsonError::InvalidStringEscape { offset: self.pos });
            }
            if b == b'\\' {
                if let Some(chunk) = self.input.get(seg_start..self.pos) {
                    out.push_str(chunk);
                }
                let esc_offset = self.pos;
                self.pos = self.pos.saturating_add(1);
                let Some(esc) = self.peek() else {
                    return Err(WireJsonError::UnexpectedEof);
                };
                self.pos = self.pos.saturating_add(1);
                match esc {
                    b'"' => out.push('"'),
                    b'\\' => out.push('\\'),
                    b'/' => out.push('/'),
                    b'b' => out.push('\u{0008}'),
                    b'f' => out.push('\u{000C}'),
                    b'n' => out.push('\n'),
                    b'r' => out.push('\r'),
                    b't' => out.push('\t'),
                    b'u' => {
                        let code = self.parse_hex4(esc_offset)?;
                        if (0xD800..=0xDBFF).contains(&code) {
                            // High surrogate requires immediately following `\uDC00`..`\uDFFF`.
                            let pair_end = self.pos.saturating_add(2);
                            if self.bytes.get(self.pos..pair_end) != Some(b"\\u") {
                                return Err(WireJsonError::InvalidStringEscape {
                                    offset: esc_offset,
                                });
                            }
                            self.pos = pair_end;
                            let low = self.parse_hex4(esc_offset)?;
                            if !(0xDC00..=0xDFFF).contains(&low) {
                                return Err(WireJsonError::InvalidStringEscape {
                                    offset: esc_offset,
                                });
                            }
                            let high_bits = (u32::from(code) - 0xD800) << 10;
                            let low_bits = u32::from(low) - 0xDC00;
                            let scalar = 0x1_0000_u32 + high_bits + low_bits;
                            let Some(ch) = char::from_u32(scalar) else {
                                return Err(WireJsonError::InvalidStringEscape {
                                    offset: esc_offset,
                                });
                            };
                            out.push(ch);
                        } else if (0xDC00..=0xDFFF).contains(&code) {
                            return Err(WireJsonError::InvalidStringEscape { offset: esc_offset });
                        } else {
                            let Some(ch) = char::from_u32(u32::from(code)) else {
                                return Err(WireJsonError::InvalidStringEscape {
                                    offset: esc_offset,
                                });
                            };
                            out.push(ch);
                        }
                    }
                    _ => return Err(WireJsonError::InvalidStringEscape { offset: esc_offset }),
                }
                seg_start = self.pos;
            } else {
                self.pos = self.pos.saturating_add(1);
            }
        }
        Err(WireJsonError::UnexpectedEof)
    }

    fn parse_number(&mut self) -> Result<WireJsonNumber, WireJsonError> {
        let start = self.pos;
        let negative = if self.peek() == Some(b'-') {
            self.pos = self.pos.saturating_add(1);
            true
        } else {
            false
        };

        match self.peek() {
            Some(b'0') => {
                self.pos = self.pos.saturating_add(1);
                if matches!(self.peek(), Some(b'0'..=b'9')) {
                    return Err(WireJsonError::InvalidNumber { offset: start });
                }
            }
            Some(b'1'..=b'9') => {
                self.pos = self.pos.saturating_add(1);
                while matches!(self.peek(), Some(b'0'..=b'9')) {
                    self.pos = self.pos.saturating_add(1);
                }
            }
            _ => return Err(WireJsonError::InvalidNumber { offset: start }),
        }

        let mut has_fraction_or_exponent = false;
        if self.peek() == Some(b'.') {
            has_fraction_or_exponent = true;
            self.pos = self.pos.saturating_add(1);
            if !matches!(self.peek(), Some(b'0'..=b'9')) {
                return Err(WireJsonError::InvalidNumber { offset: start });
            }
            while matches!(self.peek(), Some(b'0'..=b'9')) {
                self.pos = self.pos.saturating_add(1);
            }
        }

        if matches!(self.peek(), Some(b'e' | b'E')) {
            has_fraction_or_exponent = true;
            self.pos = self.pos.saturating_add(1);
            if matches!(self.peek(), Some(b'+' | b'-')) {
                self.pos = self.pos.saturating_add(1);
            }
            if !matches!(self.peek(), Some(b'0'..=b'9')) {
                return Err(WireJsonError::InvalidNumber { offset: start });
            }
            while matches!(self.peek(), Some(b'0'..=b'9')) {
                self.pos = self.pos.saturating_add(1);
            }
        }

        let Some(token) = self.input.get(start..self.pos) else {
            return Err(WireJsonError::InvalidNumber { offset: start });
        };

        if !has_fraction_or_exponent {
            if negative {
                if token == "-0" {
                    return Ok(WireJsonNumber::UnsignedInt(0));
                }
                if let Ok(v) = token.parse::<i64>() {
                    return Ok(WireJsonNumber::SignedInt(v));
                }
            } else if let Ok(v) = token.parse::<u64>() {
                return Ok(WireJsonNumber::UnsignedInt(v));
            }
        }

        let Ok(value) = token.parse::<f64>() else {
            return Err(WireJsonError::InvalidNumber { offset: start });
        };
        if !value.is_finite() {
            return Err(WireJsonError::InvalidNumber { offset: start });
        }
        Ok(WireJsonNumber::Float {
            value,
            has_fraction_or_exponent,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::{WireJsonError, WireJsonValue, parse_wire_json, parse_wire_json_bytes};

    #[test]
    fn parses_objects_escapes_surrogates_and_exact_numbers() {
        let doc = r#"{
            "epoch_blocks": 2016,
            "neg": -5,
            "neg_zero": -0,
            "ratio": 0.25,
            "sci": 1.5e-2,
            "flag": true,
            "off": false,
            "none": null,
            "text": "a\"\\\/\b\f\n\r\t\u03B1\uD83D\uDE80",
            "empty_arr": [],
            "empty_obj": {},
            "arr": [1, -2]
        }"#;
        let val = parse_wire_json(doc, 16).unwrap();
        assert_eq!(val.kind_name(), "object");
        let obj = val.as_object().unwrap();

        assert_eq!(obj["epoch_blocks"].as_u32_exact(), Ok(2016));
        assert_eq!(obj["epoch_blocks"].as_i64_exact(), Ok(2016));
        assert_eq!(obj["epoch_blocks"].as_f64_finite(), Ok(2016.0));
        assert_eq!(obj["neg"].as_i64_exact(), Ok(-5));
        assert_eq!(obj["neg"].as_f64_finite(), Ok(-5.0));
        assert_eq!(
            obj["neg"].as_u64_exact(),
            Err(WireJsonError::IntegerOutOfRange)
        );
        assert_eq!(obj["neg_zero"].as_u64_exact(), Ok(0));
        assert_eq!(obj["ratio"].as_f64_finite(), Ok(0.25));
        assert_eq!(obj["sci"].as_f64_finite(), Ok(0.015));
        assert_eq!(obj["flag"].as_bool(), Ok(true));
        assert_eq!(obj["off"].as_bool(), Ok(false));
        assert!(obj["none"].is_null());
        assert_eq!(obj["none"].kind_name(), "null");
        assert_eq!(obj["flag"].kind_name(), "boolean");
        assert_eq!(obj["text"].kind_name(), "string");
        assert_eq!(obj["arr"].kind_name(), "array");
        assert_eq!(obj["ratio"].kind_name(), "number");
        assert_eq!(obj["text"].as_str(), Ok("a\"\\/\u{0008}\u{000C}\n\r\tα🚀"));
        assert!(obj["empty_arr"].as_array().unwrap().is_empty());
        assert!(obj["empty_obj"].as_object().unwrap().is_empty());
        assert_eq!(obj["arr"].as_array().unwrap().len(), 2);
    }

    #[test]
    fn rejects_duplicate_keys_and_fractional_float_tokens_on_integer_fields() {
        let dup = r#"{"a": 1, "b": {"x": true, "x": false}}"#;
        assert_eq!(
            parse_wire_json(dup, 8),
            Err(WireJsonError::DuplicateObjectKey {
                key: String::from("x")
            })
        );

        let frac = parse_wire_json(
            r#"{"blocks": 2016.0, "exp": 2e3, "huge": 999999999999999999999}"#,
            8,
        )
        .unwrap();
        let obj = frac.as_object().unwrap();
        assert_eq!(
            obj["blocks"].as_u32_exact(),
            Err(WireJsonError::FractionalTokenForInteger)
        );
        assert_eq!(
            obj["blocks"].as_i64_exact(),
            Err(WireJsonError::FractionalTokenForInteger)
        );
        assert_eq!(
            obj["exp"].as_u64_exact(),
            Err(WireJsonError::FractionalTokenForInteger)
        );
        assert_eq!(
            obj["huge"].as_u64_exact(),
            Err(WireJsonError::IntegerOutOfRange)
        );
        assert_eq!(
            obj["huge"].as_i64_exact(),
            Err(WireJsonError::IntegerOutOfRange)
        );

        let u32_over = parse_wire_json("4294967296", 4).unwrap();
        assert_eq!(
            u32_over.as_u32_exact(),
            Err(WireJsonError::IntegerOutOfRange)
        );
        let i64_over = parse_wire_json("18446744073709551615", 4).unwrap();
        assert_eq!(
            i64_over.as_i64_exact(),
            Err(WireJsonError::IntegerOutOfRange)
        );
    }

    #[test]
    fn rejects_syntax_depth_utf8_and_type_mismatches_with_clear_display() {
        assert_eq!(parse_wire_json("{}", 0), Err(WireJsonError::ZeroMaxDepth));
        assert_eq!(
            parse_wire_json_bytes(&[0xFF, 0xFE], 4),
            Err(WireJsonError::InvalidUtf8)
        );
        assert_eq!(parse_wire_json("   ", 4), Err(WireJsonError::UnexpectedEof));
        assert_eq!(
            parse_wire_json("true false", 4),
            Err(WireJsonError::TrailingBytes { offset: 5 })
        );
        assert_eq!(
            parse_wire_json("[[1]]", 1),
            Err(WireJsonError::MaxDepthExceeded { offset: 1 })
        );
        assert_eq!(
            parse_wire_json(r#"{"a": {"b": 1}}"#, 1),
            Err(WireJsonError::MaxDepthExceeded { offset: 6 })
        );
        assert!(matches!(
            parse_wire_json("01", 4),
            Err(WireJsonError::InvalidNumber { .. })
        ));
        assert!(matches!(
            parse_wire_json("1.", 4),
            Err(WireJsonError::InvalidNumber { .. })
        ));
        assert!(matches!(
            parse_wire_json("1e+", 4),
            Err(WireJsonError::InvalidNumber { .. })
        ));
        assert!(matches!(
            parse_wire_json("-", 4),
            Err(WireJsonError::InvalidNumber { .. })
        ));
        assert!(matches!(
            parse_wire_json("1e999", 4),
            Err(WireJsonError::InvalidNumber { .. })
        ));
        assert!(matches!(
            parse_wire_json("\"\n\"", 4),
            Err(WireJsonError::InvalidStringEscape { .. })
        ));
        assert!(matches!(
            parse_wire_json(r#""\x""#, 4),
            Err(WireJsonError::InvalidStringEscape { .. })
        ));
        assert!(matches!(
            parse_wire_json(r#""\u12G4""#, 4),
            Err(WireJsonError::InvalidStringEscape { .. })
        ));
        assert!(matches!(
            parse_wire_json(r#""\uD800""#, 4),
            Err(WireJsonError::InvalidStringEscape { .. })
        ));
        assert!(matches!(
            parse_wire_json(r#""\uD800\u0041""#, 4),
            Err(WireJsonError::InvalidStringEscape { .. })
        ));
        assert!(matches!(
            parse_wire_json(r#""\uDC00""#, 4),
            Err(WireJsonError::InvalidStringEscape { .. })
        ));
        assert!(matches!(
            parse_wire_json("nulX", 4),
            Err(WireJsonError::UnexpectedByte { .. })
        ));
        assert!(matches!(
            parse_wire_json("@", 4),
            Err(WireJsonError::UnexpectedByte { .. })
        ));

        let v = WireJsonValue::Null;
        assert!(v.as_object().is_err());
        assert!(v.as_array().is_err());
        assert!(v.as_str().is_err());
        assert!(v.as_bool().is_err());
        assert!(v.as_u64_exact().is_err());
        assert!(v.as_i64_exact().is_err());
        assert!(v.as_f64_finite().is_err());

        for err in [
            WireJsonError::ZeroMaxDepth,
            WireJsonError::InvalidUtf8,
            WireJsonError::UnexpectedEof,
            WireJsonError::UnexpectedByte { offset: 1 },
            WireJsonError::TrailingBytes { offset: 2 },
            WireJsonError::MaxDepthExceeded { offset: 3 },
            WireJsonError::DuplicateObjectKey {
                key: String::from("k"),
            },
            WireJsonError::InvalidStringEscape { offset: 4 },
            WireJsonError::InvalidNumber { offset: 5 },
            WireJsonError::UnexpectedType {
                expected: "object",
                actual: "null",
            },
            WireJsonError::FractionalTokenForInteger,
            WireJsonError::IntegerOutOfRange,
        ] {
            assert!(!err.to_string().is_empty());
        }
    }

    #[test]
    fn escapes_control_boundaries_and_parses_lowercase_hex_escapes() {
        let value = WireJsonValue::String(String::from(
            "\u{0000}\u{001f} !~\"\\\u{0008}\u{000c}\n\r\t",
        ));
        let encoded = value.to_pretty_json().expect("valid control escape string");
        assert_eq!(encoded, "\"\\u0000\\u001f !~\\\"\\\\\\b\\f\\n\\r\\t\"\n");
        let roundtrip = parse_wire_json(&encoded, 4).expect("roundtrip parse");
        assert_eq!(roundtrip, value);

        let lower_hex =
            parse_wire_json(r#""\u001a\u00bc\u00de\u012f""#, 4).expect("lowercase hex4 escapes");
        assert_eq!(
            lower_hex.as_str().expect("string"),
            "\u{001a}\u{00bc}\u{00de}\u{012f}"
        );
    }
}
