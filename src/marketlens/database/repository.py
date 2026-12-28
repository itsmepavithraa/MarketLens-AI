"""All SQL lives here. Values are always passed as parameters."""

from pathlib import Path

import pandas as pd

SCHEMA = Path(__file__).with_name("schema.sql")


def create_tables(connection) -> None:
    cursor = connection.cursor()
    for statement in SCHEMA.read_text(encoding="utf-8").split(";"):
        if statement.strip():
            cursor.execute(statement)
    cursor.close()


def save_run(connection, run: dict, books: pd.DataFrame) -> int:
    """Store one scrape in a single transaction and return its run id.

    Saving the same scrape again updates it instead of adding duplicates.
    """
    status = "success" if run["complete"] and run["errors"] == 0 else "partial"
    cursor = connection.cursor()
    try:
        # LAST_INSERT_ID(id) makes lastrowid work when the row already exists.
        cursor.execute(
            """INSERT INTO scrape_runs (started_at, finished_at, status, pages, errors)
               VALUES (%s, %s, %s, %s, %s) AS new
               ON DUPLICATE KEY UPDATE id = LAST_INSERT_ID(id),
                   finished_at = new.finished_at, status = new.status,
                   pages = new.pages, errors = new.errors""",
            (run["started_at"], run["finished_at"], status, run["pages"], run["errors"]),
        )
        run_id = cursor.lastrowid

        category_ids: dict[str, int] = {}
        for book in books.to_dict("records"):
            name = book["category"]
            if name not in category_ids:
                cursor.execute(
                    """INSERT INTO categories (name) VALUES (%s)
                       ON DUPLICATE KEY UPDATE id = LAST_INSERT_ID(id)""",
                    (name,),
                )
                category_ids[name] = cursor.lastrowid

            cursor.execute(
                """INSERT INTO books (upc, title, url, description, category_id)
                   VALUES (%s, %s, %s, %s, %s) AS new
                   ON DUPLICATE KEY UPDATE id = LAST_INSERT_ID(id),
                       title = new.title, url = new.url,
                       description = new.description, category_id = new.category_id""",
                (book["upc"], book["title"], book["url"], book["description"],
                 category_ids[name]),
            )
            book_id = cursor.lastrowid

            cursor.execute(
                """INSERT INTO price_snapshots
                       (book_id, run_id, price, rating, in_stock, stock_count, review_count)
                   VALUES (%s, %s, %s, %s, %s, %s, %s) AS new
                   ON DUPLICATE KEY UPDATE price = new.price, rating = new.rating,
                       in_stock = new.in_stock, stock_count = new.stock_count,
                       review_count = new.review_count""",
                (book_id, run_id, book["price"], book["rating"], book["in_stock"],
                 book["stock_count"], book["review_count"]),
            )
        connection.commit()
    except Exception:
        connection.rollback()  # all of the run or none of it
        raise
    finally:
        cursor.close()
    return run_id


def load_latest_books(connection) -> pd.DataFrame:
    """Each book with its most recent snapshot."""
    books = _query(connection, """
        SELECT upc, title, category, price, rating, in_stock, stock_count,
               review_count, description, url
        FROM (
            SELECT b.upc, b.title, c.name AS category, s.price, s.rating, s.in_stock,
                   s.stock_count, s.review_count, b.description, b.url,
                   ROW_NUMBER() OVER (PARTITION BY b.id ORDER BY r.started_at DESC) AS newest
            FROM books b
            JOIN categories c ON c.id = b.category_id
            JOIN price_snapshots s ON s.book_id = b.id
            JOIN scrape_runs r ON r.id = s.run_id
        ) AS ranked
        WHERE newest = 1
        ORDER BY title""")
    return books.astype({"price": float, "in_stock": bool})


def load_runs(connection) -> pd.DataFrame:
    return _query(connection, """
        SELECT r.started_at, r.finished_at, r.status, r.pages, r.errors,
               COUNT(s.book_id) AS books
        FROM scrape_runs r
        LEFT JOIN price_snapshots s ON s.run_id = r.id
        GROUP BY r.id
        ORDER BY r.started_at DESC""")


def _query(connection, sql: str) -> pd.DataFrame:
    cursor = connection.cursor()
    cursor.execute(sql)
    frame = pd.DataFrame(cursor.fetchall(), columns=cursor.column_names)
    cursor.close()
    return frame
