"""Tests for schema inference."""

from fileshifter.schema import coerce_records, coerce_value, infer_schema, infer_type


class TestInferType:
    def test_all_ints(self):
        assert infer_type(["1", "2", "3"]) == "int"

    def test_all_floats(self):
        assert infer_type(["1.5", "2.3", "3.0"]) == "float"

    def test_mixed_int_float(self):
        assert infer_type(["1", "2.5", "3"]) == "float"

    def test_all_bools(self):
        assert infer_type(["true", "false", "True"]) == "bool"

    def test_all_strings(self):
        assert infer_type(["hello", "world"]) == "str"

    def test_datetime(self):
        assert infer_type(["2024-01-01", "2024-12-31"]) == "datetime"

    def test_empty(self):
        assert infer_type([]) == "str"

    def test_with_none(self):
        assert infer_type([None, "1", "2"]) == "int"

    def test_native_ints(self):
        assert infer_type([1, 2, 3]) == "int"

    def test_native_bools(self):
        assert infer_type([True, False]) == "bool"

    def test_native_floats(self):
        assert infer_type([1.5, 2.3]) == "float"


class TestInferSchema:
    def test_basic(self):
        records = [
            {"name": "Alice", "age": "30", "active": "true"},
            {"name": "Bob", "age": "25", "active": "false"},
        ]
        schema = infer_schema(records)
        assert schema["name"] == "str"
        assert schema["age"] == "int"
        assert schema["active"] == "bool"

    def test_empty_records(self):
        assert infer_schema([]) == {}


class TestCoerceValue:
    def test_int(self):
        assert coerce_value("42", "int") == 42

    def test_float(self):
        assert coerce_value("3.14", "float") == 3.14

    def test_bool(self):
        assert coerce_value("true", "bool") is True
        assert coerce_value("false", "bool") is False

    def test_none(self):
        assert coerce_value(None, "int") is None
        assert coerce_value("", "int") is None

    def test_str(self):
        assert coerce_value("hello", "str") == "hello"


class TestCoerceRecords:
    def test_basic(self):
        records = [{"name": "Alice", "age": "30"}]
        schema = {"name": "str", "age": "int"}
        result = coerce_records(records, schema)
        assert result == [{"name": "Alice", "age": 30}]
