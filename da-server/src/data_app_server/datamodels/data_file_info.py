from pathlib import Path

import attrs


def count_lines(path: Path) -> int:
    """How many lines in file."""
    n = 0
    with path.open("r") as f:
        for _ in f:
            n += 1

    return n


@attrs.define
class DataFileInfo:
    """Info about a file with relevant data."""

    path: Path = attrs.field(converter=lambda s: Path(s).expanduser())

    def __str__(self) -> str:
        return f"DataFileInfo({self.path.name})"

    @staticmethod
    def load(path: Path) -> "DataFileInfo":
        """Load relevant info for some file."""
        if path.suffix.lower() == ".csv":
            with path.open("r") as f:
                cols = tuple(s.strip() for s in f.readline().split(","))

            return CsvInfo(path, cols, count_lines(path) - 1)  # lines minus header

        if path.suffix.lower() == ".ndjson":
            return NdjsonInfo(path, count_lines(path))

        # Unknown
        return DataFileInfo(path)


@attrs.define
class CsvInfo(DataFileInfo):
    """A csv file (e.g. events, locations)."""

    columns: tuple[str, ...]
    n_items: int  # Number

    def __str__(self) -> str:
        return f"Csv({self.path.name}, {self.columns}, {self.n_items} items)"


@attrs.define
class NdjsonInfo(DataFileInfo):
    """A csv file (e.g. events, locations)."""

    n_items: int  # Number

    def __str__(self) -> str:
        return f"Ndjson({self.path.name},  {self.n_items} items)"
