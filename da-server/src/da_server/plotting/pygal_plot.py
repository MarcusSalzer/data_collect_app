"""Server side plots with pygal."""

import pygal
from polars import DataFrame, col
from pygal.style import DarkStyle

from da_server.datamodels.numpy_aliases import NpFloat2d


def dummy_pygal() -> str:
    """Make dummy plot."""
    chart = pygal.Bar(style=DarkStyle())
    chart.title = "DUMMY"
    chart.x_labels = [str(k) for k in range(3)]
    chart.add("A", [None, 0, 3])
    chart.add("B", [1, 2, 2])
    return chart.render(is_unicode=True)


def events_per_month_old(per_month: DataFrame) -> str:
    """Show number of events per month."""
    per_month = per_month.with_columns(
        m=col("start_utc").dt.year() * 12 + col("start_utc").dt.month(),
    )
    chart = pygal.XY(style=DarkStyle())
    chart.title = "Events per month"
    chart.add("A", list(per_month.select("m", "n").iter_rows()))
    return chart.render(is_unicode=True)


def events_per_month(df: DataFrame) -> str:
    """Show number of events per month."""
    chart = pygal.Line(
        style=DarkStyle(),
        height=200,
        width=500,
        x_labels_major_every=6,
        show_minor_x_labels=False,
        truncate_label=20,
        show_legend=False,
    )
    chart.title = "Events per month"
    chart.x_labels = df["start_utc"].dt.strftime("%Y-%m").to_list()
    chart.add("", df["n"])
    return chart.render(is_unicode=True)


def simple_pie(counts: dict[str, int]) -> str:
    """Make a simple pie chart."""
    chart = pygal.Pie(
        style=DarkStyle(),
        height=200,
        width=500,
    )
    for k, v in counts.items():
        chart.add(k, v)
    return chart.render(is_unicode=True)


def simple_scatter(points: dict[str, NpFloat2d], *, show_legend: bool = True) -> str:
    """Make a simple scatter chart."""
    chart = pygal.XY(
        style=DarkStyle(),
        height=200,
        width=500,
        stroke=False,
        show_legend=show_legend,
    )
    for k, v in points.items():
        chart.add(k, v)
    return chart.render(is_unicode=True)
