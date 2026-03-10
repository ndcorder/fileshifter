"""Reader and Writer protocols for format plugins."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class Reader(Protocol):
    """Protocol for format readers. Each reader yields dicts from a file."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        """Read records from a file path. Use "-" or None for stdin."""
        ...


@runtime_checkable
class Writer(Protocol):
    """Protocol for format writers. Each writer consumes an iterator of dicts."""

    def write(self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any) -> None:
        """Write records to a file path."""
        ...
