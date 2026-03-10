# Changelog

All notable changes to fileshifter will be documented in this file.

## [0.1.0] - 2026-03-10

Initial release of fileshifter — a fast CLI tool for converting between structured data formats.

### New Features

- **Format conversion between 9 formats**: Convert seamlessly between CSV, TSV, JSON, JSONL, YAML, TOML, Parquet, SQLite, and Excel (.xlsx). All formats support both reading and writing.

- **Automatic format detection**: Input and output formats are inferred from file extensions — just run `fileshifter data.csv data.json` and it works.

- **Schema inference with type coercion**: Column types (int, float, bool, datetime, string) are automatically detected from your data and applied during conversion. For example, CSV string columns become properly typed Parquet columns.

- **Nested structure flattening**: Convert nested JSON/YAML to flat formats like CSV using dot-notation with `--flatten`. Nested keys become `address.city`, `address.zip`, etc.

- **Column selection**: Pick only the columns you need with `--columns name,email` — no need to convert everything.

- **jq-style filtering**: Extract nested data during conversion with `--filter '.results[]'` to pull arrays out of wrapper objects.

- **SQLite support**: Read from and write to SQLite databases with `--table` to specify the table name. Single-table databases are auto-detected.

- **Excel sheet selection**: Target specific sheets with `--sheet Sales` when reading or writing Excel files.

- **Stdin support**: Pipe data in with `-` as the input path for streaming workflows like `cat data.jsonl | fileshifter - out.parquet`.

- **Python API**: Use `from fileshifter import convert` to embed conversions directly in your scripts and notebooks.

- **Format listing**: Run `fileshifter formats` to see all supported formats and their read/write capabilities.

### Security & Reliability

- SQLite identifiers are sanitized to prevent SQL injection from untrusted data
- Database connections and Excel workbooks are properly closed on all code paths (including errors)
- TOML output correctly escapes special characters in keys and values

### Developer Experience

- 81 tests with 86% code coverage
- Ruff linting and formatting enforced
- GitHub Actions CI for Python 3.10–3.13
- Type hints throughout the codebase
