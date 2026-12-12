import random
import string
from cmd import Cmd

from polars.exceptions import ComputeError

from da_server.data_process.df_schema_convert import evts_df_raw_to_human
from da_server.data_query import DataQuery
from da_server.datamodels.app_config import AppConfig
from da_server.datamodels.folder_info import FolderInfo
from da_server.io.load import load_evts_df
from da_server.repl.repl_util import complete_options


class ReplAppShell(Cmd):
    """A simple REPL for looking at the data."""

    intro = "Welcome to data-app REPL. Type help to list commands.\n"
    prompt = "data is cool> "

    def __init__(self, config: AppConfig, data_dir: FolderInfo) -> None:
        super().__init__(completekey="tab", stdin=None, stdout=None)
        self.config = config
        self.data_dir = data_dir

        raw_evts = load_evts_df(
            data_dir.path / "events_all.csv", max_count=self.config.max_items
        )
        self.data = {
            "evts": evts_df_raw_to_human(
                raw_evts,
            )
        }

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

    def do_data(self, arg: str):
        """Show available data. Usage: ..."""

        for name, df in self.data.items():
            print(f"{name:.<20} {df.shape}\n  {', '.join(df.columns)}")

    def do_q(self, arg: str):
        """Query. Usage: ..."""

        try:
            q = DataQuery.parse(self.data, arg)
            print(q)
            res = q.execute()
            print(res)
        except (ValueError, TypeError, ComputeError) as err:
            print(err)

    def help_config(self):
        print("View app config")
