from pathlib import Path

import pytest
from da_server.data_repository import DataRepository, FileRegistry


@pytest.fixture
def dummy_datarepo(tmp_path: Path) -> DataRepository:
    """Make some dummy data."""

    files = FileRegistry(
        events=tmp_path / "events.csv",
        eventtypes=tmp_path / "evt_types.csv",
        eventcategories=tmp_path / "evt_cats.csv",
        locations=tmp_path / "locations.csv",
        enums=tmp_path / "enums.ndjson",
    )
    return DataRepository(files)
