from collections import Counter
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

import attrs

from data_app_server.datamodels.data_file_info import DataFileInfo
from data_app_server.datamodels.data_variant import DataVariant
from data_app_server.io.path_util import glob_multi


@attrs.define
class FolderInfo:
    """Information about a folder of data."""

    path: Path
    size_bytes: int
    mtime: datetime

    # relevant files
    files: list[DataFileInfo]
    extension_counts: dict[str, int]

    @classmethod
    def load(cls, path: Path, globs: Sequence[str]) -> "FolderInfo":
        """Inspect a folder."""
        size = 0
        extension_counts = Counter[str]()
        files = sorted(glob_multi(path, globs))
        for f in files:
            stat = f.stat()
            size += stat.st_size
            extension_counts[f.suffix] += 1

        return cls(
            path=path,
            size_bytes=size,
            mtime=datetime.fromtimestamp(path.stat().st_mtime),
            files=[DataFileInfo.load(f) for f in files],
            extension_counts=dict(extension_counts),
        )

    def get_datafile(self, variant: DataVariant) -> Path | None:
        """Get some data to load."""
        for f in self.files:
            s = f.path.stem
            if (
                (variant == DataVariant.LOCATION and s == "locations")
                or (variant == DataVariant.EVT and s == "events_all")
                or (variant == DataVariant.EVTTYPE and s == "event_types")
                or (variant == DataVariant.EVTCAT and s == "event_categories")
                or (variant == DataVariant.ENUM and s == "enums")
            ):
                return f.path
        return None  # Not found
