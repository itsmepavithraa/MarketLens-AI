"""Join the steps: crawl -> raw CSV -> clean -> clean CSV -> MySQL."""

import logging

from marketlens.config import Settings
from marketlens.database import repository
from marketlens.database.connection import connect
from marketlens.processing.cleaner import clean_books
from marketlens.scraper.crawler import crawl
from marketlens.scraper.fetcher import Fetcher
from marketlens.storage import CLEAN_CSV, load_crawl, save_crawl

logger = logging.getLogger(__name__)


def scrape(settings: Settings, max_pages: int | None = None) -> bool:
    fetcher = Fetcher(settings.request_delay, settings.request_timeout)
    result = crawl(fetcher, settings.base_url, max_pages)
    if not result.books:
        logger.error("No books collected; the previous data is kept")
        return False
    save_crawl(result)
    logger.info(
        "Saved %d books from %d pages with %d errors (complete=%s)",
        len(result.books), result.pages, result.errors, result.complete,
    )
    return True


def process(settings: Settings, use_database: bool = True) -> bool:
    try:
        raw, run = load_crawl()
    except FileNotFoundError:
        logger.error("No raw data yet. Run: python main.py scrape")
        return False

    clean, rejected = clean_books(raw)
    CLEAN_CSV.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(CLEAN_CSV, index=False, encoding="utf-8")
    rejected.to_csv(CLEAN_CSV.with_name("rejected.csv"), index=False, encoding="utf-8")
    logger.info("Wrote %s", CLEAN_CSV)

    if not use_database:
        return True
    try:
        connection = connect(settings)
        try:
            repository.create_tables(connection)
            run_id = repository.save_run(connection, run, clean)
        finally:
            connection.close()
    except Exception as error:  # top level: report it instead of a traceback
        logger.error("Database save failed: %s", error)
        return False
    logger.info("Stored %d books in MySQL as run %d", len(clean), run_id)
    return True
