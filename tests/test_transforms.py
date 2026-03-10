"""Tests for transforms."""

from fileshifter.transforms import apply_filter, flatten_record, flatten_records, select_columns


class TestFlatten:
    def test_flat_record(self):
        record = {"name": "Alice", "age": 30}
        assert flatten_record(record) == {"name": "Alice", "age": 30}

    def test_nested_record(self):
        record = {"name": "Alice", "address": {"city": "NYC", "zip": "10001"}}
        result = flatten_record(record)
        assert result == {"name": "Alice", "address.city": "NYC", "address.zip": "10001"}

    def test_deep_nested(self):
        record = {"a": {"b": {"c": 1}}}
        assert flatten_record(record) == {"a.b.c": 1}

    def test_with_list(self):
        record = {"tags": ["a", "b"]}
        result = flatten_record(record)
        assert result == {"tags[0]": "a", "tags[1]": "b"}

    def test_custom_separator(self):
        record = {"a": {"b": 1}}
        assert flatten_record(record, separator="_") == {"a_b": 1}


class TestFlattenRecords:
    def test_iterator(self):
        records = [{"a": {"b": 1}}, {"a": {"b": 2}}]
        result = list(flatten_records(iter(records)))
        assert result == [{"a.b": 1}, {"a.b": 2}]


class TestSelectColumns:
    def test_basic(self):
        records = [{"name": "Alice", "age": 30, "city": "NYC"}]
        result = list(select_columns(iter(records), ["name", "age"]))
        assert result == [{"name": "Alice", "age": 30}]

    def test_missing_column(self):
        records = [{"name": "Alice"}]
        result = list(select_columns(iter(records), ["name", "missing"]))
        assert result == [{"name": "Alice", "missing": None}]


class TestApplyFilter:
    def test_extract_key(self):
        records = [{"results": [{"id": 1}, {"id": 2}]}]
        result = list(apply_filter(iter(records), ".results"))
        assert result == [{"id": 1}, {"id": 2}]

    def test_extract_key_with_brackets(self):
        records = [{"results": [{"id": 1}]}]
        result = list(apply_filter(iter(records), ".results[]"))
        assert result == [{"id": 1}]

    def test_nested_path(self):
        records = [{"data": {"items": [{"x": 1}]}}]
        result = list(apply_filter(iter(records), ".data.items"))
        assert result == [{"x": 1}]

    def test_scalar_value(self):
        records = [{"name": "Alice"}]
        result = list(apply_filter(iter(records), ".name"))
        assert result == [{"value": "Alice"}]

    def test_invalid_filter(self):
        import pytest

        with pytest.raises(ValueError, match="Filter must start with '.'"):
            list(apply_filter(iter([{}]), "invalid"))
