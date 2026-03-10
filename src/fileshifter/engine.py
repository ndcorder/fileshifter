"""Core conversion engine: read → transform → write pipeline."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Iterator

from fileshifter import registry
from fileshifter.transforms import apply_filter, flatten_records, select_columns


def detect_format(path: str | Path) -> str:
    """Detect format from file path extension."""
    if str(path) == "-":
        raise ValueError(
            "Cannot auto-detect format for stdin. Use --input-format to specify."
        )
    suffix = Path(path).suffix.lower().lstrip(".")
    if not suffix:
        raise ValueError(f"Cannot detect format from path '{path}'. Use --input-format.")
    return suffix


def convert(
    input_path: str | Path,
    output_path: str | Path,
    *,
    input_format: str | None = None,
    output_format: str | None = None,
    flatten: bool = False,
    columns: list[str] | None = None,
    filter_expr: str | None = None,
    table: str | None = None,
    sheet: str | None = None,
    chunk_size: int = 0,
) -> None:
    """Convert data from one format to another.

    This is the main public API for fileshifter.
    """
    # Resolve formats
    in_fmt = input_format or detect_format(input_path)
    out_fmt = output_format or detect_format(output_path)

    # Get reader and writer
    reader = registry.get_reader(in_fmt)
    writer = registry.get_writer(out_fmt)

    # Build reader options
    read_opts: dict[str, Any] = {}
    if table:
        read_opts["table"] = table
    if sheet:
        read_opts["sheet"] = sheet
    if chunk_size:
        read_opts["chunk_size"] = chunk_size

    # Read records
    records: Iterator[dict[str, Any]] = reader.read(input_path, **read_opts)

    # Apply transforms
    if filter_expr:
        records = apply_filter(records, filter_expr)
    if flatten:
        records = flatten_records(records)
    if columns:
        records = select_columns(records, columns)

    # Build writer options
    write_opts: dict[str, Any] = {}
    if table:
        write_opts["table"] = table
    if sheet:
        write_opts["sheet"] = sheet

    # Write
    writer.write(records, output_path, **write_opts)
