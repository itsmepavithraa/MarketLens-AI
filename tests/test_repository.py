"""Integration tests against a real MySQL server.

Skipped unless MARKETLENS_TEST_DB_PORT is set. They use the database
`marketlens_test` and delete it afterwards.
"""

import os

import pandas as pd
import pytest

from marketlens.config import load_settings
from marketlens.database import repository
from marketlens.database.connection import connect

PORT = os.getenv("MARKETLENS_TEST_DB_PORT")
pytestmark = pytest.mark.skipif(not PORT, reason="no test MySQL server configured")

RUN = {"started_at": "2026-01-01 10:00:00", "finished_at": "2026-01-01 10:05:00",
       "complete": True, "errors": 0, "pages": 1}


def books(price=10.5):
    return pd.DataFrame([{
        "upc": "u1", "title": "It's a “Book”", "category": "Poetry", "price": price,
        "rating": 3, "in_stock": True, "stock_count": 2, "review_count": 0,
        "description": "", "url": "https://example.test/a",
    }])


@pytest.fixture
def connection():
    settings = load_settings({
        "DB_PORT": PORT,
        "DB_USER": os.getenv("MARKETLENS_TEST_DB_USER", "root"),
        "DB_PASSWORD": os.getenv("MARKETLENS_TEST_DB_PASSWORD", ""),
        "DB_NAME": "marketlens_test",
    })
    db = connect(settings)
    repository.create_tables(db)
    yield db
    db.cursor().execute("DROP DATABASE marketlens_test")
    db.close()


def test_saving_twice_creates_no_duplicates(connection):
    first = repository.save_run(connection, RUN, books())
    second = repository.save_run(connection, RUN, books())
    assert first == second
    assert len(repository.load_latest_books(connection)) == 1
    assert repository.load_runs(connection)["books"].tolist() == [1]


def test_latest_price_wins_and_history_is_kept(connection):
    repository.save_run(connection, RUN, books(10.5))
    repository.save_run(connection, {**RUN, "started_at": "2026-01-02 10:00:00"}, books(12.0))
    latest = repository.load_latest_books(connection)
    assert latest["price"].tolist() == [12.0]
    assert latest["title"].tolist() == ["It's a “Book”"]
    assert len(repository.load_runs(connection)) == 2


def test_a_failed_save_leaves_nothing_behind(connection):
    broken = books()
    broken.loc[0, "title"] = None
    with pytest.raises(Exception):
        repository.save_run(connection, RUN, broken)
    assert repository.load_runs(connection).empty
