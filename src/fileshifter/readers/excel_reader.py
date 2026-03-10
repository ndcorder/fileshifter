"""Excel reader via openpyxl."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


class ExcelReader:
    """Reads an Excel file (.xlsx), yielding dicts per row."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        sheet_name = options.get("sheet")
        wb = load_workbook(path, read_only=True, data_only=True)

        try:
            if sheet_name:
                if sheet_name not in wb.sheetnames:
                    raise ValueError(f"Sheet '{sheet_name}' not found. Available: {wb.sheetnames}")
                ws = wb[sheet_name]
            else:
                ws = wb.active

            rows = ws.iter_rows(values_only=True)
            try:
                headers = next(rows)
            except StopIteration:
                return

            column_names = [
                str(h) if h is not None else f"column_{i}" for i, h in enumerate(headers)
            ]
            for row in rows:
                yield dict(zip(column_names, row))
        finally:
            wb.close()
