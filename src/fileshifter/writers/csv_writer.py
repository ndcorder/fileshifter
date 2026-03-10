"""CSV and TSV writer."""

from __future__ import annotations

import csv
from collections.abc import Iterator
from pathlib import Path
from typing import Any


class CsvWriter:
    """Writes records to CSV or TSV."""

    def write(self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any) -> None:
        delimiter = options.get("delimiter")
        path = Path(path)
        if delimiter is None:
            delimiter = "\t" if path.suffix.lower() == ".tsv" else ","

        fieldnames: list[str] | None = None
        writer: csv.DictWriter | None = None

        with open(path, "w", newline="", encoding="utf-8") as f:
            for record in records:
                if writer is None:
                    fieldnames = list(record.keys())
                    writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=delimiter)
                    writer.writeheader()
                writer.writerow(record)
