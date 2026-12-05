import random
import string
from cmd import Cmd

from data_app_server.cli.cfg import CliConfig
from data_app_server.datamodels.folder_info import FolderInfo
from data_app_server.repl.repl_util import complete_options


class ReplAppShell(Cmd):
    """A simple REPL for looking at the data."""

    intro = "Welcome to data-app REPL. Type help to list commands.\n"
    prompt = "data is cool> "

    def __init__(self, config: CliConfig, data_dir: FolderInfo) -> None:
        super().__init__(completekey="tab", stdin=None, stdout=None)
        self.config = config
        self.data_dir = data_dir

    def do_exit(self, arg) -> bool:
        """Exit the shell"""
        print("Goodbye")
        return True

    def do_random(self, arg: str):
        """Get something random. Usage: random num [N] | random letter [N]"""

        argl = arg.split(" ")

        mode = argl[0][:3]

        n = int(argl[1]) if len(argl) > 1 else 1

        if mode == "num":
            data = string.digits
            print("".join(random.choices(data, k=n)))
        elif mode == "let":
            data = string.ascii_uppercase
            print("".join(random.choices(data, k=n)))
        else:
            self.do_help("random")
            return

    def complete_random(self, text: str, line: str, begidx, endidx):
        return complete_options(["num", "let"], text, line)

    def do_config(self, arg: str):
        """Config. Usage: ..."""

        if arg == "show":
            print(self.config)
        else:
            self.do_help("config")

    def help_config(self):
        print("View app config")
