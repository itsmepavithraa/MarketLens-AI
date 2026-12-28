"""Turn raw scraped text into typed, validated, duplicate-free data."""

import logging

import pandas as pd

logger = logging.getLogger(__name__)

RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
COLUMNS = [
    "upc", "title", "category", "price", "rating", "in_stock",
    "stock_count", "review_count", "description", "url",
]


def clean_books(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (clean rows, rejected rows with a `reason` column)."""
    data = pd.DataFrame(index=raw.index)
    for column in ["upc", "title", "category", "description", "url"]:
        data[column] = raw[column].fillna("").str.strip()

    # errors="coerce" turns unreadable values into NaN, which we reject below.
    data["price"] = pd.to_numeric(
        raw["price"].str.replace("£", "", regex=False).str.strip(), errors="coerce"
    )
    data["rating"] = raw["rating"].map(RATING_WORDS)
    data["in_stock"] = raw["stock"].str.startswith("In stock")
    count = raw["stock"].str.extract(r"\((\d+) available\)")[0]
    data["stock_count"] = pd.to_numeric(count, errors="coerce").fillna(0).astype(int)
    data["review_count"] = (
        pd.to_numeric(raw["review_count"], errors="coerce").fillna(0).astype(int)
    )

    # Each rule marks bad rows; the first rule that matches gives the reason.
    reason = pd.Series("", index=raw.index)
    rules = [
        (data["upc"] == "", "missing UPC"),
        (data["title"] == "", "missing title"),
        (data["category"] == "", "missing category"),
        (~(data["price"] > 0), "invalid price"),
        (data["rating"].isna(), "invalid rating"),
    ]
    for bad, text in rules:
        reason[bad & (reason == "")] = text

    rejected = raw[reason != ""].assign(reason=reason[reason != ""])
    clean = data[reason == ""].drop_duplicates(subset="upc", keep="last")
    duplicates = int((reason == "").sum()) - len(clean)
    logger.info(
        "Cleaned %d rows: %d kept, %d rejected, %d duplicates",
        len(raw), len(clean), len(rejected), duplicates,
    )
    clean = clean.astype({"rating": int})
    return clean[COLUMNS].reset_index(drop=True), rejected
