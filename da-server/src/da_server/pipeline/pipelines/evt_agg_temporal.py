from dataclasses import dataclass
from typing import Literal, final

from da_server.data_process.df_aggregate import agg_duration_per_day
from da_server.pipeline.base import Pipeline, TabularResult


@final
@dataclass
class AggEvtsTemporal(Pipeline[TabularResult]):
    """Aggregate event duration per day/week/?, producing a column per type.

    :return agg:
        Dataframe with one row per period, one column per
    """

    every: Literal["1d"] = "1d"

    def _run(self) -> TabularResult:

        evts_agg = agg_duration_per_day(self._data.load_evts())
        first = evts_agg["date"][0]
        last = evts_agg["date"][-1]
        return TabularResult(
            evts_agg,
            "Event duration per day",
            description=f"From {first} to {last}.",
        )
