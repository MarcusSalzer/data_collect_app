from pathlib import Path

import attrs


@attrs.define
class AppConfig:
    """Config for web app backend."""

    # Where to look for data
    data_root: Path = attrs.field(converter=lambda s: Path(s).expanduser())
    data_globs: tuple[str, ...]

    # App storage (No database yet)
    app_storage: Path = attrs.field(
        converter=lambda s: Path(s).expanduser(),
        default=attrs.Factory(lambda: Path("./storage")),
    )

    # some sort of security
    password: str = attrs.field(default=attrs.Factory(lambda: ""))
