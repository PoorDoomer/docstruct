from __future__ import annotations

from pathlib import Path

import typer

from .extractor import extract_file

app = typer.Typer(help="Extract validated structures from documents.")


@app.callback()
def main() -> None:
    """Extract validated structures from documents."""


@app.command()
def extract(
    file: Path = typer.Option(..., "--file", help="PDF, TXT, or Markdown document."),
    schema: str = typer.Option("invoice", "--schema", help="Extraction schema name."),
    pretty: bool = typer.Option(True, "--pretty/--compact", help="Pretty-print JSON output."),
) -> None:
    result = extract_file(file, schema)
    typer.echo(result.model_dump_json(indent=2 if pretty else None))
