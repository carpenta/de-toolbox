"""Connector protocols.

A ``Source`` produces a DataFrame; a ``Sink`` consumes one. Every concrete
connector (local files, object stores, databases) implements one or both of
these so pipelines stay decoupled from where data lives.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

import polars as pl


@runtime_checkable
class Source(Protocol):
    """Anything that can be read into a Polars DataFrame."""

    def read(self) -> pl.DataFrame: ...


@runtime_checkable
class Sink(Protocol):
    """Anything a Polars DataFrame can be written to."""

    def write(self, frame: pl.DataFrame) -> None: ...
