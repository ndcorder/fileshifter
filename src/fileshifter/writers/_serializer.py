"""Shared JSON serialization helpers."""

from __future__ import annotations

import datetime
from typing import Any


def default_serializer(obj: Any) -> Any:
    """Default JSON serializer for types not handled by stdlib."""
    if isinstance(obj, (datetime.date, datetime.datetime)):
        return obj.isoformat()
    if isinstance(obj, bytes):
        return obj.decode("utf-8", errors="backslashreplace")
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")
