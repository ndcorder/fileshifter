"""TOML reader."""

from __future__ import annotations

import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

if sys.version_info >= (3, 11):
    import tomllib
else:
    try:
        import tomllib  # type: ignore[import-not-found]
    except ImportError:
        import tomli as tomllib  # type: ignore[no-redef]


class TomlReader:
    """Reads a TOML file. Returns records from a top-level list or wraps the whole doc."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        with open(path, "rb") as f:
            data = tomllib.load(f)

        # If TOML has a top-level key that's a list of dicts, yield those
        table = options.get("table")
        if table and table in data:
            items = data[table]
            if isinstance(items, list):
                yield from items
                return

        # Otherwise yield the whole document as one record
        yield data
