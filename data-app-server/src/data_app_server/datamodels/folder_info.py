from collections import Counter
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

import attrs

from data_app_server.io.path_util import glob_multi


@attrs.define
class FolderInfo:
    path: Path
    size_bytes: int
    mtime: datetime

    # relevant files
    files: list[Path]
    extension_counts: Counter[str]

    @classmethod
    def load(cls, path: Path, globs: Sequence[str]) -> "FolderInfo":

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
            files=files,
            extension_counts=extension_counts,
        )
