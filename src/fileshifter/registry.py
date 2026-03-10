"""Format registry mapping file extensions to readers and writers."""

from __future__ import annotations

from typing import Any

from fileshifter.protocols import Reader, Writer

_readers: dict[str, type[Reader]] = {}
_writers: dict[str, type[Writer]] = {}


def register_reader(extension: str, reader_cls: type[Reader]) -> None:
    """Register a reader class for a file extension (without dot)."""
    _readers[extension.lower()] = reader_cls


def register_writer(extension: str, writer_cls: type[Writer]) -> None:
    """Register a writer class for a file extension (without dot)."""
    _writers[extension.lower()] = writer_cls


def get_reader(extension: str) -> Reader:
    """Get a reader instance for the given extension."""
    ext = extension.lower().lstrip(".")
    if ext not in _readers:
        supported = ", ".join(sorted(_readers.keys()))
        raise ValueError(f"No reader for format '{ext}'. Supported: {supported}")
    return _readers[ext]()


def get_writer(extension: str) -> Writer:
    """Get a writer instance for the given extension."""
    ext = extension.lower().lstrip(".")
    if ext not in _writers:
        supported = ", ".join(sorted(_writers.keys()))
        raise ValueError(f"No writer for format '{ext}'. Supported: {supported}")
    return _writers[ext]()


def supported_formats() -> dict[str, dict[str, bool]]:
    """Return a dict of all formats with read/write support."""
    all_exts = sorted(set(_readers.keys()) | set(_writers.keys()))
    return {
        ext: {"read": ext in _readers, "write": ext in _writers} for ext in all_exts
    }


def _register_all() -> None:
    """Register all built-in readers and writers."""
    from fileshifter.readers.csv_reader import CsvReader
    from fileshifter.readers.excel_reader import ExcelReader
    from fileshifter.readers.json_reader import JsonlReader, JsonReader
    from fileshifter.readers.parquet_reader import ParquetReader
    from fileshifter.readers.sqlite_reader import SqliteReader
    from fileshifter.readers.toml_reader import TomlReader
    from fileshifter.readers.yaml_reader import YamlReader
    from fileshifter.writers.csv_writer import CsvWriter
    from fileshifter.writers.excel_writer import ExcelWriter
    from fileshifter.writers.json_writer import JsonlWriter, JsonWriter
    from fileshifter.writers.parquet_writer import ParquetWriter
    from fileshifter.writers.sqlite_writer import SqliteWriter
    from fileshifter.writers.toml_writer import TomlWriter
    from fileshifter.writers.yaml_writer import YamlWriter

    for ext, cls in [
        ("csv", CsvReader),
        ("tsv", CsvReader),
        ("json", JsonReader),
        ("jsonl", JsonlReader),
        ("yaml", YamlReader),
        ("yml", YamlReader),
        ("toml", TomlReader),
        ("parquet", ParquetReader),
        ("sqlite", SqliteReader),
        ("db", SqliteReader),
        ("xlsx", ExcelReader),
    ]:
        register_reader(ext, cls)  # type: ignore[arg-type]

    for ext, cls in [
        ("csv", CsvWriter),
        ("tsv", CsvWriter),
        ("json", JsonWriter),
        ("jsonl", JsonlWriter),
        ("yaml", YamlWriter),
        ("yml", YamlWriter),
        ("toml", TomlWriter),
        ("parquet", ParquetWriter),
        ("sqlite", SqliteWriter),
        ("db", SqliteWriter),
        ("xlsx", ExcelWriter),
    ]:
        register_writer(ext, cls)  # type: ignore[arg-type]


_register_all()
