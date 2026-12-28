# MarketLens AI – Automated Web Scraping, Data Mining & Market Intelligence

**MarketLens AI** is a Python pipeline that scrapes a book catalogue, cleans the data, stores it in MySQL with price history, and presents it in a Streamlit dashboard.

## Project overview
Businesses need product information to understand pricing, categories, ratings and availability, and collecting it by hand is slow. This project automates that pipeline, using a practice catalogue as the data source.

The data comes from [books.toscrape.com](https://books.toscrape.com/), a practice site built for scraping. Its prices and ratings are randomly assigned, so the figures are not real market findings.

## Live demo
**[Open the dashboard](https://marketlens-ai-kgu4eiow6qy5y6pfa5xrl3.streamlit.app/)**

It shows a saved snapshot of one scrape; scrape history needs MySQL.

## Features
- **Polite scraping:** checks `robots.txt`, delays between requests, sets timeouts and retries temporary failures
- **Full catalogue crawl:** follows pagination and reads each book's detail page
- **Cleaning and validation:** typed values, duplicate removal, rejected rows saved with a reason
- **MySQL storage:** normalised tables, parameterised queries, one transaction per run, safe to re-run
- **Analysis:** overview figures, category summary, price bands and value picks
- **Similar books:** TF-IDF and cosine similarity on titles, categories and descriptions
- **Dashboard:** filters, Plotly charts, CSV download and scrape history

## Pipeline
    website -> fetch -> parse -> crawl -> clean -> MySQL -> analysis -> dashboard

Details are in [ARCHITECTURE.md](ARCHITECTURE.md) and [DECISIONS.md](DECISIONS.md).

## Tech stack
Python 3.13, Requests, BeautifulSoup, Pandas, NumPy, scikit-learn, MySQL 8, Streamlit, Plotly, Pytest

## Results of one full run
1,000 books in 50 categories from 50 listing pages, with 0 request errors and 0 rejected rows. It took about 30 minutes.

## Setup (PowerShell)
    git clone https://github.com/itsmepavithraa/MarketLens-AI.git
    cd MarketLens-AI
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m pip install -e .
    Copy-Item .env.example .env

For storage, start MySQL 8 and put your password in `.env`. Without MySQL the dashboard shows `sample/books.csv`, a saved snapshot of one scrape.

## Use
    .venv\Scripts\python main.py all               # scrape, clean and store
    .venv\Scripts\python main.py scrape --pages 2  # quick trial
    .venv\Scripts\python main.py process           # clean and store the last scrape
    .venv\Scripts\python main.py process --no-db   # clean without MySQL
    .venv\Scripts\python -m streamlit run dashboard/app.py

## Tests
    .venv\Scripts\python -m pytest

36 tests. The 3 database tests are skipped unless `MARKETLENS_TEST_DB_PORT` points to a MySQL server (with `MARKETLENS_TEST_DB_USER` and `MARKETLENS_TEST_DB_PASSWORD` if needed). They create and then delete the database `marketlens_test`.

## Limitations
- One site only; the parser depends on its current HTML
- An interrupted crawl saves nothing
- Requests run one at a time
- Recommendation quality has not been measured
- No scheduled runs

## Future enhancements
- Statistical detection of unusual prices
- Excel export and generated reports
- Additional permitted data sources
- Scheduled data collection
- Charts of price history

## Author
**Pavithraa M S**, M.Sc. Data Science

[GitHub](https://github.com/itsmepavithraa) · [LinkedIn](https://www.linkedin.com/in/mspavithraa/)
