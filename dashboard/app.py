"""Streamlit dashboard. Run with: streamlit run dashboard/app.py"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Hosting services only install requirements.txt, so add src/ to the import path.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
SNAPSHOT_CSV = ROOT / "sample" / "books.csv"  # saved copy, used when there is no other data

from marketlens.analytics import metrics
from marketlens.analytics.ml import SimilarBooks
from marketlens.config import load_settings
from marketlens.database import repository
from marketlens.database.connection import connect
from marketlens.storage import CLEAN_CSV


@st.cache_data(ttl=300)
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Return (books, run history, source). Falls back to the CSV without MySQL."""
    try:
        connection = connect(load_settings())
        try:
            books = repository.load_latest_books(connection)
            runs = repository.load_runs(connection)
        finally:
            connection.close()
        if not books.empty:
            return books, runs, "MySQL"
    except Exception:
        pass  # the source shown on screen tells the user which data this is
    if CLEAN_CSV.exists():
        books = pd.read_csv(CLEAN_CSV, encoding="utf-8").fillna({"description": ""})
        return books, pd.DataFrame(), "CSV file (MySQL not available or empty)"
    if SNAPSHOT_CSV.exists():
        books = pd.read_csv(SNAPSHOT_CSV, encoding="utf-8").fillna({"description": ""})
        return books, pd.DataFrame(), "saved snapshot of an earlier scrape"
    return pd.DataFrame(), pd.DataFrame(), "none"


st.set_page_config(page_title="MarketLens AI", layout="wide")
st.title("MarketLens AI")

books, runs, source = load_data()
if books.empty:
    st.warning("No data yet. Run: python main.py all")
    st.stop()
st.caption(
    f"Source: {source}. Practice data from books.toscrape.com; "
    "its prices and ratings are randomly assigned."
)

# Filters in the sidebar apply to every tab except "Similar books".
st.sidebar.header("Filters")
chosen = st.sidebar.multiselect("Category", sorted(books["category"].unique()))
low, high = float(books["price"].min()), float(books["price"].max())
price_range = st.sidebar.slider("Price (£)", low, max(high, low + 1), (low, max(high, low + 1)))
min_rating = st.sidebar.slider("Minimum rating", 1, 5, 1)
in_stock_only = st.sidebar.checkbox("In stock only")
search = st.sidebar.text_input("Title contains")

keep = books["price"].between(*price_range) & (books["rating"] >= min_rating)
if chosen:
    keep &= books["category"].isin(chosen)
if in_stock_only:
    keep &= books["in_stock"].astype(bool)
if search:
    keep &= books["title"].str.contains(search, case=False, regex=False)
view = books[keep]

overview_tab, category_tab, books_tab, similar_tab, runs_tab = st.tabs(
    ["Overview", "Categories", "Books", "Similar books", "Scrape history"]
)

if view.empty:
    for tab in (overview_tab, category_tab, books_tab):
        tab.info("No books match these filters.")
else:
    with overview_tab:
        numbers = metrics.overview(view)
        columns = st.columns(3) + st.columns(3)  # two rows, so values are not cut off
        columns[0].metric("Books", f"{numbers['books']:,}")
        columns[1].metric("Categories", numbers["categories"])
        columns[2].metric("Average price", f"£{numbers['average_price']:.2f}")
        columns[3].metric("Average rating", f"{numbers['average_rating']:.2f} / 5")
        columns[4].metric("Units in stock", f"{numbers['units_in_stock']:,}")

        left, right = st.columns(2)
        left.plotly_chart(
            px.histogram(view, x="price", nbins=25, title="Price distribution")
        )
        ratings = view["rating"].value_counts().sort_index().reset_index()
        right.plotly_chart(px.bar(ratings, x="rating", y="count", title="Books per rating"))
        st.plotly_chart(
            px.bar(metrics.price_bands(view), x="band", y="books", title="Price bands")
        )

    with category_tab:
        summary = metrics.by_category(view)
        st.plotly_chart(
            px.bar(summary.head(15), x="category", y="books", title="Largest categories")
        )
        st.dataframe(summary, hide_index=True)

    with books_tab:
        st.subheader("Value picks: rated 4 or more, below the category median price")
        picks = metrics.value_picks(view)
        st.dataframe(
            picks[["title", "category", "price", "rating", "below_median"]], hide_index=True
        )
        st.subheader("All matching books")
        st.dataframe(
            view.drop(columns=["description"]),
            hide_index=True,
            column_config={"url": st.column_config.LinkColumn("url")},
        )
        st.download_button(
            "Download as CSV", view.to_csv(index=False), "books.csv", "text/csv"
        )

with similar_tab:
    labels = dict(zip(books["upc"], books["title"]))
    upc = st.selectbox("Pick a book", list(labels), format_func=labels.get)
    found = SimilarBooks(books).find(upc)
    st.caption("Ranked by shared words in the title, category and description (TF-IDF).")
    st.dataframe(found[["title", "category", "price", "rating", "similarity"]], hide_index=True)

with runs_tab:
    if runs.empty:
        st.info("History needs MySQL.")
    else:
        st.dataframe(runs, hide_index=True)
