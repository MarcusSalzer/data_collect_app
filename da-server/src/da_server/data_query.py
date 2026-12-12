"""Build a query that filters/aggregates/compares/visualizes data in memory."""

import re
from abc import ABC
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import final

from polars import DataFrame, Expr, col

# What type of values to consider
Value = int | float | str | timedelta | datetime | None

# What data do we give to the steps?
PipelineInput = dict[str, DataFrame]

# What can step return?
QueryResult = DataFrame | str


# Factories for filtering expressions
FILTER_EXPRS: dict[str, Callable[[str, Value], Expr]] = {
    "<": lambda c, v: col(c) < v,
    ">": lambda c, v: col(c) > v,
    "==": lambda c, v: col(c) == v,
    "!=": lambda c, v: col(c) != v,
    "<=": lambda c, v: col(c) <= v,
    ">=": lambda c, v: col(c) >= v,
}

# === regex patterns ===
RE_FILTER = re.compile(
    r"^\s*(\w+)\s*"
    + rf"({'|'.join(re.escape(k) for k in FILTER_EXPRS)})"
    + r"\s*([\w\.]+)\s*$"
)


def parse_value(s: str) -> Value:
    """Try parsing as each option."""

    if s == "null":
        return None

    for parse_fun in (int, float):
        try:
            return parse_fun(s)
        except ValueError:
            continue
    return s


class QueryStep(ABC):
    """Some stage in a query."""

    @staticmethod
    def parse_subclass(s: str, input_names: set[str]) -> "QueryStep":
        """Make an appropriate subclass."""

        s = s.strip()
        if s in input_names:
            return QTable.parse(s)

        for subclass in (QFilter,):
            try:
                return subclass.parse(s)
            except ValueError:
                continue
        msg = f"Cannot parse '{s}' as any query step."
        raise ValueError(msg)


@final
@dataclass
class QTable(QueryStep):
    """Start working with some table."""

    table: str

    @classmethod
    def parse(cls, s: str) -> "QTable":
        return cls(s.strip())


@final
@dataclass
class QFilter(QueryStep):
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

        return expr


@dataclass
class DataQuery:
    """Allows analyzing data from a few dataframes.

    Specification can be stored or created from UI.
    """

    # filters: list[QFilter] = field(default_factory=list)

    inputs: PipelineInput
    parts: list[QueryStep]

    active_key: str = field(default="", init=False)

    def __str__(self) -> str:
        return f"DataQuery({self.parts})"

    @classmethod
    def parse(cls, inputs: PipelineInput, script: str) -> "DataQuery":
        """Parse a string that represents the query."""

        script = script.strip()
        if not script:
            return cls(inputs, [])

        parts = [
            QueryStep.parse_subclass(s.strip(), set(inputs.keys()))
            for s in script.split("|")
        ]
        #
        #         if not isinstance(parts[0], QTable):
        #             raise TypeError("First step must select a table")

        return cls(inputs, parts)

    def execute_step(self, p: QueryStep, variables: PipelineInput):
        if isinstance(p, QTable):
            # select a table as active
            self.active_key = p.table

        elif isinstance(p, QFilter):
            # filter the active table
            variables[self.active_key] = variables[self.active_key].filter(p.to_expr())
        else:
            raise TypeError(f"Unexpected step {p}")

    def execute(self) -> QueryResult:
        """Figure it out."""

        # if no query
        if not self.parts:
            return f"inputs? {' '.join(self.inputs.keys())}"

        # store intermediate results (shallow copy)
        variables: PipelineInput = self.inputs.copy()

        for p in self.parts:
            self.execute_step(p, variables)

        return variables[self.active_key]
