# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`de-toolbox` is a Python data engineering toolbox: composable ETL pipelines, DataFrame utilities, pluggable connectors, and CLI tools. It is an installable package (`src/` layout) built on **Polars** for tabular data and **Typer** for the CLI. Requires Python >=3.11.

## Environment & Commands

Dependency/venv management uses **uv** (`pyproject.toml` + `[dependency-groups].dev`). uv may not be installed yet — install it (`brew install uv` / `curl -LsSf https://astral.sh/uv/install.sh | sh`) or fall back to a manual venv + `pip install -e .`.

```bash
uv sync                          # create .venv, install runtime + dev deps
uv run pytest                    # full test suite
uv run pytest tests/test_pipeline.py::test_compose_applies_in_order   # single test
uv run ruff check src tests      # lint
uv run ruff format src tests     # format
uv run mypy                      # type-check (strict; files=["src"] per pyproject)
uv run de-toolbox --help         # exercise the CLI
```

Connector extras are optional and opt-in: `uv sync --extra s3 --extra parquet`.

mypy runs in **strict** mode — new code must be fully typed (this is enforced, not advisory). ruff lint selects `E,F,I,UP,B`.

CI (`.github/workflows/ci.yml`) runs these same checks — `ruff check`, `ruff format --check`, `mypy`, `pytest` — on every push/PR across Python 3.11/3.12/3.13. Run them locally before pushing; a code change that isn't `ruff format`-clean will fail CI.

## Architecture

Three layers compose into a pipeline. The dependency direction is strict: `pipelines` depends on `connectors` + `dataframes`; those two never import `pipelines`.

- **Connectors** (`src/de_toolbox/connectors/`) — `base.py` defines two `runtime_checkable` Protocols: `Source.read() -> pl.DataFrame` and `Sink.write(frame) -> None`. `local.py` holds the reference implementations (`CsvSource/Sink`, `ParquetSource/Sink`) as small dataclasses of `path` + `options`. **New connectors (S3, Postgres, BigQuery, ...) mirror that dataclass shape and satisfy the protocol structurally — no base class to inherit.**

- **DataFrame transforms** (`src/de_toolbox/dataframes/transforms.py`) — a `Transform` is just `Callable[[pl.DataFrame], pl.DataFrame]`. Transforms are stateless plain functions (`drop_nulls`, `rename`, `select`) returned by factory functions, and `compose(*transforms)` chains them left-to-right. Add new transforms as functions here, not methods.

- **Pipeline** (`src/de_toolbox/pipelines/pipeline.py`) — a `Pipeline` dataclass wires one `Source` → ordered `transforms` → one `Sink`; `run()` does read→transform→write and returns the frame. Intentionally single-source/single-sink: model fan-out/branching by composing multiple pipelines, not by extending this class.

The CLI (`cli.py`) is the `de-toolbox` console script (registered in `pyproject.toml [project.scripts]`). It resolves connectors by file extension via the `_SOURCES`/`_SINKS` registries and `_resolve()`; adding a format means adding a connector and registering its extension.

## Conventions

- Every module starts with `from __future__ import annotations`; the package ships `py.typed`.
- Public building blocks are re-exported from package `__init__` files (`from de_toolbox import Pipeline, Source, Sink`).
- Tests use pytest with `tmp_path`; round-trip a pipeline through real files rather than mocking the connectors.
