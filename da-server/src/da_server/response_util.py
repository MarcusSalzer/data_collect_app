"""Helpers for preparing HTTP responses."""

from typing import Any

from polars import DataFrame


def preview_dataframe(df: DataFrame) -> dict[str, Any]:
    """Render a HTML with a preview of some dataframe."""
    return {
        "df": df,
        "summary": df.drop("id", strict=False).describe(),
    }
