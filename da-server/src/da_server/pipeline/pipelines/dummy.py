import getpass
import socket
import subprocess
from typing import final

from da_server.pipeline.base import JsonResult, Pipeline


@final
class SystemOverview(Pipeline[JsonResult]):
    """Shows some info about the system."""

    def _run(self) -> JsonResult:
        host = socket.gethostname()

        uptime = subprocess.run(
            ["/usr/bin/uptime", "-p"],
            check=True,
            text=True,
            capture_output=True,
        ).stdout.strip()

        return JsonResult(
            title=f"System ({host})",
            description="hello world",
            data={
                "uptime": uptime,
                "user": getpass.getuser(),
            },
        )


@final
class DataOverview(Pipeline[JsonResult]):
    """Shows some info about the available data."""

    def _run(self) -> JsonResult:
        evts = self._data.load_evts()
        locs = self._data.load_locations()

        return JsonResult(
            title="Data",
            description="What data is available.",
            data={
                "events": len(evts),
                "locations": len(locs),
            },
        )
