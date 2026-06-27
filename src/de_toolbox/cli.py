"""Command-line entry point.

Exposes ad-hoc data engineering utilities. The ``app`` object is registered as
the ``de-toolbox`` console script in pyproject.toml.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path
from typing import TypeVar

import typer

from de_toolbox import __version__
from de_toolbox.connectors.base import Sink, Source
from de_toolbox.connectors.local import (
    CsvSink,
    CsvSource,
    ParquetSink,
    ParquetSource,
)
from de_toolbox.pipelines.pipeline import Pipeline

app = typer.Typer(help="de-toolbox: data engineering utilities.", no_args_is_help=True)

_SOURCES: dict[str, Callable[[Path], Source]] = {".csv": CsvSource, ".parquet": ParquetSource}
_SINKS: dict[str, Callable[[Path], Sink]] = {".csv": CsvSink, ".parquet": ParquetSink}

T = TypeVar("T")


def _resolve(path: Path, registry: Mapping[str, Callable[[Path], T]]) -> T:
    factory = registry.get(path.suffix.lower())
    if factory is None:
        raise typer.BadParameter(f"unsupported file type: {path.suffix!r}")
    return factory(path)


@app.command()
def version() -> None:
    """Print the installed version."""
    typer.echo(__version__)


@app.command()
def convert(src: Path, dst: Path) -> None:
    """Convert between supported formats (CSV/Parquet) by file extension."""
    pipeline = Pipeline(source=_resolve(src, _SOURCES), sink=_resolve(dst, _SINKS))
    frame = pipeline.run()
    typer.echo(f"wrote {frame.height} rows -> {dst}")


if __name__ == "__main__":
    app()
