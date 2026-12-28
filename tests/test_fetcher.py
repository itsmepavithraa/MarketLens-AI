"""These tests use a fake session, so they never touch the network."""

import pytest
import requests

from marketlens.scraper.fetcher import FetchError, Fetcher

URL = "https://example.test/page.html"


def make_response(status=200, body="", content_type="text/html"):
    response = requests.Response()
    response.status_code = status
    response._content = body.encode("utf-8")
    response.headers["Content-Type"] = content_type
    response.encoding = "ISO-8859-1"  # what Requests assumes without a charset
    return response


class FakeSession:
    """Returns the prepared results in order and records each URL asked for."""

    def __init__(self, *results):
        self.results = list(results)
        self.headers = {}
        self.urls = []

    def get(self, url, timeout):
        self.urls.append(url)
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def make_fetcher(*results):
    waits = []
    session = FakeSession(*results)
    return Fetcher(delay=1.0, session=session, sleep=waits.append), session, waits


def test_pound_sign_is_decoded_correctly():
    fetcher, _, _ = make_fetcher(make_response(404), make_response(body="£51.77"))
    assert fetcher.fetch(URL) == "£51.77"


def test_robots_is_checked_first_and_only_once():
    fetcher, session, _ = make_fetcher(make_response(404), make_response(), make_response())
    fetcher.fetch(URL)
    fetcher.fetch(URL)
    assert session.urls == ["https://example.test/robots.txt", URL, URL]


def test_disallowed_page_is_not_requested():
    rules = make_response(body="User-agent: *\nDisallow: /")
    fetcher, session, _ = make_fetcher(rules)
    with pytest.raises(FetchError):
        fetcher.fetch(URL)
    assert len(session.urls) == 1


def test_temporary_failures_are_retried_with_longer_waits():
    fetcher, _, waits = make_fetcher(
        make_response(404),
        requests.Timeout(),
        make_response(503),
        make_response(body="ok"),
    )
    assert fetcher.fetch(URL) == "ok"
    assert waits == [1.0, 2.0, 4.0]


def test_gives_up_after_three_attempts():
    fetcher, session, _ = make_fetcher(
        make_response(404), *[requests.ConnectionError()] * 3
    )
    with pytest.raises(FetchError):
        fetcher.fetch(URL)
    assert len(session.urls) == 4


def test_missing_page_is_not_retried():
    fetcher, session, _ = make_fetcher(make_response(404), make_response(404))
    with pytest.raises(FetchError):
        fetcher.fetch(URL)
    assert len(session.urls) == 2


def test_unreadable_robots_stops_the_crawl():
    fetcher, session, _ = make_fetcher(*[make_response(503)] * 3)
    with pytest.raises(FetchError):
        fetcher.fetch(URL)
    assert URL not in session.urls
