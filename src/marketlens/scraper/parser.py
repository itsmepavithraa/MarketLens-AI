"""Turn HTML into Python records. No network and no database here."""

import logging
from dataclasses import dataclass
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

logger = logging.getLogger(__name__)


class ParseError(Exception):
    """The page does not look the way we expect."""


@dataclass(frozen=True)
class ListingBook:
    """One book as shown on a listing page. Values are raw text."""

    title: str
    price: str  # for example "£51.77"
    rating: str  # for example "Three"
    availability: str  # for example "In stock"
    url: str  # full address of the detail page


def parse_listing_page(html: str, page_url: str) -> list[ListingBook]:
    """Return every readable book on a listing page.

    `page_url` is the address the HTML came from; relative links are built on it.
    A broken entry is skipped with a warning. A page with no books raises
    ParseError, because that usually means the site layout has changed.
    """
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for number, card in enumerate(soup.select("article.product_pod"), start=1):
        try:
            books.append(_parse_card(card, page_url))
        except ParseError as error:
            logger.warning("Skipped book %d on %s: %s", number, page_url, error)

    if not books:
        raise ParseError(f"No books found on {page_url}")
    return books


def _parse_card(card: Tag, page_url: str) -> ListingBook:
    link = _find(card, "h3 a")
    rating_classes = _find(card, "p.star-rating").get("class", [])
    words = [name for name in rating_classes if name != "star-rating"]
    if not words or not link.get("title") or not link.get("href"):
        raise ParseError("title, link or rating is missing")

    return ListingBook(
        title=link["title"],
        price=_find(card, "p.price_color").get_text(strip=True),
        rating=words[0],
        availability=_find(card, "p.availability").get_text(strip=True),
        url=urljoin(page_url, link["href"]),
    )


def _find(card: Tag, selector: str) -> Tag:
    element = card.select_one(selector)
    if element is None:
        raise ParseError(f"nothing matches '{selector}'")
    return element


@dataclass(frozen=True)
class BookDetail:
    """Extra facts from a book's own page. Values are raw text."""

    upc: str
    category: str
    stock: str  # for example "In stock (22 available)"
    review_count: str
    description: str  # empty if the book has none


def parse_detail_page(html: str) -> BookDetail:
    """Read one book's page, or raise ParseError."""
    soup = BeautifulSoup(html, "html.parser")
    # The product table is pairs of <th>label</th><td>value</td>.
    table = {
        row.th.get_text(strip=True): row.td.get_text(strip=True)
        for row in soup.select("table.table-striped tr")
        if row.th and row.td
    }
    crumbs = soup.select("ul.breadcrumb li")  # Home / Books / Category / Title
    if "UPC" not in table or "Availability" not in table or len(crumbs) < 4:
        raise ParseError("product table or breadcrumb is missing")

    description = soup.select_one("#product_description ~ p")
    return BookDetail(
        upc=table["UPC"],
        category=crumbs[2].get_text(strip=True),
        stock=table["Availability"],
        review_count=table.get("Number of reviews", "0"),
        description=description.get_text(strip=True) if description else "",
    )


def next_page_url(html: str, page_url: str) -> str | None:
    """Return the address of the next listing page, or None on the last one."""
    link = BeautifulSoup(html, "html.parser").select_one("li.next a")
    return urljoin(page_url, link["href"]) if link else None
