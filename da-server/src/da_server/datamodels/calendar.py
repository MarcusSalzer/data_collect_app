import attrs


@attrs.define
class CalDaySummary:
    """Data to display in a calendar view."""

    day: int
