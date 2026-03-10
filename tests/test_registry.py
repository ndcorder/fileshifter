"""Tests for the format registry."""

import pytest

from fileshifter.registry import get_reader, get_writer, supported_formats


class TestRegistry:
    def test_csv_reader(self):
        reader = get_reader("csv")
        assert reader is not None

    def test_csv_writer(self):
        writer = get_writer("csv")
        assert writer is not None

    def test_all_readers_registered(self):
        all_exts = (
            "csv",
            "tsv",
            "json",
            "jsonl",
            "yaml",
            "yml",
            "toml",
            "parquet",
            "sqlite",
            "db",
            "xlsx",
        )
        for ext in all_exts:
            reader = get_reader(ext)
            assert reader is not None, f"No reader for {ext}"

    def test_all_writers_registered(self):
        all_exts = (
            "csv",
            "tsv",
            "json",
            "jsonl",
            "yaml",
            "yml",
            "toml",
            "parquet",
            "sqlite",
            "db",
            "xlsx",
        )
        for ext in all_exts:
            writer = get_writer(ext)
            assert writer is not None, f"No writer for {ext}"

    def test_unknown_reader(self):
        with pytest.raises(ValueError, match="No reader for format"):
            get_reader("xyz")

    def test_unknown_writer(self):
        with pytest.raises(ValueError, match="No writer for format"):
            get_writer("xyz")

    def test_supported_formats(self):
        formats = supported_formats()
        assert "csv" in formats
        assert formats["csv"]["read"] is True
        assert formats["csv"]["write"] is True

    def test_dot_prefix_stripped(self):
        reader = get_reader(".csv")
        assert reader is not None
