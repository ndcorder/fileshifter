# fileshifter — Project Conventions

## Structure
- Source: `src/fileshifter/`
- Tests: `tests/`
- Entry point: `fileshifter.cli:app` (Typer)

## Coding Style
- Python 3.10+ (use `X | Y` union types, not `Union[X, Y]`)
- Ruff for linting and formatting (line-length 100)
- Type hints on all public functions
- No docstrings on private helpers unless logic is non-obvious
- Prefer `pathlib.Path` over `os.path`

## Commit Format
- `feat:` new features
- `fix:` bug fixes
- `test:` test additions/changes
- `docs:` documentation
- `refactor:` code restructuring
- `chore:` tooling, deps, config

## Test Patterns
- Use `tmp_path` fixture for file I/O tests
- Name test files `test_<module>.py`
- Name test functions `test_<behavior>`
- Integration tests for CLI use `typer.testing.CliRunner`

## Architecture
- Plugin-based: Reader/Writer protocols per format
- Registry maps extensions to reader/writer classes
- Core engine: read → transform → write pipeline
- Streaming via chunked iterators for large files
