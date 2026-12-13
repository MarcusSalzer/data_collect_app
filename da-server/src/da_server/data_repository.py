import warnings
from pathlib import Path
from typing import final

import attrs
import polars as pl

from da_server.datamodels import pl_schemas


@final
@attrs.define
class FileRegistry:
    """What files we are allowed to load."""

    events: Path
    eventtypes: Path
    eventcategories: Path
    locations: Path
    enums: Path


# @final
# class RawFileDataRepository:
#     """Loading directly from files?"""


@final
class DataRepository:
    """Allows consuming data without caring about how or where it is stored."""

    def __init__(self, files: FileRegistry) -> None:
        self.files = files

    def load_evts(self, max_count: int | None = None) -> pl.DataFrame:
        """Get all events (in raw format)."""
        if max_count is not None:
            warnings.warn("max_evts is set", stacklevel=5)
        return pl.read_csv(
            self.files.events, schema=pl_schemas.SCHEMA_EVTS, n_rows=max_count,
        )

    def load_evttypes(self) -> pl.DataFrame:
        """Get all event types (in raw format)."""
        return pl.read_csv(self.files.eventtypes, schema=pl_schemas.SCHEMA_EVTTYPES)

    def load_evtcats(self) -> pl.DataFrame:
        """Get all event categories (in raw format)."""
        return pl.read_csv(self.files.eventcategories, schema=pl_schemas.SCHEMA_EVTCATS)

    def load_enumns_df(self) -> pl.DataFrame:
        """Get all user-enums (in raw format)."""
        return pl.read_ndjson(self.files.enums, schema=pl_schemas.SCHEMA_ENUMS)

    def load_locations(self) -> pl.DataFrame:
        """Get all locations (in raw format)."""
        return pl.read_csv(self.files.locations, schema=pl_schemas.SCHEMA_LOCATIONS)
