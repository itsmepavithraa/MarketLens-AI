# Architecture

## Data flow 
books.toscrape.com -> Fetcher -> Parser -> Cleaner -> Repository (MySQL) -> Analytics -> Dashboard

## Modules
| Module | Responsibility |
|---|---|
| config.py, logger.py | Settings and logging |
| scraper/fetcher.py | robots.txt, delay, timeout, retries, decoding |
| scraper/parser.py | HTML to records |
| scraper/crawler.py | All listing and book pages |
| storage.py | Raw and clean files in data/ |
| processing/cleaner.py | Types, validation, duplicates |
| database/ | Schema, connection, all SQL |
| pipeline.py, main.py | Join the steps, command line |
| analytics/metrics.py, ml.py | Summaries and similar books |
| dashboard/app.py | Streamlit UI; reads MySQL, falls back to CSV |

## Database
- categories(id, name UNIQUE)
- books(id, upc UNIQUE, title, url, description, category_id)
- scrape_runs(id, started_at UNIQUE, finished_at, status, pages, errors)
- price_snapshots(book_id, run_id, price, rating, in_stock, stock_count, review_count), primary key (book_id, run_id)
