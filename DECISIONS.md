# Decisions
| # | Decision | Alternatives | Why |
|---|---|---|---|
| 1 | Virtual environment per project | Global packages | Versions cannot clash with other projects |
| 2 | Pinned versions in requirements.txt | Unpinned | The same versions install next time |
| 3 | src/ layout with editable install | Flat folder, editing sys.path | Imports behave the same in tests, main.py and the dashboard |
| 4 | Settings in .env | Values in code | Passwords stay out of Git |
| 5 | Frozen dataclass for settings | Plain dict | Typos fail loudly; values cannot change by accident |
| 6 | logging module | print() | Severity levels, timestamps, file output |
| 7 | Requests + BeautifulSoup | Scrapy, Selenium | Content is in the HTML; each step stays visible |
| 8 | MySQL | SQLite, CSV | Server database with constraints and joins |
| 9 | Streamlit | Flask + React | Dashboard in pure Python |
| 10 | Own retry loop with growing waits | urllib3 Retry | Short, visible and easy to test |
| 11 | A 4xx robots.txt means allowed; 5xx stops the crawl | Ignoring robots.txt | Follows RFC 9309 |
| 12 | Parser returns raw text; cleaning is separate | Convert while parsing | Each step has one job and can be tested alone |
| 13 | Python's html.parser | lxml | No extra dependency; fast enough for this site |
| 14 | Keep raw CSV before cleaning | Clean in memory only | Cleaning can be repeated without scraping again |
| 15 | One transaction per run | Commit row by row | A failed save leaves no half run |
| 16 | Upsert on UPC | Delete and reload | No duplicates and history is kept |
| 17 | TF-IDF similarity | Price prediction | Text has real signal; random prices do not |
