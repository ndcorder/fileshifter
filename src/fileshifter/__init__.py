"""fileshifter - Convert between CSV, JSON, YAML, TOML, Parquet, SQLite, and Excel."""

__version__ = "0.1.0"

from fileshifter.engine import convert

__all__ = ["convert", "__version__"]
