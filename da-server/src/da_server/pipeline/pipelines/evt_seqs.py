from dataclasses import dataclass
from datetime import timedelta
from typing import final

from da_server.data_process.df_exprs import expr_evt_local_timestamp
from da_server.data_process.evt_seq import extract_sequences
from da_server.pipeline.base import Pipeline, Result


@final
@dataclass
class ComputeEvtSequences(Pipeline[Result[list[list[int]]]]):
    """Get contiguous sequences of events."""

    max_gap_seconds: int = 120
    min_len: int = 2

    def _run(self) -> Result[list[list[int]]]:
        # We need id:s and local timestamps
        evts = self._data.load_evts().select(
            "id",
            start=expr_evt_local_timestamp("start"),
            end=expr_evt_local_timestamp("end"),
        )

        sequences = extract_sequences(
            evts.iter_rows(),
            timedelta(seconds=self.max_gap_seconds),
            min_len=self.min_len,
        )

        longest = max(len(s) for s in sequences)
        shortest = min(len(s) for s in sequences)

        return Result(
            sequences,
            f"Contiguous sequences ({len(sequences)})",
            description=f"Longest: {longest}. shortest: {shortest}",
        )
