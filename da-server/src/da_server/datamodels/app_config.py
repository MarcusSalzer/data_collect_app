import tomllib
from pathlib import Path

import attrs


@attrs.define
class AppConfig:
    """Config for web app backend."""

    # Where to look for data
    data_dir: Path = attrs.field(converter=lambda s: Path(s).expanduser())
    data_globs: tuple[str, ...]

    # App storage (No database yet)
    app_storage: Path = attrs.field(
        converter=lambda s: Path(s).expanduser(),
        default=attrs.Factory(lambda: Path("./storage")),
    )

    # some sort of security
    password: str = attrs.field(default=attrs.Factory(lambda: ""))

    # Smaller data for debugging etc
    max_items: int | None = None

    @classmethod
    def load(cls, filepath: str | Path = "./cfg_server.toml") -> "AppConfig":
        """Load the configuration."""
        raw = tomllib.loads(Path(filepath).read_text())

        return cls(**raw)
