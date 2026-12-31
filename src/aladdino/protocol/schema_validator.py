"""DEV-055 — Validateur de schéma déterministe (roadmap PHASE 2, sans dépendance).

Sous-ensemble strict et documenté de JSON Schema, implémenté avec la seule
bibliothèque standard pour rester hors ligne et reproductible :

- ``type`` : object, array, string, integer, number, boolean, null ;
- ``required``, ``properties``, ``additionalProperties`` (booléen) ;
- ``enum``, ``const`` ;
- ``items`` (schéma unique), ``minItems``, ``maxItems`` ;
- ``minLength``, ``maxLength``, ``pattern`` ;
- ``minimum``, ``maximum``, ``multipleOf`` ;
- ``anyOf``, ``oneOf``, ``allOf``.

Toute construction de schéma inconnue ou mal formée est refusée à la
compilation (``SchemaDefinitionError``) ; toute donnée invalide produit un
``SchemaValidationError`` portant le chemin exact du défaut.
"""
from __future__ import annotations

import copy
import math
import re
from dataclasses import dataclass
from typing import Any, Iterable, Mapping

_TYPES: dict[str, tuple[type, ...]] = {
    "object": (dict,),
    "array": (list, tuple),
    "string": (str,),
    "integer": (int,),
    "number": (int, float),
    "boolean": (bool,),
    "null": (type(None),),
}
_ALLOWED_KEYWORDS = frozenset({
    "type", "required", "properties", "additionalProperties", "enum", "const",
    "items", "minItems", "maxItems", "minLength", "maxLength", "pattern",
    "minimum", "maximum", "multipleOf", "anyOf", "oneOf", "allOf", "description",
    "title",
})


class SchemaError(ValueError):
    """Base des erreurs de schéma."""


class SchemaDefinitionError(SchemaError):
    """Schéma mal formé ou mot-clé non supporté."""


class SchemaValidationError(SchemaError):
    """Donnée ne respectant pas le schéma, avec chemin du défaut."""

    def __init__(self, path: str, message: str) -> None:
        self.path = path
        self.message = message
        super().__init__(f"{path}: {message}" if path else message)


@dataclass(frozen=True)
class ValidationIssue:
    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {"path": self.path, "message": self.message}


def _join(path: str, key: str) -> str:
    return f"{path}.{key}" if path else key


def _join_index(path: str, index: int) -> str:
    return f"{path}[{index}]" if path else f"[{index}]"


def _is_integer(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _type_matches(value: Any, type_name: str) -> bool:
    if type_name == "integer":
        return _is_integer(value)
    if type_name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if type_name == "boolean":
        return isinstance(value, bool)
    return isinstance(value, _TYPES[type_name])


def compile_schema(schema: Mapping[str, Any]) -> dict[str, Any]:
    """Valide la définition du schéma lui-même et retourne une copie stable."""
    if not isinstance(schema, Mapping):
        raise SchemaDefinitionError("le schéma doit être un objet")
    unknown = set(schema) - _ALLOWED_KEYWORDS
    if unknown:
        raise SchemaDefinitionError(
            f"mot(s)-clé(s) de schéma non supporté(s): {', '.join(sorted(unknown))}"
        )
    if "type" in schema:
        type_value = schema["type"]
        if not isinstance(type_value, str) or type_value not in _TYPES:
            raise SchemaDefinitionError(f"type inconnu: {type_value!r}")
    if "required" in schema:
        required = schema["required"]
        if not isinstance(required, list) or any(
            not isinstance(item, str) or not item for item in required
        ):
            raise SchemaDefinitionError("required doit être une liste de noms")
        if len(set(required)) != len(required):
            raise SchemaDefinitionError("required contient des doublons")
    if "properties" in schema:
        properties = schema["properties"]
        if not isinstance(properties, Mapping):
            raise SchemaDefinitionError("properties doit être un objet")
        for name, subschema in properties.items():
            if not isinstance(name, str) or not name:
                raise SchemaDefinitionError("nom de propriété invalide")
            compile_schema(subschema)
        if schema.get("type") not in (None, "object"):
            raise SchemaDefinitionError("properties exige type=object")
    if "additionalProperties" in schema and not isinstance(
        schema["additionalProperties"], bool
    ):
        raise SchemaDefinitionError("additionalProperties doit être un booléen")
    if "items" in schema:
        compile_schema(schema["items"])
        if schema.get("type") not in (None, "array"):
            raise SchemaDefinitionError("items exige type=array")
    for keyword in ("minItems", "maxItems", "minLength", "maxLength", "multipleOf"):
        if keyword in schema:
            value = schema[keyword]
            if not _is_integer(value) and not isinstance(value, float):
                raise SchemaDefinitionError(f"{keyword} doit être numérique")
            if isinstance(value, float) and keyword != "multipleOf":
                raise SchemaDefinitionError(f"{keyword} doit être entier")
            if isinstance(value, bool) or (isinstance(value, float) and not math.isfinite(value)) or value < 0:
                raise SchemaDefinitionError(f"{keyword} invalide")
    if "multipleOf" in schema and schema["multipleOf"] <= 0:
        raise SchemaDefinitionError("multipleOf doit être > 0")
    for keyword in ("minimum", "maximum"):
        if keyword in schema:
            value = schema[keyword]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or (isinstance(value, float) and not math.isfinite(value)):
                raise SchemaDefinitionError(f"{keyword} doit être numérique")
    if "pattern" in schema:
        pattern = schema["pattern"]
        if not isinstance(pattern, str):
            raise SchemaDefinitionError("pattern doit être une chaîne")
        try:
            re.compile(pattern)
        except re.error as exc:
            raise SchemaDefinitionError(f"pattern invalide: {pattern!r}") from exc
    if "enum" in schema and (not isinstance(schema["enum"], list) or not schema["enum"]):
        raise SchemaDefinitionError("enum doit être une liste non vide")
    for keyword in ("anyOf", "oneOf", "allOf"):
        if keyword in schema:
            branches = schema[keyword]
            if not isinstance(branches, list) or not branches:
                raise SchemaDefinitionError(f"{keyword} doit être une liste non vide")
            for branch in branches:
                compile_schema(branch)
    return copy.deepcopy(dict(schema))


def validate(data: Any, schema: Mapping[str, Any], *, path: str = "") -> None:
    """Valide ``data`` contre ``schema`` et lève au premier défaut."""
    schema = compile_schema(schema)

    if "const" in schema and data != schema["const"]:
        raise SchemaValidationError(path, f"valeur attendue {schema['const']!r}")
    if "enum" in schema:
        allowed = schema["enum"]
        matched = any(
            data == item
            and not (isinstance(data, bool) ^ isinstance(item, bool))
            for item in allowed
        )
        if not matched:
            raise SchemaValidationError(path, f"valeur hors enum: {data!r}")
    for keyword in ("allOf", "anyOf", "oneOf"):
        if keyword not in schema:
            continue
        branches = schema[keyword]
        passed = 0
        for branch in branches:
            try:
                validate(data, branch, path=path)
                passed += 1
            except SchemaValidationError:
                pass
        if keyword == "allOf" and passed != len(branches):
            raise SchemaValidationError(path, "allOf non satisfait")
        if keyword == "anyOf" and passed == 0:
            raise SchemaValidationError(path, "aucune branche anyOf satisfaite")
        if keyword == "oneOf" and passed != 1:
            raise SchemaValidationError(
                path, f"oneOf exige exactement une branche ({passed} satisfaites)"
            )

    if "type" in schema and not _type_matches(data, schema["type"]):
        raise SchemaValidationError(
            path, f"type attendu {schema['type']}, recu {type(data).__name__}"
        )

    if isinstance(data, Mapping):
        properties = schema.get("properties", {})
        for name in schema.get("required", ()):
            if name not in data:
                raise SchemaValidationError(_join(path, name), "champ requis absent")
        for name, value in data.items():
            if name in properties:
                validate(value, properties[name], path=_join(path, name))
            elif schema.get("additionalProperties") is False:
                raise SchemaValidationError(_join(path, name), "champ inconnu interdit")
    elif isinstance(data, (list, tuple)):
        if "minItems" in schema and len(data) < schema["minItems"]:
            raise SchemaValidationError(
                path, f"au moins {schema['minItems']} element(s) requis"
            )
        if "maxItems" in schema and len(data) > schema["maxItems"]:
            raise SchemaValidationError(
                path, f"au plus {schema['maxItems']} element(s) autorise(s)"
            )
        if "items" in schema:
            for index, item in enumerate(data):
                validate(item, schema["items"], path=_join_index(path, index))
    elif isinstance(data, str):
        if "minLength" in schema and len(data) < schema["minLength"]:
            raise SchemaValidationError(
                path, f"longueur minimale {schema['minLength']} requise"
            )
        if "maxLength" in schema and len(data) > schema["maxLength"]:
            raise SchemaValidationError(
                path, f"longueur maximale {schema['maxLength']} depassee"
            )
        if "pattern" in schema and re.search(schema["pattern"], data) is None:
            raise SchemaValidationError(path, "motif non respecte")
    elif isinstance(data, (int, float)) and not isinstance(data, bool):
        if isinstance(data, float) and not math.isfinite(data):
            raise SchemaValidationError(path, "nombre non fini interdit")
        if "minimum" in schema and data < schema["minimum"]:
            raise SchemaValidationError(path, f"valeur < minimum {schema['minimum']}")
        if "maximum" in schema and data > schema["maximum"]:
            raise SchemaValidationError(path, f"valeur > maximum {schema['maximum']}")
        if "multipleOf" in schema:
            multiple = schema["multipleOf"]
            quotient = data / multiple
            if abs(quotient - round(quotient)) > 1e-9:
                raise SchemaValidationError(path, f"non multiple de {multiple}")
        if schema.get("type") == "integer" and not _is_integer(data):
            raise SchemaValidationError(path, "entier attendu")


def collect_issues(
    data: Any, schema: Mapping[str, Any], *, limit: int = 50
) -> list[ValidationIssue]:
    """Collecte jusqu'à ``limit`` défauts au lieu de s'arrêter au premier."""
    issues: list[ValidationIssue] = []
    _collect(data, schema, "", issues, limit)
    return issues


def _collect(
    data: Any,
    schema: Mapping[str, Any],
    path: str,
    issues: list[ValidationIssue],
    limit: int,
) -> None:
    if len(issues) >= limit:
        return
    try:
        validate(data, schema, path=path)
        return
    except SchemaValidationError as exc:
        issues.append(ValidationIssue(exc.path, exc.message))
    if isinstance(data, Mapping) and "properties" in schema:
        for name, subschema in schema["properties"].items():
            if name in data:
                _collect(
                    data[name], subschema, _join(path, name), issues, limit
                )
    elif isinstance(data, (list, tuple)) and "items" in schema:
        for index, item in enumerate(data):
            _collect(item, schema["items"], _join_index(path, index), issues, limit)


def validate_many(data: Iterable[Any], schema: Mapping[str, Any]) -> list[dict[str, str]]:
    """Retourne une liste de dicts ``{"path", "message"}`` pour un lot de cas."""
    results: list[dict[str, str]] = []
    for index, item in enumerate(data):
        for issue in collect_issues(item, schema):
            results.append({"index": str(index), **issue.to_dict()})
    return results
