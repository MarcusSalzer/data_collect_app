"""Schemas for dataframes."""

import polars as pl

# ===== RAW DATA FROM APP =====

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

# ===== DERIVED (HUMAN_FRIENDLY) DATA =====

SCHEMA_EVTS_HUMAN = pl.Schema(
    {
        "id": pl.Int64,
        "type": pl.String,
        # 4 fields for unambiguous time
        "start_utc": pl.Datetime(time_zone="utc"),
        "start": pl.Datetime(time_zone=None),
        "end_utc": pl.Datetime(time_zone="utc"),
        "end": pl.Datetime(time_zone=None),
        # derived
        "duration": pl.Duration(time_unit="ms"),
        # Optional location id
        "location": pl.Int64,
    },
)
