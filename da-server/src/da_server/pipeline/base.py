from abc import ABC, abstractmethod
from datetime import UTC, datetime, timedelta

import attrs
import numpy as np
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
        """How long time the computation did take."""
        return self.compute_end - self.compute_start

    @property
    def duration_str(self) -> str:
        """Formatted string."""
        sec = self.duration.total_seconds()

        if sec <= 1:
            return f"{sec:.3f}s"

        return f"{sec:.0f}s"

    @property
    def age(self) -> timedelta:
        """How long ago was the computation started."""
        return datetime.now(UTC) - self.compute_start


@attrs.define
class PipelineResult[T](ABC):
    """Some sort of data to present."""

    # The results
    data: T
    # More metadata
    title: str
    description: str | None = None


@attrs.define
class TabularResult(PipelineResult[DataFrame]):
    """Result in a dataframe."""

    data: DataFrame

    @property
    def shape(self) -> tuple[int, int]:
        """Simply the shape of the dataframe."""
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
class NumpyResult(PipelineResult[np.ndarray]):
    """Result in a JSON-friendly dict."""

    data: np.ndarray


@attrs.define
class PipelineExecution[R: PipelineResult]:
    """Contains both the result and metadata."""

    result: R
    meta: ComputeMetadata
    source: "Pipeline"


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

        return PipelineExecution(
            result=output,
            meta=ComputeMetadata(t0, t1),
            source=self,
        )

    @abstractmethod
    def _run(self) -> R:
        """Run the pipeline."""
