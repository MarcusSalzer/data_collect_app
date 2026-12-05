"""Main entry point to run the server."""

import socket
from calendar import monthrange
from datetime import UTC, datetime
from pathlib import Path

import polars as pl
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from polars import DataFrame, col
from polars.exceptions import ComputeError

from data_app_server.datamodels.app_config import AppConfig
from data_app_server.datamodels.app_state import AppState
from data_app_server.datamodels.calendar import CalDaySummary
from data_app_server.datamodels.data_variant import DataVariant
from data_app_server.datamodels.folder_info import FolderInfo
from data_app_server.io.load import (
    get_active_data_folder,
    load_app_cfg,
    load_dataframe,
    load_jinja,
)
from data_app_server.plotting.pygal_plot import events_per_month, simple_pie
from data_app_server.response_util import preview_dataframe

TEMPLATE_DIR = Path("templates")


def _get_datadir(config: AppConfig) -> FolderInfo:
    try:
        data_folders = [
            FolderInfo.load(d, config.data_globs)
            for d in sorted(config.data_root.iterdir())
        ]
    except FileNotFoundError as err:
        raise HTTPException(404, detail=str(err)) from err
    return get_active_data_folder(data_folders)


# CONSTANT STATE
app = FastAPI()
config = load_app_cfg()
state = AppState(
    config,
    data_dir=_get_datadir(config),
)


def _load():
    state.config = load_app_cfg()
    state.data_dir = _get_datadir(state.config)


_load()


def _load_dataframe_safe(path: Path | None, variant: DataVariant) -> DataFrame:
    if path is None:
        raise HTTPException(404, "No file")
    if not path.exists():
        raise HTTPException(404, "File not found")

    try:
        df = load_dataframe(path, variant)
    except ComputeError as err:
        raise HTTPException(500, f"Cannot load file: {path}: {err}") from err

    if df is None:
        raise HTTPException(500, f"Cannot load file: {path}")
    return df


@app.get("/reload")
def reload() -> RedirectResponse:
    """Route for reloading server configuration."""
    _load()
    return RedirectResponse("/")


@app.get("/", response_class=HTMLResponse)
def welcome() -> str:
    templ_welcome = load_jinja(TEMPLATE_DIR / "welcome.jinja.html")

    hostname = socket.gethostname()
    try:
        data_folders = [
            FolderInfo.load(d, state.config.data_globs)
            for d in sorted(state.config.data_root.iterdir())
        ]
    except FileNotFoundError as err:
        raise HTTPException(404, detail=str(err)) from err

    return templ_welcome.render(
        hostname=hostname,
        cfg_str=str(state.config),
        data_dir=state.data_dir,
        data_folders=data_folders,
    )


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@app.get("/locations", response_class=HTMLResponse)
def locations_index() -> str:
    """Show index of locations."""
    templ_df_overview = load_jinja(TEMPLATE_DIR / "dataframe_overview.jinja.html")
    variant = DataVariant.LOCATION

    df = _load_dataframe_safe(state.data_dir.get_datafile(variant), variant)
    return templ_df_overview.render(
        **preview_dataframe(df),
        title="Locations",
    )


@app.get("/events", response_class=HTMLResponse)
def events_index() -> str:
    """Show index of events."""
    templ_df_overview = load_jinja(TEMPLATE_DIR / "dataframe_overview.jinja.html")
    variant = DataVariant.EVT
    df = _load_dataframe_safe(state.data_dir.get_datafile(variant), variant)

    per_month = (
        df.sort("start_utc")
        .group_by_dynamic("start_utc", every="1mo")
        .agg(pl.len().alias("n"))
    )

    return templ_df_overview.render(
        **preview_dataframe(df),
        title="Events",
        charts=[
            events_per_month(per_month),
        ],
    )


@app.get("/event-types", response_class=HTMLResponse)
def eventtypes_index() -> str:
    """Show index of events."""
    templ_df_overview = load_jinja(TEMPLATE_DIR / "dataframe_overview.jinja.html")
    variant = DataVariant.EVTTYPE

    df_evt = _load_dataframe_safe(
        state.data_dir.get_datafile(DataVariant.EVT),
        DataVariant.EVT,
    )

    df_types = _load_dataframe_safe(state.data_dir.get_datafile(variant), variant)
    name_idx = dict(df_types.select("id", "name").iter_rows())

    top_k = 7
    counts_df = (
        df_evt.group_by("type_id").agg(pl.len().alias("n")).sort("n", descending=True)
    )

    remain = int(counts_df["n"][top_k:].sum())

    counts_map = {name_idx[i]: n for i, n in counts_df[:top_k].iter_rows()}

    return templ_df_overview.render(
        **preview_dataframe(df_types),
        title="Event types",
        charts=[simple_pie(counts_map | {"other": remain})],
    )


@app.get("/event-type/{typ}", response_class=HTMLResponse)
def eventtype_show(typ: str) -> str:
    """Show data for a single event type."""
    df_types = _load_dataframe_safe(
        state.data_dir.get_datafile(DataVariant.EVTTYPE),
        DataVariant.EVTTYPE,
    )
    name_idx = dict(df_types.select("id", "name").iter_rows())

    idx_to_name = {v: k for k, v in name_idx.items()}

    type_idx = idx_to_name.get(typ)
    if type_idx is None:
        raise HTTPException(404, "unknown event type")

    # load and filter events
    df_evts = _load_dataframe_safe(
        state.data_dir.get_datafile(DataVariant.EVT),
        DataVariant.EVT,
    ).filter(col("type_id") == type_idx)

    templ = load_jinja(TEMPLATE_DIR / "event_type.jinja.html")

    per_month = (
        df_evts.sort("start_utc")
        .group_by_dynamic("start_utc", every="1mo")
        .agg(pl.len().alias("n"))
    )

    return templ.render(
        type_name=typ,
        df=df_evts,
        charts=[
            events_per_month(per_month),
        ],
    )


@app.get("/event-cats", response_class=HTMLResponse)
def eventcats_index() -> str:
    """Show index of events."""
    templ_df_overview = load_jinja(TEMPLATE_DIR / "dataframe_overview.jinja.html")
    variant = DataVariant.EVTCAT
    df = _load_dataframe_safe(state.data_dir.get_datafile(variant), variant)

    return templ_df_overview.render(
        **preview_dataframe(df),
        title="Event categories",
    )


@app.get("/enums", response_class=HTMLResponse)
def enums_index() -> str:
    """Show index of events."""
    templ_df_overview = load_jinja(TEMPLATE_DIR / "dataframe_overview.jinja.html")
    variant = DataVariant.ENUM
    df = _load_dataframe_safe(state.data_dir.get_datafile(variant), variant)

    return templ_df_overview.render(
        **preview_dataframe(df),
        title="Enums",
    )


@app.get("/calendar")
def calendar_now() -> RedirectResponse:
    """Go to the current calendar month."""
    dt = datetime.now(UTC)

    return RedirectResponse(
        url=f"/calendar/{dt.year}/{dt.month}",
        status_code=status.HTTP_302_FOUND,
    )


@app.get("/calendar/{y}/{m}", response_class=HTMLResponse)
def calendar_month(y: int, m: int) -> str:
    """Show index of events."""
    month_name = datetime(y, m, 1, tzinfo=UTC).strftime("%B")

    day_start, n_days = monthrange(y, m)
    n_weeks = 5
    weeks = [
        [CalDaySummary((7 * w + d - day_start) % n_days + 1) for d in range(7)]
        for w in range(n_weeks)
    ]

    templ = load_jinja(TEMPLATE_DIR / "calendar_month.jinja.html")

    return templ.render(year=y, month=month_name, weeks=weeks)
