from pathlib import Path
from typing import final

import attrs
from jinja2 import Template

from da_server.pipeline.base import PipelineExecution


@final
@attrs.define
class PipelineViews:
    view_generic: Template

    @classmethod
    def load(cls, view_dir: str | Path, suffix: str = ".jinja.html") -> "PipelineViews":
        view_dir = Path(view_dir)
        if not view_dir.is_dir():
            raise OSError(f"expects {view_dir=} to be a directory.")
        return cls(
            view_generic=Template((view_dir / f"generic{suffix}").read_text()),
        )

    def render(self, execution: PipelineExecution):
        """Render the execution result with the most suitable view."""

        # default
        return self.view_generic.render(execution=execution)
