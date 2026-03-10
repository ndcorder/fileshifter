"""JSON and JSONL writer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator

from fileshifter.writers._serializer import default_serializer


class JsonWriter:
    """Writes records as a JSON array."""

    def write(
        self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any
    ) -> None:
        indent = options.get("indent", 2)
        data = list(records)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=indent, ensure_ascii=False, default=default_serializer)
            f.write("\n")


class JsonlWriter:
    """Writes records as JSONL (one JSON object per line)."""

    def write(
        self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any
    ) -> None:
        with open(path, "w", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False, default=default_serializer))
                f.write("\n")
