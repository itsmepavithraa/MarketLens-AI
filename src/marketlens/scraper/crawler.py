"""Walk through all listing pages and every book page."""

import logging
from dataclasses import asdict, dataclass, field
from datetime import datetime

from marketlens.scraper.fetcher import FetchError, Fetcher
from marketlens.scraper.parser import (
    ParseError,
    next_page_url,
    parse_detail_page,
    parse_listing_page,
)

logger = logging.getLogger(__name__)


@dataclass
class CrawlResult:
    books: list[dict] = field(default_factory=list)
    pages: int = 0
    errors: int = 0
    complete: bool = False  # True only if the last listing page was reached
    started_at: str = ""
    finished_at: str = ""


def crawl(fetcher: Fetcher, start_url: str, max_pages: int | None = None) -> CrawlResult:
    """Collect every book. One failed book is counted and skipped.

    `max_pages` limits the number of listing pages, for quick trial runs.
    """
    result = CrawlResult(started_at=_now())
    url: str | None = start_url
    seen: set[str] = set()  # guards against a "next" link that loops

    while url and url not in seen and (max_pages is None or result.pages < max_pages):
        seen.add(url)
        try:
            html = fetcher.fetch(url)
            listed = parse_listing_page(html, url)
        except (FetchError, ParseError) as error:
            logger.error("Listing page failed, stopping: %s", error)
            result.errors += 1
            break
        result.pages += 1

        for book in listed:
            try:
                detail = parse_detail_page(fetcher.fetch(book.url))
            except (FetchError, ParseError) as error:
                logger.warning("Skipped %s: %s", book.url, error)
                result.errors += 1
                continue
            result.books.append({**asdict(book), **asdict(detail)})

        logger.info("Page %d done: %d books so far", result.pages, len(result.books))
        url = next_page_url(html, url)
    else:
        result.complete = url is None

    result.finished_at = _now()
    return result


def _now() -> str:
    return datetime.now().isoformat(sep=" ", timespec="seconds")
