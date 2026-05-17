from __future__ import annotations

from typing import List

import numpy as np


def sentence_embedding_avg(tokens: List[str], word_vectors, vector_size: int) -> np.ndarray:
    """
    Average word vectors for given tokens.
    - word_vectors: gensim KeyedVectors-like (supports `__contains__` and `__getitem__`)
    """
    if not tokens:
        return np.zeros(vector_size, dtype=np.float32)
    vecs = []
    for t in tokens:
        if t in word_vectors:
            vecs.append(word_vectors[t])
    if not vecs:
        return np.zeros(vector_size, dtype=np.float32)
    return np.mean(np.vstack(vecs), axis=0).astype(np.float32)

