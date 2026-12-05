"""Schemas for dataframes."""

import polars as pl

SCHEMA_EVTS = pl.Schema(
    {
        "id": pl.Int64,
        "type_id": pl.Int64,
        # 4 fields for unambiguous time
        "start_utc": pl.Datetime(time_zone="utc"),
        "start_offset_s": pl.Int32,
        "end_utc": pl.Datetime(time_zone="utc"),
        "end_offset_s": pl.Int32,
        # Optional location id
        "location_id": pl.Int64,
    },
)
SCHEMA_EVTTYPES = pl.Schema(
    {
        "id": pl.Int64,
        "name": pl.String,
        "category_id": pl.Int64,
    },
)
SCHEMA_EVTCATS = pl.Schema(
    {
        "id": pl.Int64,
        "name": pl.String,
    },
)
SCHEMA_LOCATIONS = pl.Schema(
    {
        "id": pl.Int64,
        "name": pl.String,
        "lat": pl.Float64,
        "lng": pl.Float64,
    },
)

SCHEMA_ENUMS = pl.Schema(
    {
        "id": pl.Int64,
        "name": pl.String,
        # Nested objects
        "values": pl.List(
            pl.Struct({"id": pl.Int64, "enumId": pl.Int64, "name": pl.String}),
        ),
    },
)
