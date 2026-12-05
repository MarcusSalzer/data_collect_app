"""Build a query that filters/aggregates/compares/visualizes data in memory."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta

from polars import DataFrame, Expr, col

# What type of values to consider
Value = int | float | str | timedelta | datetime

# Factories for filtering expressions
FILTER_EXPRS: dict[str, Callable[[str, Value], Expr]] = {
    "==": lambda c, v: col(c) == v,
    "<": lambda c, v: col(c) < v,
    "<=": lambda c, v: col(c) <= v,
    ">": lambda c, v: col(c) > v,
    ">=": lambda c, v: col(c) >= v,
}

# === regex patterns ===
RE_FILTER = re.compile(
    r"^\s*(\w+)\s*"
    + rf"({'|'.join(re.escape(k) for k in FILTER_EXPRS)})"
    + r"\s*([\w\.]+)\s*$"
)


def parse_value(s: str) -> Value:
    # try parsing as each option
    for parse_fun in (int, float):
        try:
            return parse_fun(s)
        except ValueError:
            continue
    return s


@dataclass
class QFilter:
    """Filter data."""

    column: str
    op: str
    value: Value

    @classmethod
    def parse(cls, s: str) -> "QFilter":
        m = RE_FILTER.match(s)
        if m is None:
            msg = f"Cannot parse '{s}' as a filter"
            raise ValueError(msg)
        col, op, val = m.groups()

        return cls(col, op, parse_value(val))

    def to_expr(self) -> Expr:
        """Make a polars expression."""
        expr = FILTER_EXPRS[self.op](self.column, self.value)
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

    def execute(self, inputs: dict[str, DataFrame]) -> DataFrame:
        """Figure it out."""
        # store intermediate results if needed
        # variables: dict[str, DataFrame] = {}

        # reverse...
        parts = self.parts[::-1]
        # current input
        df = inputs[parts.pop()]

        if parts:
            f = QFilter.parse(parts.pop())
            df = df.filter(f.to_expr())

        return df
