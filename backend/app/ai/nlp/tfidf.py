from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List, Optional

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer


@dataclass
class TfidfFallback:
    max_features: int = 5000
    ngram_range: tuple = (1, 2)
    min_df: int = 2

    vectorizer: Optional[TfidfVectorizer] = None

    def fit(self, texts: List[str]) -> TfidfVectorizer:
        self.vectorizer = TfidfVectorizer(
            max_features=self.max_features,
            ngram_range=self.ngram_range,
            min_df=self.min_df,
            stop_words="english",
        )
        self.vectorizer.fit(texts)
        return self.vectorizer

    def transform(self, texts: List[str]):
        if not self.vectorizer:
            raise RuntimeError("TF-IDF vectorizer not fitted/loaded")
        return self.vectorizer.transform(texts)

    def save(self, path: str) -> None:
        if not self.vectorizer:
            raise RuntimeError("TF-IDF vectorizer not fitted/loaded")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self.vectorizer, path)

    def load(self, path: str) -> bool:
        if not os.path.exists(path):
            return False
        self.vectorizer = joblib.load(path)
        return True

