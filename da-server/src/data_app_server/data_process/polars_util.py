"""Various polars helpers."""

from polars import DataFrame


def require_cols(df: DataFrame, required: set[str]) -> None:
    """Raise `ValueError` if a column is missing."""
    if not required.issubset(df.columns):
        msg = f"{required=}, missing: {required.difference(df.columns)}"
        raise ValueError(msg)
