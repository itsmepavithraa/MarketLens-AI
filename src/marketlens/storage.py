"""Save and load the files in data/."""

import json
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from marketlens.scraper.crawler import CrawlResult

RAW_CSV = Path("data/raw/books.csv")
RUN_JSON = Path("data/raw/run.json")
CLEAN_CSV = Path("data/processed/books.csv")


def save_crawl(result: CrawlResult) -> None:
    """Keep the raw data, so cleaning can be repeated without scraping again."""
    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(result.books).to_csv(RAW_CSV, index=False, encoding="utf-8")
    info = asdict(result)
    del info["books"]
    RUN_JSON.write_text(json.dumps(info, indent=2), encoding="utf-8")


def load_crawl() -> tuple[pd.DataFrame, dict]:
    """Return the raw rows (all as text) and the information about that run."""
    raw = pd.read_csv(RAW_CSV, dtype=str, keep_default_na=False, encoding="utf-8")
    return raw, json.loads(RUN_JSON.read_text(encoding="utf-8"))
