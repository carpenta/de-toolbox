"""Local-filesystem connectors for CSV and Parquet.

These are the reference implementations of the Source/Sink protocols. New
connectors (S3, Postgres, BigQuery, ...) should mirror this shape: a small
dataclass holding location + options, with ``read``/``write`` methods.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import polars as pl


@dataclass
class CsvSource:
    path: Path
    options: dict[str, Any] = field(default_factory=dict)

    def read(self) -> pl.DataFrame:
        return pl.read_csv(self.path, **self.options)


@dataclass
class CsvSink:
    path: Path
    options: dict[str, Any] = field(default_factory=dict)

    def write(self, frame: pl.DataFrame) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        frame.write_csv(self.path, **self.options)


@dataclass
class ParquetSource:
    path: Path
    options: dict[str, Any] = field(default_factory=dict)

    def read(self) -> pl.DataFrame:
        return pl.read_parquet(self.path, **self.options)


@dataclass
class ParquetSink:
    path: Path
    options: dict[str, Any] = field(default_factory=dict)

    def write(self, frame: pl.DataFrame) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        frame.write_parquet(self.path, **self.options)
