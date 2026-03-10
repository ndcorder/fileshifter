"""TOML writer."""

from __future__ import annotations

import datetime
from collections.abc import Iterator
from pathlib import Path
from typing import Any


def _toml_serialize(data: dict[str, Any]) -> str:
    """Simple TOML serializer for flat dicts."""
    lines: list[str] = []
    for key, value in data.items():
        lines.append(f"{key} = {_toml_value(value)}")
    return "\n".join(lines)


def _toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return str(value)
    if isinstance(value, str):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    if isinstance(value, list):
        items = ", ".join(_toml_value(v) for v in value)
        return f"[{items}]"
    if isinstance(value, dict):
        # Inline table
        items = ", ".join(f"{k} = {_toml_value(v)}" for k, v in value.items())
        return f"{{{items}}}"
    if value is None:
        return '""'
    return f'"{value}"'


class TomlWriter:
    """Writes records as TOML. Wraps records under an [[items]] array of tables."""

    def write(self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any) -> None:
        table_name = options.get("table", "items")
        data = list(records)

        with open(path, "w", encoding="utf-8") as f:
            if len(data) == 1:
                # Single record: write as top-level keys
                f.write(_toml_serialize(data[0]))
                f.write("\n")
            else:
                # Multiple records: write as array of tables
                for record in data:
                    f.write(f"\n[[{table_name}]]\n")
                    f.write(_toml_serialize(record))
                    f.write("\n")
