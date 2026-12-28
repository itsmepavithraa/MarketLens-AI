import logging

from marketlens.logger import setup_logging


def test_message_is_written_once_even_if_setup_runs_twice(tmp_path):
    logger = logging.getLogger("marketlens")
    logger.handlers.clear()

    setup_logging("INFO", tmp_path)
    setup_logging("INFO", tmp_path)
    logger.info("hello")

    log_text = (tmp_path / "marketlens.log").read_text(encoding="utf-8")
    assert log_text.count("hello") == 1

    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)
