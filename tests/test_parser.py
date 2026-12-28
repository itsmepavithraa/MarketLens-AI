from pathlib import Path

import pytest

from marketlens.scraper.parser import ParseError, parse_listing_page

PAGE_URL = "https://books.toscrape.com/"
FIXTURE = Path(__file__).parent / "fixtures" / "listing_page.html"


def card(title="A Book", price="£10.00"):
    price_tag = f'<p class="price_color">{price}</p>' if price else ""
    return f"""
    <article class="product_pod">
      <p class="star-rating Two"></p>
      <h3><a href="catalogue/x/index.html" title="{title}">A B...</a></h3>
      {price_tag}
      <p class="availability"> In stock </p>
    </article>"""


@pytest.fixture(scope="module")
def saved_books():
    return parse_listing_page(FIXTURE.read_text(encoding="utf-8"), PAGE_URL)


def test_saved_page_has_twenty_books(saved_books):
    assert len(saved_books) == 20


def test_first_book_is_read_correctly(saved_books):
    book = saved_books[0]
    assert book.title == "A Light in the Attic"
    assert book.price == "£51.77"
    assert book.rating == "Three"
    assert book.availability == "In stock"
    assert book.url == PAGE_URL + "catalogue/a-light-in-the-attic_1000/index.html"


def test_broken_book_is_skipped_but_others_are_kept():
    html = card("Good") + card("No price", price="")
    assert [book.title for book in parse_listing_page(html, PAGE_URL)] == ["Good"]


def test_page_without_books_is_an_error():
    with pytest.raises(ParseError):
        parse_listing_page("<html><body>Maintenance</body></html>", PAGE_URL)
