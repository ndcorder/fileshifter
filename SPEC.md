# fileshifter — Project Specification

**5. fileshifter**

*Convert between CSV, JSON, YAML, TOML, Parquet, SQLite, and Excel from
the command line.*

  --------------------- -------------------------------------------------
  **Language**          Python 3.10+

  **Distribution**      PyPI (pip install fileshifter)

  **Build Time**        5--7 days

  **License**           MIT

  **Category**          Developer Tooling / Data Conversion
  --------------------- -------------------------------------------------

**Problem**

Developers constantly convert between data formats using ad-hoc scripts,
jq one-liners, and pandas snippets. MarkItDown (86K+ stars) proved
massive demand for file conversion but only targets Markdown output. No
polished CLI handles bidirectional conversion between the most common
structured data formats with schema inference and streaming support.

**Solution**

A fast CLI tool that auto-detects input format, infers schema, and
converts to any supported output format. Handles large files via
streaming, supports nested structures with configurable flattening, and
provides a Python API for programmatic use.

**Core Features**

- **Format auto-detection:** Infers input format from file extension and
  content sniffing. Supports CSV, TSV, JSON, JSONL, YAML, TOML, Parquet,
  SQLite, and Excel.

- **Schema inference:** Detects column types from data and applies them
  during conversion (e.g., CSV string columns become typed Parquet
  columns).

- **Streaming mode:** Processes files larger than memory using chunked
  reads. Especially important for CSV-to-Parquet and JSONL pipelines.

- **Nested structure handling:** Configurable flattening for JSON/YAML
  nested objects when targeting flat formats like CSV. Supports
  dot-notation and array explosion.

- **Filter and transform:** Basic jq-style filtering (--filter
  '.results[]') and column selection (--columns name,email) during
  conversion.

- **Python API:** Programmatic convert() function for embedding in
  scripts and notebooks.

**Technical Architecture**

Plugin-based architecture with a Reader and Writer protocol for each
format. Core engine creates a lazy iterator of typed records from
Reader, applies optional transforms, and feeds to Writer. Parquet
support via pyarrow. Excel via openpyxl. SQLite via stdlib sqlite3. All
other formats use stdlib or pure Python parsers.

**CLI / API Surface**

> fileshifter data.csv data.json # auto-detect, convert
>
> fileshifter data.json data.parquet # JSON to Parquet with type
> inference
>
> fileshifter data.csv data.xlsx --sheet Sales # CSV to Excel with
> sheet name
>
> fileshifter data.json data.csv --flatten # flatten nested JSON
>
> fileshifter data.db data.csv --table users # SQLite table to CSV
>
> cat stream.jsonl | fileshifter - out.parquet # stdin streaming

**Key Dependencies**

- pyarrow (Parquet)

- openpyxl (Excel)

- pyyaml

- typer

- rich

**Scope Boundaries**

**In scope:** Bidirectional conversion between CSV, TSV, JSON, JSONL,
YAML, TOML, Parquet, SQLite, and Excel. Schema inference. Streaming.
Basic filtering.

**Out of scope:** PDF, HTML, Markdown, or image conversion. Complex ETL
pipelines. Database-to-database sync. XML support (intentionally
excluded due to complexity).

**Success Criteria**

- Correct round-trip conversion for all format pairs where lossless
  conversion is possible

- Handles 1GB+ CSV files without OOM via streaming

- Published on PyPI with benchmarks in README