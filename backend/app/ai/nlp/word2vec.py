from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List, Optional

from gensim.models import Word2Vec


@dataclass
class Word2VecCBOW:
    vector_size: int = 200
    window: int = 5
    min_count: int = 2
    workers: int = 4
    epochs: int = 20
    seed: int = 42

    model: Optional[Word2Vec] = None

    def train(self, corpus: List[List[str]]) -> Word2Vec:
        self.model = Word2Vec(
            sentences=corpus,
            vector_size=self.vector_size,
            window=self.window,
            min_count=self.min_count,
            sg=0,  # CBOW
            workers=self.workers,
            epochs=self.epochs,
            seed=self.seed,
        )
        return self.model

    def save(self, path: str) -> None:
        if not self.model:
            raise RuntimeError("Word2Vec model not trained/loaded")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.model.save(path)

    def load(self, path: str) -> bool:
        if not os.path.exists(path):
            return False
        self.model = Word2Vec.load(path)
        return True

    @property
    def wv(self):
        if not self.model:
            raise RuntimeError("Word2Vec model not trained/loaded")
        return self.model.wv

