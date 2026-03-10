"""YAML reader."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml


class YamlReader:
    """Reads a YAML file (list of dicts or single dict)."""

    def read(self, path: Path | str, **options: Any) -> Iterator[dict[str, Any]]:
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if isinstance(data, list):
            yield from data
        elif isinstance(data, dict):
            yield data
        elif data is None:
            return
        else:
            raise ValueError(f"Expected YAML mapping or sequence, got {type(data).__name__}")
