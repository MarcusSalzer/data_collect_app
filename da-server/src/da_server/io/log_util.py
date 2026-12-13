import logging


def init_file_logger(
    logger_name: str | None, file_name: str, level: int | str | None = None,
) -> logging.Logger:
    """Create a logger and set the file handler."""
    logger = logging.getLogger(logger_name)
    if level is None:
        level = logging.DEBUG
    logger.setLevel(level)

    # Avoid adding duplicate handlers in reload situations
    if not logger.handlers:
        handler = logging.FileHandler(file_name)
        handler.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"),
        )
        logger.addHandler(handler)

    # don't propagate to root logger
    logger.propagate = False

    return logger
