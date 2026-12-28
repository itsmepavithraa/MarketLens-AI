"""Download web pages politely. This is the only module that uses the network."""

import logging
import time
from collections.abc import Callable
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests

USER_AGENT = "MarketLensBot/0.1 (educational project)"
RETRY_STATUSES = {429, 500, 502, 503, 504}  # failures that may be temporary

logger = logging.getLogger(__name__)


class FetchError(Exception):
    """A page could not be downloaded."""


class Fetcher:
    def __init__(
        self,
        delay: float = 1.0,
        timeout: float = 10.0,
        max_attempts: int = 3,
        session: requests.Session | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.delay = delay
        self.timeout = timeout
        self.max_attempts = max_attempts
        self.session = session or requests.Session()  # reuses the connection
        self.session.headers["User-Agent"] = USER_AGENT
        self._sleep = sleep
        self._robots: dict[str, RobotFileParser] = {}
        self._has_requested = False

    def fetch(self, url: str) -> str:
        """Return the HTML of `url`, or raise FetchError."""
        if not self._is_allowed(url):
            raise FetchError(f"robots.txt does not allow {url}")
        response = self._request(url)
        if response.status_code != 200:
            raise FetchError(f"HTTP {response.status_code} for {url}")
        # With no charset in the header, Requests assumes ISO-8859-1.
        # This site sends UTF-8, so say so or the pound sign is corrupted.
        if "charset" not in response.headers.get("Content-Type", "").lower():
            response.encoding = "utf-8"
        return response.text

    def _is_allowed(self, url: str) -> bool:
        robots_url = urljoin(url, "/robots.txt")
        if robots_url not in self._robots:
            response = self._request(robots_url)
            parser = RobotFileParser()
            if response.status_code == 200:
                parser.parse(response.text.splitlines())
            elif 400 <= response.status_code < 500:
                parser.parse([])  # no rules published: everything is allowed
            else:
                raise FetchError(f"Cannot read {robots_url}; not crawling")
            self._robots[robots_url] = parser
        return self._robots[robots_url].can_fetch(USER_AGENT, url)

    def _request(self, url: str) -> requests.Response:
        """GET with delay, timeout and retries."""
        for attempt in range(1, self.max_attempts + 1):
            if self._has_requested:
                # Wait longer after each failure: delay, then 2x, then 4x.
                self._sleep(self.delay * 2 ** (attempt - 1))
            self._has_requested = True

            try:
                response = self.session.get(url, timeout=self.timeout)
            except (requests.ConnectionError, requests.Timeout) as error:
                problem = str(error)
            except requests.RequestException as error:
                raise FetchError(f"Bad request for {url}: {error}") from error
            else:
                if response.status_code not in RETRY_STATUSES:
                    return response
                problem = f"HTTP {response.status_code}"

            logger.warning(
                "Attempt %d/%d failed for %s: %s", attempt, self.max_attempts, url, problem
            )

        raise FetchError(f"Gave up on {url} after {self.max_attempts} attempts")
