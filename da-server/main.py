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

from da_server.data_repository import DataRepository
from da_server.datamodels.app_config import AppConfig
from da_server.datamodels.app_state import AppState
from da_server.datamodels.calendar import CalDaySummary
from da_server.datamodels.data_variant import DataVariant
from da_server.io.load import (
    load_jinja,
)
from da_server.pipeline.dummy import SystemOverview
from da_server.pipeline.views import PipelineViews
from da_server.plotting.pygal_plot import events_per_month, simple_pie
from da_server.response_util import preview_dataframe

TEMPLATE_DIR = Path("templates")
PIPELINE_VIEWS = PipelineViews.load("templates/pipeline_view")

# CONSTANT STATE
app = FastAPI()
config = AppConfig.load()
state = AppState(config, DataRepository(config.get_file_registry()))


def _load():
    state.config = AppConfig.load()


_load()


@app.get("/reload")
def reload() -> RedirectResponse:
    """Route for reloading server configuration."""
    _load()
    return RedirectResponse("/")


@app.get("/", response_class=HTMLResponse)
def welcome() -> str:
    templ_welcome = load_jinja(TEMPLATE_DIR / "welcome.jinja.html")

    hostname = socket.gethostname()

    return templ_welcome.render(
        hostname=hostname,
        cfg_str=str(state.config),
        data_dir=state.config.data_root,
        sys_overview=PIPELINE_VIEWS.render(SystemOverview(state.data)()),
    )


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@app.get("/locations", response_class=HTMLResponse)
def locations_index() -> str:
    """Show index of locations."""
    templ_df_overview = load_jinja(TEMPLATE_DIR / "dataframe_overview.jinja.html")

    df = state.data.load_locations()
    return templ_df_overview.render(
        **preview_dataframe(df),
        title="Locations",
    )


@app.get("/events", response_class=HTMLResponse)
def events_index() -> str:
    """Show index of events."""
    templ_df_overview = load_jinja(TEMPLATE_DIR / "dataframe_overview.jinja.html")
    df = state.data.load_evts()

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

    df_evt = state.data.load_evts()
    df_types = state.data.load_evttypes()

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
    df_types = state.data.load_evttypes()

    name_idx = dict(df_types.select("id", "name").iter_rows())

    idx_to_name = {v: k for k, v in name_idx.items()}

    type_idx = idx_to_name.get(typ)
    if type_idx is None:
        raise HTTPException(404, "unknown event type")

    # load and filter events
    df_evts = state.data.load_evts().filter(col("type_id") == type_idx)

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
    df = state.data.load_evtcats()

    return templ_df_overview.render(
        **preview_dataframe(df),
        title="Event categories",
    )


@app.get("/enums", response_class=HTMLResponse)
def enums_index() -> str:
    """Show index of events."""
    templ_df_overview = load_jinja(TEMPLATE_DIR / "dataframe_overview.jinja.html")
    df = state.data.load_enumns_df()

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
