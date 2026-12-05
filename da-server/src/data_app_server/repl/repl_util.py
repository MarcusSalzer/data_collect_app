def complete_options(options: list[str], text: str, line: str) -> list[str]:
    """Help to show completion options."""
    mline = line.partition(" ")[2]
    offset = len(mline) - len(text)
    return [s[offset:] for s in options if s.startswith(mline)]
