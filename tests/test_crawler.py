from marketlens.scraper.crawler import crawl
from marketlens.scraper.fetcher import FetchError

BASE = "https://example.test/"


def listing(name, next_link=""):
    nav = f'<li class="next"><a href="{next_link}">next</a></li>' if next_link else ""
    return f"""<article class="product_pod"><p class="star-rating One"></p>
      <h3><a href="{name}.html" title="{name}">x</a></h3>
      <p class="price_color">£5.00</p><p class="availability">In stock</p></article>{nav}"""


def detail(upc, description="About it"):
    text = f'<div id="product_description"></div><p>{description}</p>' if description else ""
    return f"""<ul class="breadcrumb"><li>Home</li><li>Books</li><li>Poetry</li><li>T</li></ul>
      {text}<table class="table table-striped"><tr><th>UPC</th><td>{upc}</td></tr>
      <tr><th>Availability</th><td>In stock (3 available)</td></tr></table>"""


class FakeFetcher:
    def __init__(self, pages):
        self.pages = pages

    def fetch(self, url):
        if url not in self.pages:
            raise FetchError(f"missing {url}")
        return self.pages[url]


PAGES = {
    BASE: listing("a", "page-2.html"),
    BASE + "page-2.html": listing("b"),
    BASE + "a.html": detail("u1"),
    BASE + "b.html": detail("u2", description=""),
}


def test_follows_next_links_to_the_last_page():
    result = crawl(FakeFetcher(PAGES), BASE)
    assert [book["upc"] for book in result.books] == ["u1", "u2"]
    assert (result.pages, result.errors, result.complete) == (2, 0, True)
    assert result.books[0]["category"] == "Poetry"
    assert result.books[1]["description"] == ""


def test_page_limit_marks_the_run_incomplete():
    result = crawl(FakeFetcher(PAGES), BASE, max_pages=1)
    assert len(result.books) == 1
    assert result.complete is False


def test_one_missing_book_does_not_stop_the_crawl():
    pages = {url: html for url, html in PAGES.items() if url != BASE + "a.html"}
    result = crawl(FakeFetcher(pages), BASE)
    assert [book["upc"] for book in result.books] == ["u2"]
    assert result.errors == 1
