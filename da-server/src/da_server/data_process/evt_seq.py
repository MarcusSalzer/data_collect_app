from collections.abc import Iterable
from datetime import datetime, timedelta


def extract_sequences(
    rows: Iterable[tuple[str, datetime, datetime]],
    max_gap: timedelta = timedelta(minutes=1),
    min_len: int = 1,
):
    """Extract contiguous segments of events."""
    end_last: datetime | None = None

    sequences: list[list[str]] = []
    current: list[str] = []

    for typ, start, end in rows:
        if end_last is not None and start - end_last > max_gap:
            if len(current) >= min_len:
                sequences.append(current)
            current = []  # start new

        current.append(typ)  # keep building
        end_last = end

    # get the last one
    if len(current) >= min_len:
        sequences.append(current)

    return sequences
