"""A tiny JSON Schema validator (draft-07 subset, stdlib only).

The project may not have `jsonschema` installed on the laptop or in a bare
Colab runtime, so the loader validates against a deliberately small, explicit
subset of JSON Schema: the keywords actually used by
config/dataset_schema.json. Unsupported keywords raise instead of being
silently ignored, so the schema cannot drift into unverified territory.

Supported: type, enum, const, pattern, minLength, maxLength, minimum, maximum,
required, properties, additionalProperties (bool), items, minItems, maxItems,
anyOf, oneOf, allOf, $comment (ignored).
"""
from __future__ import annotations

import re
from typing import Any

_IGNORED = {"$schema", "$id", "title", "description", "$comment", "definitions"}
_TYPE_MAP = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "null": type(None),
}


class SchemaError(Exception):
    """The schema itself uses an unsupported or malformed keyword."""


def _check_type(value: Any, expected: str) -> bool:
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    py = _TYPE_MAP.get(expected)
    if py is None:
        raise SchemaError(f"unsupported type: {expected}")
    if expected == "boolean":
        return isinstance(value, bool)
    return isinstance(value, py)


def validate(instance: Any, schema: dict, path: str = "$") -> list[str]:
    """Return a list of human-readable error strings (empty means valid)."""
    errors: list[str] = []
    if not isinstance(schema, dict):
        raise SchemaError(f"{path}: schema node is not an object")

    unknown = set(schema) - _IGNORED - {
        "type", "enum", "const", "pattern", "minLength", "maxLength", "minimum",
        "maximum", "required", "properties", "additionalProperties", "items",
        "minItems", "maxItems", "anyOf", "oneOf", "allOf", "default", "examples",
    }
    if unknown:
        raise SchemaError(f"{path}: unsupported schema keywords {sorted(unknown)}")

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected constant {schema['const']!r}")

    if "type" in schema:
        expected = schema["type"]
        candidates = expected if isinstance(expected, list) else [expected]
        if not any(_check_type(instance, t) for t in candidates):
            errors.append(f"{path}: expected type {'/'.join(candidates)}, got {type(instance).__name__}")
            return errors  # further checks are meaningless

    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in allowed values {schema['enum']}")

    if isinstance(instance, str):
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"{path}: {instance!r} does not match pattern {schema['pattern']}")
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: string shorter than minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: string longer than maxLength {schema['maxLength']}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")

    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: missing required property {key!r}")
        props = schema.get("properties", {})
        for key, value in instance.items():
            if key in props:
                errors.extend(validate(value, props[key], f"{path}.{key}"))
            else:
                extra = schema.get("additionalProperties", True)
                if extra is False:
                    errors.append(f"{path}: unexpected property {key!r}")
                elif isinstance(extra, dict):
                    errors.extend(validate(value, extra, f"{path}.{key}"))

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: fewer than minItems {schema['minItems']}")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"{path}: more than maxItems {schema['maxItems']}")
        if "items" in schema:
            for i, item in enumerate(instance):
                errors.extend(validate(item, schema["items"], f"{path}[{i}]"))

    if "allOf" in schema:
        for i, sub in enumerate(schema["allOf"]):
            errors.extend(validate(instance, sub, f"{path}<allOf:{i}>"))
    if "anyOf" in schema:
        branch_errors = [validate(instance, sub, path) for sub in schema["anyOf"]]
        if all(branch_errors):
            flat = "; ".join(errors[0] for errs in branch_errors if errs for errors in [errs])
            errors.append(f"{path}: does not satisfy anyOf ({flat})")
    if "oneOf" in schema:
        matches = sum(1 for sub in schema["oneOf"] if not validate(instance, sub, path))
        if matches != 1:
            errors.append(f"{path}: expected exactly one oneOf match, got {matches}")

    return errors
