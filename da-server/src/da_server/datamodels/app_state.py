import attrs

from da_server.data_repository import DataRepository
from da_server.datamodels.app_config import AppConfig


@attrs.define
class AppState:
    """Holds runtime state."""

    config: AppConfig
    data: DataRepository
