from pathlib import Path

import polars as pl

from de_toolbox.connectors.local import CsvSink, CsvSource
from de_toolbox.dataframes.transforms import compose, drop_nulls, select
from de_toolbox.pipelines.pipeline import Pipeline


def test_pipeline_read_transform_write(tmp_path: Path) -> None:
    src = tmp_path / "in.csv"
    dst = tmp_path / "out.csv"
    pl.DataFrame({"a": [1, 2, None], "b": ["x", "y", "z"]}).write_csv(src)

    pipeline = Pipeline(
        source=CsvSource(src),
        sink=CsvSink(dst),
        transforms=[drop_nulls(["a"]), select(["a"])],
    )
    result = pipeline.run()

    assert result.columns == ["a"]
    assert result.height == 2
    assert pl.read_csv(dst).to_dict(as_series=False) == {"a": [1, 2]}


def test_compose_applies_in_order() -> None:
    frame = pl.DataFrame({"a": [None, 1], "b": [10, 20]})
    transform = compose(drop_nulls(), select(["b"]))
    assert transform(frame).to_dict(as_series=False) == {"b": [20]}
