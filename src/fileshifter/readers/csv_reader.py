"""CSV and TSV reader."""

from __future__ import annotations

import csv
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any


class CsvReader:
    """Reads CSV and TSV files, yielding dicts per row."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        delimiter = options.get("delimiter")

        if str(path) == "-":
            yield from self._read_stream(sys.stdin, delimiter)
            return

        path = Path(path)
        if delimiter is None:
            delimiter = "\t" if path.suffix.lower() == ".tsv" else ","

        with open(path, newline="", encoding="utf-8") as f:
            yield from self._read_stream(f, delimiter)

    def _read_stream(self, stream: Any, delimiter: str | None) -> Iterator[dict[str, Any]]:
        kwargs: dict[str, Any] = {}
        if delimiter:
            kwargs["delimiter"] = delimiter
        reader = csv.DictReader(stream, **kwargs)
        for row in reader:
            yield dict(row)
