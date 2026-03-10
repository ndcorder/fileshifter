"""SQLite writer."""

from __future__ import annotations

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
        col_defs = ", ".join(
            f'"{col}" {_TYPE_MAP.get(schema_map.get(col, "str"), "TEXT")}' for col in columns
        )
        conn.execute(f'CREATE TABLE IF NOT EXISTS "{table}" ({col_defs})')

        placeholders = ", ".join("?" for _ in columns)
        for record in data:
            values = [record.get(col) for col in columns]
            # Convert bools to int for SQLite
            values = [int(v) if isinstance(v, bool) else v for v in values]
            conn.execute(f'INSERT INTO "{table}" VALUES ({placeholders})', values)

        conn.commit()
        conn.close()
