"""Build a query that filters/aggregates/compares/visualizes data in memory."""

from dataclasses import dataclass
from datetime import datetime, timedelta

from polars import DataFrame, Expr, col


@dataclass
class QFilter:
    """Filter data."""

    column: str
    op: str
    value: int | float | str | timedelta | datetime

    def to_expr(self) -> Expr:
        """Make a polars expression."""
        expr = {
            "=": col(self.column) == self.value,
            "<": col(self.column) <= self.value,
        }.get(self.op)
        if expr is None:
            msg = f"operator `{self.op}` is not supported"
            raise ValueError(msg)

        return expr


@dataclass
class DataQuery:
    """Allows analyzing data from a few dataframes.

    Specification can be stored or created from UI.
    """

    # filters: list[QFilter] = field(default_factory=list)

    parts: list[str]

    @classmethod
    def parse(cls, script: str) -> "DataQuery":
        """Parse a string that represents the query."""
        parts = [s.strip() for s in script.split("|")]
        return cls(parts)

    def execute(
        self,
        df_evts: DataFrame,
        df_locs: DataFrame,
    ) -> DataFrame:
        """Figure it out."""
        # input dataframes
        inputs: dict[str, DataFrame] = {
            "evts": df_evts,
            "locs": df_locs,
        }
        # store intermediate results if needed
        variables: dict[str, DataFrame] = {}

        parts = self.parts.copy()
        # current input
        df = inputs[parts.pop()]
        raise NotImplementedError()
