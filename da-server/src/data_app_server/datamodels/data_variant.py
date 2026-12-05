from enum import StrEnum


class DataVariant(StrEnum):
    """What types of data can we load."""

    EVT = "evt"
    EVTTYPE = "evttype"
    EVTCAT = "evtcat"

    LOCATION = "loc"

    # user objects
    ENUM = "enum"
