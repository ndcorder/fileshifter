"""Tests for the CLI interface."""

import json

from typer.testing import CliRunner

from fileshifter.cli import app

runner = CliRunner()


class TestCli:
    def test_version(self):
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "fileshifter" in result.output

    def test_help(self):
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "Convert" in result.output or "convert" in result.output

    def test_formats_command(self):
        result = runner.invoke(app, ["formats"])
        assert result.exit_code == 0
        assert "csv" in result.output

    def test_convert_csv_to_json(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        json_path = tmp_path / "data.json"
        csv_path.write_text("name,age\nAlice,30\nBob,25\n")

        result = runner.invoke(app, ["convert", str(csv_path), str(json_path)])
        assert result.exit_code == 0

        data = json.loads(json_path.read_text())
        assert len(data) == 2

    def test_convert_with_flatten(self, tmp_path):
        json_path = tmp_path / "data.json"
        csv_path = tmp_path / "data.csv"
        json_path.write_text(json.dumps([{"name": "Alice", "addr": {"city": "NYC"}}]))

        result = runner.invoke(
            app, ["convert", str(json_path), str(csv_path), "--flatten"]
        )
        assert result.exit_code == 0

    def test_convert_with_columns(self, tmp_path):
        json_path = tmp_path / "data.json"
        csv_path = tmp_path / "data.csv"
        json_path.write_text(json.dumps([{"name": "Alice", "age": 30, "city": "NYC"}]))

        result = runner.invoke(
            app, ["convert", str(json_path), str(csv_path), "--columns", "name,age"]
        )
        assert result.exit_code == 0

    def test_convert_error(self, tmp_path):
        result = runner.invoke(
            app, ["convert", str(tmp_path / "nonexistent.csv"), str(tmp_path / "out.json")]
        )
        assert result.exit_code == 1
