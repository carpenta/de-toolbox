# de-toolbox

A data engineering toolbox in Python: composable **pipelines/ETL**, **DataFrame
utilities**, pluggable **connectors** (sources/sinks), and **CLI** tools.

## Install

Uses [uv](https://docs.astral.sh/uv/) for environment and dependency management.

```bash
uv sync                # create .venv and install deps (incl. dev group)
uv run de-toolbox --help
```

Optional connector extras: `uv sync --extra s3 --extra parquet`.

## Concepts

- **Connectors** (`de_toolbox.connectors`) — `Source` reads into a Polars
  DataFrame, `Sink` writes one out. Local CSV/Parquet are the reference impls.
- **Transforms** (`de_toolbox.dataframes`) — plain `DataFrame -> DataFrame`
  functions that `compose` into larger ones.
- **Pipeline** (`de_toolbox.pipelines`) — wires one source through an ordered
  list of transforms into one sink.

```python
from de_toolbox import Pipeline
from de_toolbox.connectors import CsvSource, ParquetSink
from de_toolbox.dataframes import drop_nulls, select

Pipeline(
    source=CsvSource("in.csv"),
    sink=ParquetSink("out.parquet"),
    transforms=[drop_nulls(["id"]), select(["id", "value"])],
).run()
```

## CLI

```bash
uv run de-toolbox convert in.csv out.parquet   # format conversion by extension
uv run de-toolbox version
```
