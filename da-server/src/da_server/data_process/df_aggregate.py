"""Aggregate dataframes."""

from collections.abc import Sequence
from datetime import timedelta
from typing import Literal

import polars as pl

from da_server.data_process.polars_util import require_cols


# TODO Optimize
def agg_duration_per_day(
    df: pl.DataFrame,
    k_top: int = 3,
    type_names: dict[int, str] | None = None,
) -> pl.DataFrame:
    """Aggregate events by grouping by date and iterating ().

    :return df_agg: DataFrame
        duration in seconds per day, one column per event type
    :return df_topk: DataFrame
        top k most common events per day
    """
    # validate needed columns
    require_cols(df, {"date", "type_id", "duration"})

    # drop missing durations
    df = df.drop_nulls("duration")

    type_ids = df["type_id"].unique().sort().to_list()
    per_day = (
        df.group_by("date")
        .agg("type_id", pl.col("duration").dt.total_seconds())
        .sort("date")
    )

    topks: list[list[str]] = []
    daily_sums = []

    # do each day
    for d, types, durs in per_day.iter_rows():
        sums = dict.fromkeys(type_ids, 0)
        # all events this day
        for ty, du in zip(types, durs, strict=True):
            sums[ty] += du

        daily_sums.append([d, *list(sums.values())])
        topks.append(sorted(sums.keys(), key=lambda k: -sums[k])[:k_top])

    if type_names:
        colnames = [type_names[ti] for ti in type_ids]
    else:
        colnames = [f"{ti:06d}" for ti in type_ids]

    df_agg = pl.DataFrame(daily_sums, schema=["date", *colnames], orient="row")

    # sort cols alphabetically, return cols of interest
    return df_agg.select(["date", *sorted(colnames)])


def agg_periodic_sum(
    def_per_date: pl.DataFrame,
    cols: Sequence[str],
    period: timedelta | Literal["1d", "1w", "1mo"] = "1d",
    index_col: str = "date",
) -> pl.DataFrame:
    """Aggregate sums of durations in `cols`."""
    require_cols(def_per_date, {index_col, *cols})
    return def_per_date.group_by_dynamic(
        index_col,
        every=period,
        start_by="window",
    ).agg(pl.col(c).sum() for c in cols)


def agg_duration_per_day_optimized(df: pl.DataFrame, k_top: int = 3):
    """Aggregate faster(?)."""
    expect_cols = {"date", "type_name", "duration"}
    assert expect_cols.issubset(df.columns), (
        f"{expect_cols=}, missing: {expect_cols.difference(df.columns)}"
    )

    evt_types = df["type_name"].unique().sort().to_list()

    # aggregate durations per (date, type_name)
    agg = (
        df.with_columns(pl.col("duration").dt.total_seconds())
        .group_by(["date", "type_name"])
        .agg(pl.sum("duration").alias("duration_sum"))
    )

    # pivot into a (date*event_type) wide table
    pivot = agg.pivot(
        values="duration_sum",
        index="date",
        on="type_name",
        aggregate_function="first",  # already aggregated
    ).sort("date")

    # order cols and fill empty
    pivot = pivot.select(["date"] + evt_types).sort("date").fill_null(0)

    # X_eff = pivot.select(evt_types).to_numpy()  # exclude date column
