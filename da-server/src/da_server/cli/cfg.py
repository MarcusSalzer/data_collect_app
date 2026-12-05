"""Config."""

import tomllib
from pathlib import Path

import attrs


@attrs.define
class CliConfig:
    """Config for simple scripts."""

    # Folder containing the dataset to load
    data_dir: Path = attrs.field(converter=lambda s: Path(s).expanduser())
    max_evts: int | None = None

    @classmethod
    def load(cls, filepath: str | Path = "./cfg_cli.toml") -> "CliConfig":
        """Load the configuration."""
        raw = tomllib.loads(Path(filepath).read_text())

        return cls(**raw)
