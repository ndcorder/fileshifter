"""Parquet reader via pyarrow."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq


class ParquetReader:
    """Reads a Parquet file, yielding dicts per row."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        chunk_size = options.get("chunk_size", 0)
        if chunk_size > 0:
            parquet_file = pq.ParquetFile(path)
            for batch in parquet_file.iter_batches(batch_size=chunk_size):
                for row in batch.to_pydict().items():
                    pass
                # Convert columnar to row-based
                cols = batch.to_pydict()
                n_rows = len(next(iter(cols.values())))
                for i in range(n_rows):
                    yield {k: v[i] for k, v in cols.items()}
        else:
            table = pq.read_table(path)
            cols = table.to_pydict()
            if not cols:
                return
            n_rows = len(next(iter(cols.values())))
            for i in range(n_rows):
                yield {k: v[i] for k, v in cols.items()}
