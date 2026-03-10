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
        lines.append(f"{_toml_key(key)} = {_toml_value(value)}")
    return "\n".join(lines)


def _toml_key(key: str) -> str:
    """Quote a TOML key if it contains special characters."""
    if all(c.isalnum() or c in "-_" for c in key) and key:
        return key
    escaped = key.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return str(value)
    if isinstance(value, str):
        # Escape backslashes, quotes, and control characters
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        escaped = escaped.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
        return f'"{escaped}"'
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    if isinstance(value, list):
        items = ", ".join(_toml_value(v) for v in value)
        return f"[{items}]"
    if isinstance(value, dict):
        items = ", ".join(f"{_toml_key(k)} = {_toml_value(v)}" for k, v in value.items())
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
                f.write(_toml_serialize(data[0]))
                f.write("\n")
            else:
                for record in data:
                    f.write(f"\n[[{_toml_key(table_name)}]]\n")
                    f.write(_toml_serialize(record))
                    f.write("\n")
