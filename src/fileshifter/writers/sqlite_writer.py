"""SQLite writer."""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from fileshifter.schema import infer_schema

_TYPE_MAP = {
    "int": "INTEGER",
    "float": "REAL",
    "bool": "INTEGER",
    "str": "TEXT",
    "datetime": "TEXT",
}

_VALID_IDENTIFIER = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_ ]*$")


def _sanitize_identifier(name: str) -> str:
    """Validate and quote a SQL identifier to prevent injection."""
    if not _VALID_IDENTIFIER.match(name):
        # Strip any characters that could be dangerous
        clean = re.sub(r"[^\w ]", "_", name)
        if not clean or not clean[0].isalpha() and clean[0] != "_":
            clean = f"_{clean}"
        return f'"{clean}"'
    return f'"{name}"'


class SqliteWriter:
    """Writes records to a SQLite table."""

    def write(self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any) -> None:
        table = options.get("table", "data")
        data = list(records)
        if not data:
            return

        schema_map = infer_schema(data)
        columns = list(data[0].keys())

        conn = sqlite3.connect(str(path))
        try:
            safe_table = _sanitize_identifier(table)
            col_defs = ", ".join(
                f"{_sanitize_identifier(col)} {_TYPE_MAP.get(schema_map.get(col, 'str'), 'TEXT')}"
                for col in columns
            )
            conn.execute(f"CREATE TABLE IF NOT EXISTS {safe_table} ({col_defs})")

            placeholders = ", ".join("?" for _ in columns)
            for record in data:
                values = [record.get(col) for col in columns]
                values = [int(v) if isinstance(v, bool) else v for v in values]
                conn.execute(f"INSERT INTO {safe_table} VALUES ({placeholders})", values)

            conn.commit()
        finally:
            conn.close()
