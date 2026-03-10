"""CLI interface for fileshifter using Typer."""

from __future__ import annotations

from typing import Optional

import typer
from rich.console import Console

from fileshifter import __version__
from fileshifter.engine import convert
from fileshifter.registry import supported_formats

app = typer.Typer(
    name="fileshifter",
    help="Convert between CSV, JSON, YAML, TOML, Parquet, SQLite, and Excel.",
    add_completion=False,
    invoke_without_command=True,
)
console = Console(stderr=True)


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: Optional[bool] = typer.Option(
        None, "--version", "-v", help="Show version and exit", is_eager=True
    ),
) -> None:
    """Convert between CSV, JSON, YAML, TOML, Parquet, SQLite, and Excel."""
    if version:
        typer.echo(f"fileshifter {__version__}")
        raise typer.Exit()
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())
        raise typer.Exit()


@app.command("convert", hidden=False)
def convert_cmd(
    input_path: str = typer.Argument(..., help="Input file path (use '-' for stdin)"),
    output_path: str = typer.Argument(..., help="Output file path"),
    input_format: Optional[str] = typer.Option(
        None, "--input-format", "-i", help="Input format (auto-detected from extension)"
    ),
    output_format: Optional[str] = typer.Option(
        None, "--output-format", "-o", help="Output format (auto-detected from extension)"
    ),
    flatten: bool = typer.Option(False, "--flatten", "-f", help="Flatten nested structures"),
    columns: Optional[str] = typer.Option(
        None, "--columns", "-c", help="Comma-separated list of columns to select"
    ),
    filter_expr: Optional[str] = typer.Option(
        None, "--filter", help="jq-style filter expression (e.g., '.results[]')"
    ),
    table: Optional[str] = typer.Option(
        None, "--table", "-t", help="Table name for SQLite read/write"
    ),
    sheet: Optional[str] = typer.Option(
        None, "--sheet", "-s", help="Sheet name for Excel read/write"
    ),
) -> None:
    """Convert INPUT_PATH to OUTPUT_PATH, auto-detecting formats."""
    column_list = [c.strip() for c in columns.split(",")] if columns else None

    try:
        convert(
            input_path=input_path,
            output_path=output_path,
            input_format=input_format,
            output_format=output_format,
            flatten=flatten,
            columns=column_list,
            filter_expr=filter_expr,
            table=table,
            sheet=sheet,
        )
        console.print(f"[green]✓[/green] Converted {input_path} → {output_path}")
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(code=1) from None


@app.command("formats")
def list_formats() -> None:
    """List all supported formats and their capabilities."""
    formats = supported_formats()
    console.print("\n[bold]Supported formats:[/bold]\n")
    for ext, caps in formats.items():
        r = "[green]✓[/green]" if caps["read"] else "[red]✗[/red]"
        w = "[green]✓[/green]" if caps["write"] else "[red]✗[/red]"
        console.print(f"  .{ext:<10} read: {r}  write: {w}")
    console.print()
