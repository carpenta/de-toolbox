"""Reusable DataFrame transforms.

A ``Transform`` is just ``Callable[[pl.DataFrame], pl.DataFrame]``. Keeping
transforms as plain functions (no shared state) means they compose freely and
are trivial to unit-test in isolation.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable

import polars as pl

Transform = Callable[[pl.DataFrame], pl.DataFrame]


def drop_nulls(columns: Iterable[str] | None = None) -> Transform:
    """Drop rows with nulls, optionally restricted to ``columns``."""
    cols = list(columns) if columns is not None else None

    def _apply(frame: pl.DataFrame) -> pl.DataFrame:
        return frame.drop_nulls(subset=cols)

    return _apply


def rename(mapping: dict[str, str]) -> Transform:
    """Rename columns according to ``mapping``."""

    def _apply(frame: pl.DataFrame) -> pl.DataFrame:
        return frame.rename(mapping)

    return _apply


def select(columns: Iterable[str]) -> Transform:
    """Keep only ``columns``, in the given order."""
    cols = list(columns)

    def _apply(frame: pl.DataFrame) -> pl.DataFrame:
        return frame.select(cols)

    return _apply


def compose(*transforms: Transform) -> Transform:
    """Chain transforms left-to-right into a single transform."""

    def _apply(frame: pl.DataFrame) -> pl.DataFrame:
        for transform in transforms:
            frame = transform(frame)
        return frame

    return _apply
