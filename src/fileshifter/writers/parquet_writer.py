"""Parquet writer via pyarrow."""

from __future__ import annotations

import datetime
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

from fileshifter.schema import infer_schema

_TYPE_MAP = {
    "int": pa.int64(),
    "float": pa.float64(),
    "bool": pa.bool_(),
    "str": pa.string(),
    "datetime": pa.timestamp("us"),
}


class ParquetWriter:
    """Writes records to a Parquet file with schema inference."""

    def write(self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any) -> None:
        data = list(records)
        if not data:
            return

        schema_map = infer_schema(data)

        # Build columnar data
        columns: dict[str, list[Any]] = {k: [] for k in data[0].keys()}
        for record in data:
            for k in columns:
                val = record.get(k)
                # Coerce datetimes
                if schema_map.get(k) == "datetime" and isinstance(val, str):
                    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
                        try:
                            val = datetime.datetime.strptime(val, fmt)
                            break
                        except ValueError:
                            continue
                columns[k].append(val)

        fields = []
        arrays = []
        for col_name, values in columns.items():
            pa_type = _TYPE_MAP.get(schema_map.get(col_name, "str"), pa.string())
            try:
                arr = pa.array(values, type=pa_type)
            except (pa.ArrowInvalid, pa.ArrowTypeError):
                str_values = [str(v) if v is not None else None for v in values]
                arr = pa.array(str_values, type=pa.string())
                pa_type = pa.string()
            fields.append(pa.field(col_name, pa_type))
            arrays.append(arr)

        table = pa.table(dict(zip([f.name for f in fields], arrays)), schema=pa.schema(fields))
        pq.write_table(table, path)
