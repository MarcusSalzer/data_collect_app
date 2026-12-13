from collections.abc import Sequence
from pathlib import Path

from jinja2 import Template

from da_server.datamodels.folder_info import FolderInfo


def load_jinja(filepath: str | Path) -> Template:
    """Load a template."""
    t = Template(Path(filepath).read_text())
    assert isinstance(t, Template)
    return t


def get_active_data_folder(data_folders: list[FolderInfo]) -> FolderInfo:
    """Selectd (LATEST) data folder."""
    return max((d for d in data_folders if d.files), key=lambda d: d.mtime)


def find_datadir(root: Path, globs: Sequence[str]) -> FolderInfo:
    data_folders = [FolderInfo.load(d, globs) for d in sorted(root.iterdir())]

    return get_active_data_folder(data_folders)
