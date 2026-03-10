"""Integration tests for format conversions."""

import json
import sqlite3

import pytest
import yaml

from fileshifter import convert

SAMPLE_RECORDS = [
    {"name": "Alice", "age": "30", "city": "New York"},
    {"name": "Bob", "age": "25", "city": "London"},
    {"name": "Charlie", "age": "35", "city": "Tokyo"},
]


def write_csv(path, records):
    import csv

    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def write_json(path, records):
    with open(path, "w") as f:
        json.dump(records, f)


def read_csv(path):
    import csv

    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    with open(path) as f:
        return json.load(f)


class TestCsvToJson:
    def test_basic(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        json_path = tmp_path / "data.json"
        write_csv(csv_path, SAMPLE_RECORDS)

        convert(csv_path, json_path)

        result = read_json(json_path)
        assert len(result) == 3
        assert result[0]["name"] == "Alice"

    def test_tsv(self, tmp_path):
        tsv_path = tmp_path / "data.tsv"
        json_path = tmp_path / "data.json"

        import csv

        with open(tsv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "age"], delimiter="\t")
            writer.writeheader()
            writer.writerow({"name": "Alice", "age": "30"})

        convert(tsv_path, json_path)
        result = read_json(json_path)
        assert result[0]["name"] == "Alice"


class TestJsonToCsv:
    def test_basic(self, tmp_path):
        json_path = tmp_path / "data.json"
        csv_path = tmp_path / "data.csv"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, csv_path)

        result = read_csv(csv_path)
        assert len(result) == 3
        assert result[0]["name"] == "Alice"


class TestJsonToParquet:
    def test_basic(self, tmp_path):
        json_path = tmp_path / "data.json"
        parquet_path = tmp_path / "data.parquet"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, parquet_path)

        # Read back via parquet reader
        from fileshifter.readers.parquet_reader import ParquetReader

        reader = ParquetReader()
        result = list(reader.read(parquet_path))
        assert len(result) == 3
        assert result[0]["name"] == "Alice"


class TestParquetToCsv:
    def test_roundtrip(self, tmp_path):
        json_path = tmp_path / "data.json"
        parquet_path = tmp_path / "data.parquet"
        csv_path = tmp_path / "data.csv"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, parquet_path)
        convert(parquet_path, csv_path)

        result = read_csv(csv_path)
        assert len(result) == 3
        assert result[0]["name"] == "Alice"


class TestJsonToYaml:
    def test_basic(self, tmp_path):
        json_path = tmp_path / "data.json"
        yaml_path = tmp_path / "data.yaml"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, yaml_path)

        with open(yaml_path) as f:
            result = yaml.safe_load(f)
        assert len(result) == 3
        assert result[0]["name"] == "Alice"


class TestYamlToJson:
    def test_basic(self, tmp_path):
        yaml_path = tmp_path / "data.yaml"
        json_path = tmp_path / "data.json"

        with open(yaml_path, "w") as f:
            yaml.dump(SAMPLE_RECORDS, f)

        convert(yaml_path, json_path)
        result = read_json(json_path)
        assert len(result) == 3


class TestJsonToToml:
    def test_single_record(self, tmp_path):
        json_path = tmp_path / "data.json"
        toml_path = tmp_path / "data.toml"

        with open(json_path, "w") as f:
            json.dump([{"name": "Alice", "age": 30}], f)

        convert(json_path, toml_path)
        assert toml_path.exists()
        content = toml_path.read_text()
        assert "Alice" in content


class TestTomlToJson:
    def test_basic(self, tmp_path):
        toml_path = tmp_path / "data.toml"
        json_path = tmp_path / "data.json"

        toml_path.write_text('name = "Alice"\nage = 30\n')

        convert(toml_path, json_path)
        result = read_json(json_path)
        assert len(result) == 1
        assert result[0]["name"] == "Alice"


class TestJsonToSqlite:
    def test_basic(self, tmp_path):
        json_path = tmp_path / "data.json"
        db_path = tmp_path / "data.db"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, db_path, table="users")

        conn = sqlite3.connect(str(db_path))
        cursor = conn.execute("SELECT * FROM users")
        rows = cursor.fetchall()
        conn.close()
        assert len(rows) == 3


class TestSqliteToJson:
    def test_basic(self, tmp_path):
        db_path = tmp_path / "data.db"
        json_path = tmp_path / "data.json"

        conn = sqlite3.connect(str(db_path))
        conn.execute("CREATE TABLE users (name TEXT, age INTEGER)")
        conn.execute("INSERT INTO users VALUES ('Alice', 30)")
        conn.execute("INSERT INTO users VALUES ('Bob', 25)")
        conn.commit()
        conn.close()

        convert(db_path, json_path, table="users")
        result = read_json(json_path)
        assert len(result) == 2
        assert result[0]["name"] == "Alice"


class TestJsonToExcel:
    def test_basic(self, tmp_path):
        json_path = tmp_path / "data.json"
        xlsx_path = tmp_path / "data.xlsx"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, xlsx_path)
        assert xlsx_path.exists()

    def test_with_sheet_name(self, tmp_path):
        json_path = tmp_path / "data.json"
        xlsx_path = tmp_path / "data.xlsx"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, xlsx_path, sheet="Sales")

        from openpyxl import load_workbook

        wb = load_workbook(xlsx_path)
        assert "Sales" in wb.sheetnames
        wb.close()


class TestExcelToJson:
    def test_basic(self, tmp_path):
        json_path = tmp_path / "input.json"
        xlsx_path = tmp_path / "data.xlsx"
        out_json = tmp_path / "output.json"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, xlsx_path)
        convert(xlsx_path, out_json)

        result = read_json(out_json)
        assert len(result) == 3
        assert result[0]["name"] == "Alice"


class TestJsonl:
    def test_json_to_jsonl(self, tmp_path):
        json_path = tmp_path / "data.json"
        jsonl_path = tmp_path / "data.jsonl"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, jsonl_path)

        lines = jsonl_path.read_text().strip().split("\n")
        assert len(lines) == 3
        assert json.loads(lines[0])["name"] == "Alice"

    def test_jsonl_to_json(self, tmp_path):
        jsonl_path = tmp_path / "data.jsonl"
        json_path = tmp_path / "data.json"

        with open(jsonl_path, "w") as f:
            for record in SAMPLE_RECORDS:
                f.write(json.dumps(record) + "\n")

        convert(jsonl_path, json_path)
        result = read_json(json_path)
        assert len(result) == 3


class TestTransformOptions:
    def test_flatten(self, tmp_path):
        json_path = tmp_path / "data.json"
        csv_path = tmp_path / "data.csv"

        nested = [{"name": "Alice", "address": {"city": "NYC", "zip": "10001"}}]
        write_json(json_path, nested)

        convert(json_path, csv_path, flatten=True)

        result = read_csv(csv_path)
        assert "address.city" in result[0]
        assert result[0]["address.city"] == "NYC"

    def test_columns(self, tmp_path):
        json_path = tmp_path / "data.json"
        csv_path = tmp_path / "data.csv"
        write_json(json_path, SAMPLE_RECORDS)

        convert(json_path, csv_path, columns=["name", "city"])

        result = read_csv(csv_path)
        assert list(result[0].keys()) == ["name", "city"]

    def test_filter(self, tmp_path):
        json_path = tmp_path / "data.json"
        out_path = tmp_path / "out.json"

        data = [{"results": [{"id": 1}, {"id": 2}]}]
        write_json(json_path, data)

        convert(json_path, out_path, filter_expr=".results[]")

        result = read_json(out_path)
        assert len(result) == 2
        assert result[0]["id"] == 1


class TestCsvToParquet:
    def test_basic(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        parquet_path = tmp_path / "data.parquet"
        write_csv(csv_path, SAMPLE_RECORDS)

        convert(csv_path, parquet_path)

        from fileshifter.readers.parquet_reader import ParquetReader

        reader = ParquetReader()
        result = list(reader.read(parquet_path))
        assert len(result) == 3
        assert result[0]["name"] == "Alice"

    def test_type_inference(self, tmp_path):
        """Spec: CSV string columns become typed Parquet columns."""
        csv_path = tmp_path / "typed.csv"
        parquet_path = tmp_path / "typed.parquet"
        csv_path.write_text("name,age,score\nAlice,30,95.5\nBob,25,88.0\n")

        convert(csv_path, parquet_path)

        import pyarrow as pa
        import pyarrow.parquet as pq

        table = pq.read_table(parquet_path)
        schema = table.schema
        # age should be inferred as int, score as float
        assert schema.field("age").type == pa.int64()
        assert schema.field("score").type == pa.float64()
        assert schema.field("name").type == pa.string()


class TestCsvToYaml:
    def test_basic(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        yaml_path = tmp_path / "data.yaml"
        write_csv(csv_path, SAMPLE_RECORDS)

        convert(csv_path, yaml_path)

        with open(yaml_path) as f:
            result = yaml.safe_load(f)
        assert len(result) == 3
        assert result[0]["name"] == "Alice"


class TestYamlToCsv:
    def test_basic(self, tmp_path):
        yaml_path = tmp_path / "data.yaml"
        csv_path = tmp_path / "data.csv"

        with open(yaml_path, "w") as f:
            yaml.dump(SAMPLE_RECORDS, f)

        convert(yaml_path, csv_path)
        result = read_csv(csv_path)
        assert len(result) == 3
        assert result[0]["name"] == "Alice"


class TestCsvToSqlite:
    def test_basic(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        db_path = tmp_path / "data.db"
        write_csv(csv_path, SAMPLE_RECORDS)

        convert(csv_path, db_path, table="people")

        conn = sqlite3.connect(str(db_path))
        cursor = conn.execute("SELECT * FROM people")
        rows = cursor.fetchall()
        conn.close()
        assert len(rows) == 3


class TestJsonlToParquet:
    def test_basic(self, tmp_path):
        jsonl_path = tmp_path / "data.jsonl"
        parquet_path = tmp_path / "data.parquet"

        with open(jsonl_path, "w") as f:
            for record in SAMPLE_RECORDS:
                f.write(json.dumps(record) + "\n")

        convert(jsonl_path, parquet_path)

        from fileshifter.readers.parquet_reader import ParquetReader

        reader = ParquetReader()
        result = list(reader.read(parquet_path))
        assert len(result) == 3


class TestSqliteAutoDetectTable:
    def test_single_table(self, tmp_path):
        """When only one table exists, auto-detect it without --table."""
        db_path = tmp_path / "data.db"
        json_path = tmp_path / "data.json"

        conn = sqlite3.connect(str(db_path))
        conn.execute("CREATE TABLE users (name TEXT, age INTEGER)")
        conn.execute("INSERT INTO users VALUES ('Alice', 30)")
        conn.commit()
        conn.close()

        convert(db_path, json_path)
        result = read_json(json_path)
        assert len(result) == 1
        assert result[0]["name"] == "Alice"

    def test_multiple_tables_requires_flag(self, tmp_path):
        """Multiple tables should raise error without --table."""
        db_path = tmp_path / "data.db"

        conn = sqlite3.connect(str(db_path))
        conn.execute("CREATE TABLE users (name TEXT)")
        conn.execute("CREATE TABLE orders (id INTEGER)")
        conn.commit()
        conn.close()

        with pytest.raises(ValueError, match="Multiple tables"):
            convert(db_path, tmp_path / "out.json")


class TestResourceSafety:
    def test_sqlite_reader_closes_on_error(self, tmp_path):
        """Connection should be closed even if table doesn't exist."""
        db_path = tmp_path / "data.db"
        conn = sqlite3.connect(str(db_path))
        conn.execute("CREATE TABLE other (x TEXT)")
        conn.commit()
        conn.close()

        with pytest.raises(ValueError, match="not found"):
            list(
                __import__("fileshifter.readers.sqlite_reader", fromlist=["SqliteReader"])
                .SqliteReader()
                .read(db_path, table="nonexistent")
            )

    def test_excel_reader_closes_on_missing_sheet(self, tmp_path):
        """Workbook should be closed when sheet doesn't exist."""
        json_path = tmp_path / "data.json"
        xlsx_path = tmp_path / "data.xlsx"
        write_json(json_path, SAMPLE_RECORDS)
        convert(json_path, xlsx_path)

        from fileshifter.readers.excel_reader import ExcelReader

        with pytest.raises(ValueError, match="not found"):
            list(ExcelReader().read(xlsx_path, sheet="Nonexistent"))


class TestEdgeCases:
    def test_unknown_input_format(self, tmp_path):
        with pytest.raises(ValueError, match="No reader"):
            convert(tmp_path / "data.xyz", tmp_path / "out.json")

    def test_unknown_output_format(self, tmp_path):
        json_path = tmp_path / "data.json"
        write_json(json_path, SAMPLE_RECORDS)
        with pytest.raises(ValueError, match="No writer"):
            convert(json_path, tmp_path / "out.xyz")

    def test_format_override(self, tmp_path):
        # Write JSON but give it a .txt extension, use format override
        txt_path = tmp_path / "data.txt"
        csv_path = tmp_path / "data.csv"
        write_json(txt_path, SAMPLE_RECORDS)

        convert(txt_path, csv_path, input_format="json")

        result = read_csv(csv_path)
        assert len(result) == 3
