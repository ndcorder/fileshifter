"""JSON and JSONL reader."""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any


class JsonReader:
    """Reads a JSON file (array of objects or single object)."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        if str(path) == "-":
            data = json.load(sys.stdin)
        else:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)

        if isinstance(data, list):
            yield from data
        elif isinstance(data, dict):
            yield data
        else:
            raise ValueError(f"Expected JSON object or array, got {type(data).__name__}")


class JsonlReader:
    """Reads JSONL (one JSON object per line), streaming."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        if str(path) == "-":
            for line in sys.stdin:
                line = line.strip()
                if line:
                    yield json.loads(line)
            return

        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)
