"""Schema inference from record streams."""

from __future__ import annotations

import datetime
from typing import Any


def _try_int(value: str) -> bool:
    try:
        int(value)
        return True
    except (ValueError, TypeError):
        return False


def _try_float(value: str) -> bool:
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def _try_bool(value: str) -> bool:
    return isinstance(value, str) and value.lower() in ("true", "false")


def _try_datetime(value: str) -> bool:
    if not isinstance(value, str):
        return False
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            datetime.datetime.strptime(value, fmt)
            return True
        except ValueError:
            continue
    return False


def infer_type(values: list[Any]) -> str:
    """Infer the best type for a list of values. Returns type name string."""
    non_null = [v for v in values if v is not None and v != ""]
    if not non_null:
        return "str"

    # If already typed (not all strings), check actual types
    if all(isinstance(v, bool) for v in non_null):
        return "bool"
    if all(isinstance(v, int) for v in non_null):
        return "int"
    if all(isinstance(v, (int, float)) for v in non_null):
        return "float"

    # String-based inference
    str_vals = [str(v) for v in non_null]
    if all(_try_bool(v) for v in str_vals):
        return "bool"
    if all(_try_int(v) for v in str_vals):
        return "int"
    if all(_try_float(v) for v in str_vals):
        return "float"
    if all(_try_datetime(v) for v in str_vals):
        return "datetime"
    return "str"


def infer_schema(
    records: list[dict[str, Any]], sample_size: int = 100
) -> dict[str, str]:
    """Infer column types from a sample of records.

    Returns a mapping of column name to type string.
    """
    sample = records[:sample_size]
    if not sample:
        return {}

    columns: dict[str, list[Any]] = {}
    for record in sample:
        for key, value in record.items():
            columns.setdefault(key, []).append(value)

    return {col: infer_type(vals) for col, vals in columns.items()}


def coerce_value(value: Any, target_type: str) -> Any:
    """Coerce a value to the target type."""
    if value is None or value == "":
        return None
    try:
        if target_type == "int":
            return int(value)
        if target_type == "float":
            return float(value)
        if target_type == "bool":
            if isinstance(value, bool):
                return value
            return str(value).lower() == "true"
        if target_type == "datetime":
            if isinstance(value, datetime.datetime):
                return value
            for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
                try:
                    return datetime.datetime.strptime(str(value), fmt)
                except ValueError:
                    continue
            return str(value)
    except (ValueError, TypeError):
        return value
    return str(value)


def coerce_records(
    records: list[dict[str, Any]], schema: dict[str, str]
) -> list[dict[str, Any]]:
    """Apply schema types to records."""
    return [
        {k: coerce_value(v, schema.get(k, "str")) for k, v in record.items()}
        for record in records
    ]
