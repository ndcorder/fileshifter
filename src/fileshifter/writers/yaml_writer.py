"""YAML writer."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml


class YamlWriter:
    """Writes records as a YAML document (list of mappings)."""

    def write(self, records: Iterator[dict[str, Any]], path: Path | str, **options: Any) -> None:
        data = list(records)
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
