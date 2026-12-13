from collections.abc import Iterable
from datetime import datetime, timedelta


def extract_sequences(
    rows: Iterable[tuple[int, datetime, datetime]],
    max_gap: timedelta = timedelta(minutes=1),
    min_len: int = 1,
) -> list[list[int]]:
    """Extract contiguous segments of events.

    :param rows:
        Iterable of (evt_id, start, end)
    :param max_gap:
        Longest time allowed between events in a sequence.
    :param min_len:
        Minimum number of events in a sequence

    :return sequences:
        List of lists of event_ids
    """
    end_last: datetime | None = None

    sequences: list[list[int]] = []
    current: list[int] = []

    for evt_id, start, end in rows:
        if end_last is not None and start - end_last > max_gap:
            if len(current) >= min_len:
                sequences.append(current)
            current = []  # start new

        current.append(evt_id)  # keep building
        end_last = end

    # get the last one
    if len(current) >= min_len:
        sequences.append(current)

    return sequences
