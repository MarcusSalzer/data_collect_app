"""Useful polars expressions for low level data processing."""

from typing import Literal

from polars import Expr, col


def expr_evt_duration() -> Expr:
    """Compute the duration (UTC diff) for events."""
    return (col("end_utc") - col("start_utc")).alias("duration")


def expr_evt_date(
    timestamp: Literal["start_utc", "end_utc"] = "start_utc",
    offset_h: int = 0,
) -> Expr:
    """Assign each each event to a date."""
    # TODO allow local time
    return col(timestamp).dt.offset_by(f"{offset_h}h").dt.date().alias("date")
