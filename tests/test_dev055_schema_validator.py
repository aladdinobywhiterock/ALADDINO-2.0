"""DEV-055 — Validateur de schéma déterministe (offline, PHASE 2)."""
from __future__ import annotations

import pytest

from aladdino.protocol.schema_validator import (
    SchemaDefinitionError,
    SchemaValidationError,
    collect_issues,
    compile_schema,
    validate,
    validate_many,
)

TASK_SCHEMA = {
    "type": "object",
    "required": ["task_id", "kind"],
    "additionalProperties": False,
    "properties": {
        "task_id": {"type": "string", "minLength": 1, "maxLength": 64, "pattern": r"[A-Za-z0-9._-]+"},
        "kind": {"type": "string", "enum": ["CODE", "DIFF_JSON", "DOCUMENT", "AUDIT"]},
        "priority": {"type": "integer", "minimum": 0, "maximum": 100},
        "retries": {"type": "integer", "minimum": 0, "maximum": 5},
        "acceptance_criteria": {
            "type": "array",
            "minItems": 1,
            "maxItems": 10,
            "items": {"type": "string", "minLength": 1},
        },
    },
}


def test_valid_document_passes():
    validate(
        {
            "task_id": "t-1",
            "kind": "CODE",
            "priority": 50,
            "acceptance_criteria": ["pytest pass"],
        },
        TASK_SCHEMA,
    )


def test_missing_required_field_reports_path():
    with pytest.raises(SchemaValidationError) as excinfo:
        validate({"task_id": "t-1"}, TASK_SCHEMA)
    assert excinfo.value.path == "kind"
    assert "requis" in excinfo.value.message


def test_unknown_field_rejected_when_additional_properties_false():
    with pytest.raises(SchemaValidationError) as excinfo:
        validate({"task_id": "t-1", "kind": "CODE", "extra": 1}, TASK_SCHEMA)
    assert excinfo.value.path == "extra"


def test_unknown_field_allowed_when_not_forbidden():
    schema = {"type": "object", "properties": {"a": {"type": "string"}}}
    validate({"a": "x", "extra": {"nested": True}}, schema)


def test_wrong_type_is_rejected():
    with pytest.raises(SchemaValidationError, match="type attendu"):
        validate({"task_id": "t-1", "kind": "CODE", "priority": "high"}, TASK_SCHEMA)


def test_integer_type_rejects_bool_and_float():
    with pytest.raises(SchemaValidationError):
        validate({"task_id": "t-1", "kind": "CODE", "retries": True}, TASK_SCHEMA)
    with pytest.raises(SchemaValidationError):
        validate({"task_id": "t-1", "kind": "CODE", "retries": 1.5}, TASK_SCHEMA)


def test_enum_and_const_enforced():
    with pytest.raises(SchemaValidationError, match="enum"):
        validate({"task_id": "t-1", "kind": "RUN_SHELL"}, TASK_SCHEMA)
    with pytest.raises(SchemaValidationError, match="attendu"):
        validate("x", {"const": "y"})


def test_enum_does_not_confuse_bool_and_int():
    validate(1, {"enum": [1, 2]})
    with pytest.raises(SchemaValidationError):
        validate(True, {"enum": [1, 2]})


def test_string_bounds_and_pattern():
    with pytest.raises(SchemaValidationError):
        validate({"task_id": "", "kind": "CODE"}, TASK_SCHEMA)
    with pytest.raises(SchemaValidationError):
        validate({"task_id": "!!!", "kind": "CODE"}, TASK_SCHEMA)
    with pytest.raises(SchemaValidationError):
        validate({"task_id": "x" * 65, "kind": "CODE"}, TASK_SCHEMA)


def test_array_bounds_and_item_paths():
    with pytest.raises(SchemaValidationError, match="element"):
        validate(
            {"task_id": "t-1", "kind": "CODE", "acceptance_criteria": []}, TASK_SCHEMA
        )
    with pytest.raises(SchemaValidationError) as excinfo:
        validate(
            {"task_id": "t-1", "kind": "CODE", "acceptance_criteria": ["ok", ""]},
            TASK_SCHEMA,
        )
    assert excinfo.value.path == "acceptance_criteria[1]"


def test_numeric_bounds_and_multiple_of():
    with pytest.raises(SchemaValidationError, match="minimum"):
        validate({"task_id": "t-1", "kind": "CODE", "priority": -1}, TASK_SCHEMA)
    with pytest.raises(SchemaValidationError, match="maximum"):
        validate({"task_id": "t-1", "kind": "CODE", "priority": 101}, TASK_SCHEMA)
    with pytest.raises(SchemaValidationError, match="multiple"):
        validate(7, {"type": "number", "multipleOf": 2})
    validate(8, {"type": "number", "multipleOf": 2})


def test_anyof_oneof_allof():
    schema = {
        "anyOf": [
            {"type": "string"},
            {"type": "integer"},
        ]
    }
    validate("x", schema)
    validate(3, schema)
    with pytest.raises(SchemaValidationError):
        validate(1.5, schema)

    exclusive = {
        "oneOf": [
            {"type": "integer", "minimum": 0},
            {"type": "integer", "maximum": 10},
        ]
    }
    validate(-1, exclusive)
    validate(11, exclusive)
    with pytest.raises(SchemaValidationError, match="exactement"):
        validate(5, exclusive)

    combined = {"allOf": [{"type": "integer"}, {"minimum": 10}]}
    validate(11, combined)
    with pytest.raises(SchemaValidationError):
        validate(5, combined)


def test_nullable_type_via_anyof():
    schema = {"anyOf": [{"type": "string"}, {"type": "null"}]}
    validate(None, schema)
    validate("ok", schema)
    with pytest.raises(SchemaValidationError):
        validate(1, schema)


def test_schema_definition_errors_are_explicit():
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"type": "unknown"})
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"unknownKeyword": True})
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"type": "object", "required": "task_id"})
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"type": "object", "required": ["a", "a"]})
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"pattern": "["})
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"type": "array", "items": {"type": "string"}, "minItems": -1})
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"properties": {"a": {"type": "string"}}, "type": "array"})


def test_collect_issues_reports_multiple_defects_with_limit():
    data = {
        "task_id": "",
        "kind": "UNKNOWN",
        "priority": -5,
        "acceptance_criteria": [],
    }
    issues = collect_issues(data, TASK_SCHEMA)
    paths = {issue.path for issue in issues}
    assert "kind" in paths
    assert len(issues) >= 2
    limited = collect_issues(data, TASK_SCHEMA, limit=1)
    assert len(limited) == 1


def test_validate_many_returns_indexed_issues():
    results = validate_many(
        [
            {"task_id": "ok", "kind": "CODE"},
            {"task_id": "", "kind": "NOPE"},
        ],
        TASK_SCHEMA,
    )
    assert any(item["index"] == "1" for item in results)
    assert all(item["index"] != "0" for item in results)


def test_schema_is_deterministic_and_not_mutated():
    original = {"type": "object", "properties": {"a": {"type": "string"}}}
    compiled = compile_schema(original)
    compiled["properties"]["a"]["type"] = "integer"
    assert original["properties"]["a"]["type"] == "string"

def test_validate_compiles_plain_dict_schema_and_rejects_unknown_keywords():
    with pytest.raises(SchemaDefinitionError, match="non support"):
        validate("value", {"type": "string", "format": "email"})

@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_schema_rejects_non_finite_numeric_constraints(value):
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"type": "number", "minimum": value})
    with pytest.raises(SchemaDefinitionError):
        compile_schema({"type": "number", "multipleOf": value})

def test_schema_rejects_empty_enum():
    with pytest.raises(SchemaDefinitionError, match="enum"):
        validate("anything", {"enum": []})

@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_validation_rejects_non_finite_numbers(value):
    with pytest.raises(SchemaValidationError, match="non fini"):
        validate(value, {"type": "number"})
