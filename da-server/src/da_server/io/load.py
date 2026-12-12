import tomllib
import warnings
from pathlib import Path
from typing import Sequence

import polars as pl
from jinja2 import Template
from typing_extensions import deprecated

from da_server.datamodels.app_config import AppConfig
from da_server.datamodels.data_variant import DataVariant
from da_server.datamodels.folder_info import FolderInfo
from da_server.datamodels.pl_schemas import (
    SCHEMA_ENUMS,
    SCHEMA_EVTCATS,
    SCHEMA_EVTS,
    SCHEMA_EVTTYPES,
    SCHEMA_LOCATIONS,
)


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


@deprecated("Use DataRepository")
def load_locations_df(path: Path) -> pl.DataFrame:
    """Load the locations from CSV."""
    return pl.read_csv(path, schema=SCHEMA_LOCATIONS)


@deprecated("Use DataRepository")
def load_evts_df(path: Path, max_count: int | None = None) -> pl.DataFrame:
    """Load the events from CSV."""
    if max_count is not None:
        warnings.warn("max_evts is set", stacklevel=2)
    return pl.read_csv(path, schema=SCHEMA_EVTS, n_rows=max_count)


@deprecated("Use DataRepository")
def load_dataframe(path: Path, variant: DataVariant) -> pl.DataFrame | None:
    """Load some supported data as a polars DF."""
    if variant == DataVariant.LOCATION:
        return load_locations_df(path)
    if variant == DataVariant.EVT:
        return load_evts_df(path)
    if variant == DataVariant.EVTTYPE:
        return pl.read_csv(path, schema=SCHEMA_EVTTYPES)
    if variant == DataVariant.EVTCAT:
        return pl.read_csv(path, schema=SCHEMA_EVTCATS)
    if variant == DataVariant.ENUM:
        return pl.read_ndjson(path, schema=SCHEMA_ENUMS)

    return pl.read_csv(path)

    return None  # Not able to load
