"""Excel writer via openpyxl."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

from openpyxl import Workbook


class ExcelWriter:
    """Writes records to an Excel file (.xlsx)."""

    def write(self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any) -> None:
        sheet_name = options.get("sheet", "Sheet1")
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name

        headers_written = False
        for record in records:
            if not headers_written:
                ws.append(list(record.keys()))
                headers_written = True
            ws.append(list(record.values()))

        wb.save(path)
