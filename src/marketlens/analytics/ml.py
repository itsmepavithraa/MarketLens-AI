"""Find books with similar text, using TF-IDF and cosine similarity."""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


class SimilarBooks:
    def __init__(self, books: pd.DataFrame) -> None:
        self.books = books.reset_index(drop=True)
        text = (
            self.books["title"] + " " + self.books["category"] + " "
            + self.books["description"].fillna("")
        )
        # TF-IDF weighs words that are frequent here but rare across all books.
        self.matrix = TfidfVectorizer(stop_words="english").fit_transform(text)

    def find(self, upc: str, count: int = 5) -> pd.DataFrame:
        """Return the closest books, best first, with a `similarity` from 0 to 1."""
        matches = self.books.index[self.books["upc"] == upc]
        if matches.empty:
            raise KeyError(f"No book with UPC {upc}")
        # Rows have length 1, so the dot product equals cosine similarity.
        scores = linear_kernel(self.matrix[matches[0]], self.matrix).ravel()
        result = self.books.assign(similarity=scores.round(3)).drop(index=matches[0])
        result = result[result["similarity"] > 0]
        return result.sort_values("similarity", ascending=False).head(count)
