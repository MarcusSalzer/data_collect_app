import tomllib
from pathlib import Path

from jinja2 import Template

from data_app_server.datamodels.app_config import AppConfig
from data_app_server.datamodels.folder_info import FolderInfo


def load_app_cfg(filepath: str | Path = "./server.toml") -> AppConfig:
    raw = tomllib.loads(Path(filepath).read_text())

    return AppConfig(**raw)


def load_jinja(filepath: str | Path) -> Template:

    t = Template(Path(filepath).read_text())
    assert isinstance(t, Template)
    return t


def get_active_data_folder(data_folders: list[FolderInfo]) -> FolderInfo:
    """Selectd (LATEST) data folder."""
    return max((d for d in data_folders if d.files), key=lambda d: d.mtime)
