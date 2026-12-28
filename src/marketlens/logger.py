"""Logging to the screen and to a file."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def setup_logging(level: str = "INFO", log_dir: Path = Path("logs")) -> logging.Logger:
    """Configure the 'marketlens' logger and return it.

    Call once at program start. Other modules use logging.getLogger(__name__)
    and their messages arrive here automatically.
    """
    logger = logging.getLogger("marketlens")
    logger.setLevel(level)

    # Without this check, a second call would print every message twice.
    if logger.handlers:
        return logger

    log_dir.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(LOG_FORMAT)
    handlers = [
        logging.StreamHandler(),
        RotatingFileHandler(
            log_dir / "marketlens.log",
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        ),
    ]
    for handler in handlers:
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger
