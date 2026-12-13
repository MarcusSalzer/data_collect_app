from collections.abc import Iterator, Sequence
from pathlib import Path


def glob_multi(root: str | Path, patterns: Sequence[str]) -> Iterator[Path]:
    """Iterate over multiple glob results."""
    root = Path(root)
    for p in patterns:
        yield from root.glob(p)
