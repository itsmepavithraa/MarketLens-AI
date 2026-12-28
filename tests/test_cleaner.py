import pandas as pd

from marketlens.processing.cleaner import clean_books


def raw_row(**changes):
    row = {
        "upc": "u1", "title": " A Book ", "category": "Poetry", "price": "£51.77",
        "rating": "Three", "stock": "In stock (22 available)", "review_count": "0",
        "description": "", "url": "https://example.test/a",
    }
    return {**row, **changes}


def test_text_is_converted_to_proper_types():
    clean, rejected = clean_books(pd.DataFrame([raw_row()]))
    book = clean.iloc[0]
    assert book["title"] == "A Book"
    assert book["price"] == 51.77
    assert book["rating"] == 3
    assert book["in_stock"]
    assert book["stock_count"] == 22
    assert rejected.empty


def test_out_of_stock_has_zero_count():
    clean, _ = clean_books(pd.DataFrame([raw_row(stock="Out of stock")]))
    assert not clean.iloc[0]["in_stock"]
    assert clean.iloc[0]["stock_count"] == 0


def test_bad_rows_are_rejected_with_a_reason():
    raw = pd.DataFrame([raw_row(), raw_row(upc="u2", price="free"), raw_row(upc="u3", rating="Six")])
    clean, rejected = clean_books(raw)
    assert list(clean["upc"]) == ["u1"]
    assert list(rejected["reason"]) == ["invalid price", "invalid rating"]


def test_duplicate_upc_keeps_the_latest_row():
    raw = pd.DataFrame([raw_row(price="£10.00"), raw_row(price="£12.00")])
    clean, _ = clean_books(raw)
    assert list(clean["price"]) == [12.0]
