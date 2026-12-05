import attrs

from da_server.datamodels.app_config import AppConfig
from da_server.datamodels.folder_info import FolderInfo


@attrs.define
class AppState:
    """Holds runtime state."""

    config: AppConfig
    data_dir: FolderInfo
