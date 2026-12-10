"""Query dataset through CLI."""

import logging
import sys

from da_server.datamodels.app_config import AppConfig
from da_server.datamodels.folder_info import FolderInfo
from da_server.io.log_util import init_file_logger
from da_server.repl.repl_shell import ReplAppShell

if __name__ == "__main__":
    # before start we need config, logger and DB
    config = AppConfig.load("./cfg_cli.toml")
    logger = init_file_logger(__name__, "repl.log", logging.DEBUG)

    shell = ReplAppShell(
        config, FolderInfo.load(config.data_dir, ("*.csv", "*.ndjson"))
    )

    do_exit = False
    if len(sys.argv) > 1:
        line = " ".join(sys.argv[1:])

        for comm in line.split(";"):
            print("run argv> ")
            print(comm.strip())
            do_exit = shell.onecmd(comm.strip())

    if do_exit:
        sys.exit(0)
    else:
        shell.cmdloop()
