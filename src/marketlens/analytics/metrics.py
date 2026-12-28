"""Summaries of the clean book table."""

import numpy as np
import pandas as pd

PRICE_EDGES = [0, 20, 30, 40, 50, np.inf]
PRICE_LABELS = ["under £20", "£20-30", "£30-40", "£40-50", "£50 and over"]


def overview(books: pd.DataFrame) -> dict[str, float]:
    """Headline numbers. `books` must not be empty."""
    prices = books["price"].to_numpy(dtype=float)
    return {
        "books": len(books),
        "categories": books["category"].nunique(),
        "average_price": float(np.mean(prices)),
        "median_price": float(np.median(prices)),
        "average_rating": float(books["rating"].mean()),
        "units_in_stock": int(books["stock_count"].sum()),
    }


def by_category(books: pd.DataFrame) -> pd.DataFrame:
    return (
        books.groupby("category")
        .agg(
            books=("upc", "count"),
            average_price=("price", "mean"),
            median_price=("price", "median"),
            average_rating=("rating", "mean"),
            units_in_stock=("stock_count", "sum"),
        )
        .round(2)
        .sort_values("books", ascending=False)
        .reset_index()
    )


def price_bands(books: pd.DataFrame) -> pd.DataFrame:
    """Count books in each price range. The lower edge is included."""
    bands = pd.cut(books["price"], PRICE_EDGES, labels=PRICE_LABELS, right=False)
    counts = bands.value_counts(sort=False)
    return pd.DataFrame({"band": counts.index.astype(str), "books": counts.to_numpy()})


def value_picks(books: pd.DataFrame, min_rating: int = 4) -> pd.DataFrame:
    """Well rated books that cost less than the median of their category."""
    median = books.groupby("category")["price"].transform("median")
    picks = books[(books["rating"] >= min_rating) & (books["price"] < median)]
    return picks.assign(below_median=(median - books["price"]).round(2)).sort_values(
        "below_median", ascending=False
    )


def price_rating_correlation(books: pd.DataFrame) -> float:
    """Pearson correlation; NaN if either column never changes."""
    if books["price"].nunique() < 2 or books["rating"].nunique() < 2:
        return float("nan")
    return float(np.corrcoef(books["price"], books["rating"])[0, 1])
