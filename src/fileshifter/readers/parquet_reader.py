"""Parquet reader via pyarrow."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq


def _cols_to_rows(cols: dict[str, list[Any]]) -> Iterator[dict[str, Any]]:
    """Convert columnar dict to row-based iterator."""
    if not cols:
        return
    values = list(cols.values())
    if not values or not values[0]:
        return
    n_rows = len(values[0])
    keys = list(cols.keys())
    for i in range(n_rows):
        yield {k: cols[k][i] for k in keys}


class ParquetReader:
    """Reads a Parquet file, yielding dicts per row."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        chunk_size = options.get("chunk_size", 0)
        if chunk_size > 0:
            parquet_file = pq.ParquetFile(path)
            for batch in parquet_file.iter_batches(batch_size=chunk_size):
                yield from _cols_to_rows(batch.to_pydict())
        else:
            table = pq.read_table(path)
            yield from _cols_to_rows(table.to_pydict())
