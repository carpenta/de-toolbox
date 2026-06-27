"""de-toolbox: a data engineering toolbox.

Public surface re-exports the core building blocks so callers can do
``from de_toolbox import Pipeline, Source, Sink``.
"""

from de_toolbox.connectors.base import Sink, Source
from de_toolbox.pipelines.pipeline import Pipeline

__version__ = "0.1.0"

__all__ = ["Pipeline", "Source", "Sink", "__version__"]
