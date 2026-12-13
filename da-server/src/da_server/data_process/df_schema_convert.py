import polars as pl
from polars import DataFrame, col

from da_server.data_process.df_exprs import expr_evt_local_timestamp
from da_server.datamodels.pl_schemas import SCHEMA_EVTS, SCHEMA_EVTS_HUMAN


def evts_df_raw_to_human(
    df: DataFrame,
    type_names: dict[int, str],
    location_names: dict[int, str],
) -> DataFrame:
    """Validate that we have raw event data, and convert to human readable."""
    # TODO Replace map_elements with a df.join()
    df = df.match_to_schema(SCHEMA_EVTS).select(
        col("id"),
        col("start_utc"),
        col("end_utc"),
        start=expr_evt_local_timestamp("start"),
        end=expr_evt_local_timestamp("end"),
        type=col("type_id").map_elements(lambda i: type_names[i]),
        location=col("location_id").map_elements(lambda i: location_names[i]),
    )

    return df.match_to_schema(SCHEMA_EVTS_HUMAN)
