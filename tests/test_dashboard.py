"""Runs the whole dashboard script with a small CSV and no database."""

from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

APP = Path(__file__).parents[1] / "dashboard" / "app.py"


def test_dashboard_shows_the_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # the app reads data/ relative to here
    monkeypatch.setenv("DB_PORT", "1")  # nothing listens, so it uses the CSV
    (tmp_path / "data" / "processed").mkdir(parents=True)
    pd.DataFrame(
        {
            "upc": ["u1", "u2"], "title": ["Star Map", "Star Guide"],
            "category": ["Science", "Science"], "price": [10.0, 20.0],
            "rating": [5, 3], "in_stock": [True, True], "stock_count": [1, 2],
            "review_count": [0, 0], "description": ["stars", "stars"],
            "url": ["https://example.test/a", "https://example.test/b"],
        }
    ).to_csv(tmp_path / "data" / "processed" / "books.csv", index=False)

    app = AppTest.from_file(str(APP), default_timeout=60).run()

    assert not app.exception
    values = {metric.label: metric.value for metric in app.metric}
    assert values["Books"] == "2"
    assert values["Average price"] == "£15.00"
