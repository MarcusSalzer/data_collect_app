import socket

from da_server.data_repository import DataRepository
from da_server.pipeline.pipelines.dummy import SystemOverview


def test_see_hostname(dummy_datarepo: DataRepository) -> None:
    pipe = SystemOverview(dummy_datarepo)

    res = pipe()
    hn = socket.gethostname()
    assert hn in res.result.title
