from abc import ABC, abstractmethod
from datetime import UTC, datetime, timedelta

import attrs
from polars import DataFrame

from da_server.data_repository import DataRepository


@attrs.define
class ComputeMetadata:
    """Info about the computation."""

    # Timestamps (UTC)
    compute_start: datetime
    compute_end: datetime

    @property
    def duration(self) -> timedelta:
        return self.compute_end - self.compute_start

    @property
    def age(self) -> timedelta:
        return datetime.now(UTC) - self.compute_start


@attrs.define
class PipelineResult[T](ABC):
    """Some sort of data to present."""

    # More metadata
    title: str
    description: str | None
    # The results
    data: T


@attrs.define
class TabularResult(PipelineResult[DataFrame]):
    """Result in a dataframe."""

    data: DataFrame

    @property
    def shape(self) -> tuple[int, int]:
        return self.data.shape


@attrs.define
class JsonResult(PipelineResult[dict[str, object]]):
    """Result in a JSON-friendly dict."""

    data: dict[str, object]


@attrs.define
class SvgResult(PipelineResult[str]):
    """Rendered SVG as text."""

    data: str


@attrs.define
class PipelineExecution[R: PipelineResult]:
    """Contains both the result and metadata"""

    result: R
    meta: ComputeMetadata


class Pipeline[R: PipelineResult](ABC):
    """Does some sort of processing and produces some sort of result."""

    def __init__(self, data: DataRepository) -> None:
        super().__init__()
        self._data = data  # Allows controlled data access.

    def __call__(self) -> PipelineExecution[R]:
        """Wrap the run."""

        t0 = datetime.now(UTC)
        output = self._run()
        t1 = datetime.now(UTC)

        return PipelineExecution(result=output, meta=ComputeMetadata(t0, t1))

    @abstractmethod
    def _run(self) -> R:
        """Run the pipeline"""
