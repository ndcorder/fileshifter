# fileshifter — Implementation Plan

## Architecture

```
src/fileshifter/
├── __init__.py          # version, public convert() API
├── cli.py               # Typer CLI app
├── protocols.py         # Reader/Writer protocols
├── registry.py          # Format registry (extension → reader/writer)
├── engine.py            # Core pipeline: read → transform → write
├── transforms.py        # Flatten, filter, column selection
├── schema.py            # Type inference from data
├── readers/
│   ├── __init__.py
│   ├── csv_reader.py    # CSV + TSV
│   ├── json_reader.py   # JSON + JSONL
│   ├── yaml_reader.py   # YAML
│   ├── toml_reader.py   # TOML
│   ├── parquet_reader.py
│   ├── sqlite_reader.py
│   └── excel_reader.py
└── writers/
    ├── __init__.py
    ├── csv_writer.py     # CSV + TSV
    ├── json_writer.py    # JSON + JSONL
    ├── yaml_writer.py    # YAML
    ├── toml_writer.py    # TOML
    ├── parquet_writer.py
    ├── sqlite_writer.py
    └── excel_writer.py
```

## Implementation Order

### Step 1: Core protocols and registry
- Define `Reader` and `Writer` protocols in `protocols.py`
- Reader: `read(path) -> Iterator[dict]` with optional chunking
- Writer: `write(records: Iterator[dict], path)`
- Build `registry.py` mapping extensions to reader/writer classes

### Step 2: Schema inference
- `schema.py`: Scan N records, infer column types (int, float, bool, str, datetime)
- Used by writers that need typed columns (Parquet, SQLite)

### Step 3: CSV reader/writer
- Read CSV/TSV with auto-dialect detection
- Write CSV/TSV with configurable delimiter
- Streaming support via chunked iteration

### Step 4: JSON reader/writer
- JSON: read full file as list of records or single object
- JSONL: line-by-line streaming
- Write JSON (pretty) and JSONL

### Step 5: YAML reader/writer
- Read YAML (list of dicts or single dict → one-record list)
- Write YAML

### Step 6: TOML reader/writer
- Read TOML (stdlib tomllib in 3.11+, tomli fallback for 3.10)
- Write TOML (tomli_w or manual)

### Step 7: Parquet reader/writer
- Read via pyarrow
- Write via pyarrow with schema from inference

### Step 8: SQLite reader/writer
- Read from table (--table flag required)
- Write to table (auto-create from schema)

### Step 9: Excel reader/writer
- Read via openpyxl
- Write via openpyxl with optional --sheet name

### Step 10: Transforms
- `--flatten`: Flatten nested dicts with dot notation
- `--columns`: Select subset of columns
- `--filter`: Basic jq-style path extraction (e.g., `.results[]`)

### Step 11: Engine
- `engine.py`: Wire reader → transforms → writer
- Handle stdin (`-` as input path)

### Step 12: CLI
- Typer app with positional args: INPUT OUTPUT
- Options: --flatten, --columns, --filter, --table, --sheet
- Format override: --input-format, --output-format
- Rich output for errors and progress

### Step 13: Public API
- `fileshifter.convert(input, output, **options)` in `__init__.py`

## Key Decisions
- Records are `dict[str, Any]` — universal interchange format
- Streaming: readers yield dicts; writers consume iterators
- TOML write: use tomli_w if available, else manual serialization
- stdin support: read from sys.stdin when input is "-"
- Format detection: extension-based primary, content sniffing secondary
