import attrs

from da_server.datamodels.app_config import AppConfig
from da_server.datamodels.folder_info import FolderInfo


@attrs.define
class AppState:
    """Holds runtime state."""

    config: AppConfig

    @property
    def data_dir_info(self) -> FolderInfo:
        return FolderInfo.load(self.config.data_dir, self.config.data_globs)
