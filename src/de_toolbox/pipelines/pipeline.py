"""The Pipeline primitive: Source -> transforms -> Sink.

A pipeline is intentionally tiny — it wires a single source to a single sink
through an ordered list of transforms. Branching/fan-out is modelled by
composing multiple pipelines rather than complicating this class.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import polars as pl

from de_toolbox.connectors.base import Sink, Source
from de_toolbox.dataframes.transforms import Transform, compose


@dataclass
class Pipeline:
    source: Source
    sink: Sink
    transforms: list[Transform] = field(default_factory=list)

    def transform(self, frame: pl.DataFrame) -> pl.DataFrame:
        """Apply the configured transforms without touching source/sink."""
        return compose(*self.transforms)(frame)

    def run(self) -> pl.DataFrame:
        """Read, transform, write. Returns the written frame for inspection."""
        frame = self.source.read()
        frame = self.transform(frame)
        self.sink.write(frame)
        return frame
