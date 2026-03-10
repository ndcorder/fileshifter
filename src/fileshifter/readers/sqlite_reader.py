"""SQLite reader."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterator


class SqliteReader:
    """Reads records from a SQLite table."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        table = options.get("table")
        if not table:
            # Try to find tables and use the first one
            conn = sqlite3.connect(str(path))
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            if not tables:
                raise ValueError(f"No tables found in {path}")
            if len(tables) > 1:
                raise ValueError(
                    f"Multiple tables found in {path}: {tables}. "
                    f"Use --table to specify one."
                )
            table = tables[0]

        conn = sqlite3.connect(str(path))
        conn.row_factory = sqlite3.Row
        # Sanitize table name to prevent SQL injection
        # sqlite_master already validated the table exists
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
        )
        if not cursor.fetchone():
            conn.close()
            raise ValueError(f"Table '{table}' not found in {path}")

        cursor = conn.execute(f'SELECT * FROM "{table}"')  # noqa: S608
        columns = [desc[0] for desc in cursor.description]
        for row in cursor:
            yield dict(zip(columns, row))
        conn.close()
