"""Record transforms: flatten, filter, column selection."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any


def flatten_record(record: dict[str, Any], separator: str = ".") -> dict[str, Any]:
    """Flatten a nested dict using dot notation."""
    out: dict[str, Any] = {}

    def _flatten(obj: Any, prefix: str) -> None:
        if isinstance(obj, dict):
            for key, value in obj.items():
                new_key = f"{prefix}{separator}{key}" if prefix else key
                _flatten(value, new_key)
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                _flatten(item, f"{prefix}[{i}]")
        else:
            out[prefix] = obj

    _flatten(record, "")
    return out


def flatten_records(
    records: Iterator[dict[str, Any]], separator: str = "."
) -> Iterator[dict[str, Any]]:
    """Flatten all records in an iterator."""
    for record in records:
        yield flatten_record(record, separator)


def select_columns(
    records: Iterator[dict[str, Any]], columns: list[str]
) -> Iterator[dict[str, Any]]:
    """Select only specified columns from each record."""
    for record in records:
        yield {k: record.get(k) for k in columns}


def apply_filter(records: Iterator[dict[str, Any]], filter_expr: str) -> Iterator[dict[str, Any]]:
    """Apply a basic jq-style filter expression.

    Supported patterns:
    - '.key' — extract a top-level key's value (if it's a list, explode it)
    - '.key[]' — explicitly explode an array value
    - '.key.subkey' — nested key access
    """
    filter_expr = filter_expr.strip()
    if not filter_expr.startswith("."):
        raise ValueError(f"Filter must start with '.', got: {filter_expr}")

    path = filter_expr.lstrip(".")
    explode = path.endswith("[]")
    if explode:
        path = path[:-2]

    parts = path.split(".") if path else []

    for record in records:
        value = record
        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                value = None
                break

        if value is None:
            continue

        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    yield item
                else:
                    yield {"value": item}
        elif isinstance(value, dict):
            yield value
        else:
            yield {"value": value}
