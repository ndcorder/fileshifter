"""SQLite reader."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Any


class SqliteReader:
    """Reads records from a SQLite table."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        table = options.get("table")
        if not table:
            conn = sqlite3.connect(str(path))
            try:
                cursor = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
                )
                tables = [row[0] for row in cursor.fetchall()]
            finally:
                conn.close()
            if not tables:
                raise ValueError(f"No tables found in {path}")
            if len(tables) > 1:
                raise ValueError(
                    f"Multiple tables found in {path}: {tables}. Use --table to specify one."
                )
            table = tables[0]

        conn = sqlite3.connect(str(path))
        try:
            # Validate the table exists before querying
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
            )
            if not cursor.fetchone():
                raise ValueError(f"Table '{table}' not found in {path}")

            cursor = conn.execute(f'SELECT * FROM "{table}"')  # noqa: S608
            columns = [desc[0] for desc in cursor.description]
            for row in cursor:
                yield dict(zip(columns, row))
        finally:
            conn.close()
