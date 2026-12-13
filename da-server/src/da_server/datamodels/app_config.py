import tomllib
from pathlib import Path

import attrs

from da_server.data_repository import FileRegistry

_DEFAULT_DATA_FILE_NAMES = {
    "events": "events_all.csv",
    "eventtypes": "event_types.csv",
    "eventcategories": "event_categories.csv",
    "locations": "locations.csv",
    "enums": "enums.ndjson",
}


@attrs.define(frozen=True)
class AppConfig:
    """Config for web app backend."""

    # Where to look for data
    data_root: Path = attrs.field(converter=lambda s: Path(s).expanduser())
    data_files_relative: dict[str, str] = attrs.field(
        default=attrs.Factory(lambda: _DEFAULT_DATA_FILE_NAMES),
    )

    # App storage (No database yet)
    app_storage: Path = attrs.field(
        converter=lambda s: Path(s).expanduser(),
        default=attrs.Factory(lambda: Path("./storage")),
    )

    # some sort of security
    password: str = attrs.field(default=attrs.Factory(lambda: ""))

    # Smaller data for debugging etc
    max_items: int | None = None

    def get_file_registry(self) -> FileRegistry:
        """Make a file registry of the configured paths."""
        return FileRegistry(
            **{k: self.data_root / v for k, v in self.data_files_relative.items()},
        )

    @classmethod
    def load(cls, filepath: str | Path = "./cfg_server.toml") -> "AppConfig":
        """Load the configuration."""
        raw = tomllib.loads(Path(filepath).read_text())

        return cls(**raw)
