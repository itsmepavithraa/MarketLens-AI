import math

import pandas as pd
import pytest

from marketlens.analytics import metrics
from marketlens.analytics.ml import SimilarBooks


def sample():
    rows = [
        ("u1", "Space Rockets", "Science", 10.0, 5, 2, "rockets fly to planets and stars"),
        ("u2", "Planet Guide", "Science", 30.0, 3, 1, "a guide to planets and stars"),
        ("u3", "Star Atlas", "Science", 50.0, 2, 0, "maps of stars"),
        ("u4", "Bread Baking", "Food", 20.0, 4, 4, "flour, yeast and ovens"),
    ]
    return pd.DataFrame(
        rows, columns=["upc", "title", "category", "price", "rating", "stock_count", "description"]
    )


def test_overview_numbers():
    result = metrics.overview(sample())
    assert result["books"] == 4
    assert result["average_price"] == 27.5
    assert result["median_price"] == 25.0
    assert result["units_in_stock"] == 7


def test_category_summary():
    science = metrics.by_category(sample()).iloc[0]
    assert (science["category"], science["books"], science["median_price"]) == ("Science", 3, 30.0)


def test_price_band_includes_its_lower_edge():
    bands = metrics.price_bands(sample())
    assert bands["books"].tolist() == [1, 1, 1, 0, 1]


def test_value_picks_need_high_rating_and_low_price():
    assert metrics.value_picks(sample())["upc"].tolist() == ["u1"]


def test_correlation_of_constant_data_is_not_a_number():
    assert math.isnan(metrics.price_rating_correlation(sample().assign(rating=3)))


def test_similar_books_share_words():
    found = SimilarBooks(sample()).find("u1", count=2)
    assert found["upc"].iloc[0] == "u2"
    assert "u1" not in found["upc"].tolist()
    assert "u4" not in found["upc"].tolist()


def test_unknown_book_is_an_error():
    with pytest.raises(KeyError):
        SimilarBooks(sample()).find("nope")
