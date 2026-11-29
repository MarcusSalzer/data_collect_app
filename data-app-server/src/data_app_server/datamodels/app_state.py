import attrs

from data_app_server.datamodels.app_config import AppConfig
from data_app_server.datamodels.folder_info import FolderInfo


@attrs.define
class AppState:
    """Holds runtime state."""

    config: AppConfig
    data_dir: FolderInfo | None = None
