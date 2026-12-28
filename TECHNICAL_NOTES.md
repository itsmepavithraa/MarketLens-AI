# Technical notes

## Virtual environment
A private Python with its own packages, in .venv. Not committed to Git.

## Editable install (pip install -e .)
Links the package in src/ into the environment, so `import marketlens` works and code edits apply at once.

## Environment variables and python-dotenv
load_dotenv() copies .env lines into environment variables. Values already set in the real environment win.

## dataclass(frozen=True)
Generates the constructor and printing; frozen blocks reassignment. field(repr=False) hides a value when printed.

## logging
Levels: DEBUG < INFO < WARNING < ERROR < CRITICAL. A logger sends records to handlers (screen, file).
RotatingFileHandler starts a new file at a size limit and keeps a few old ones.

## pytest
Runs functions named test_*. parametrize repeats one test with several inputs.
pytest.raises checks for an expected error. tmp_path gives a temporary folder.

## HTTP with Requests
Session reuses connections and keeps headers. timeout stops endless waiting. response.content is bytes; response.text is bytes decoded using response.encoding.

## Encoding
The site sends no charset, so Requests assumed ISO-8859-1 and the pound sign became two characters. Fix: use utf-8 when no charset is sent. Limitation: a different site could use another encoding.

## robots.txt
urllib.robotparser reads the rules. books.toscrape.com returned 404 on 2026-12-28.

## Retries and backoff
Retry only timeouts, connection errors, 429 and 5xx. Waits grow (delay, 2x, 4x). The Retry-After header is not read (limitation).

## Testing without a network
A fake session and a fake sleep are passed into Fetcher (dependency injection).

## BeautifulSoup
select() returns every match of a CSS selector; select_one() returns the first or None. get_text(strip=True) returns trimmed text. tag["name"] reads an attribute. The class attribute is a list.

## urljoin
Builds a full address from the page address and a relative link.

## Pandas cleaning
to_numeric(errors="coerce") turns bad values into NaN. str.extract pulls the stock number with a regular expression. drop_duplicates(subset="upc") removes repeats.

## SQL
Parameterized queries (%s) prevent SQL injection. ON DUPLICATE KEY UPDATE is an upsert. LAST_INSERT_ID(id) returns the existing row's id. ROW_NUMBER() picks each book's newest snapshot. commit and rollback make a transaction.

## TF-IDF and cosine similarity
TF-IDF weighs words common in one text but rare overall. Cosine similarity compares the direction of two word vectors: 0 means no shared words.

## Streamlit
The script reruns on every interaction. cache_data(ttl=300) keeps loaded data for 5 minutes. AppTest runs the app in tests.
