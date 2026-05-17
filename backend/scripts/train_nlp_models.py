"""
Train NLP models (spaCy preprocess -> Word2Vec CBOW -> RF disease classifier) from raw CSVs.

Inputs (already present):
  backend/data/raw/Disease & Symptom Dataset.csv

Outputs:
  backend/models/word2vec_cbow.model
  backend/models/disease_w2v_rf.joblib
  backend/models/disease_w2v_meta.json
"""

from __future__ import annotations

import os
import sys
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app.ai.nlp.spacy_processor import SpacyMedicalProcessor
from app.ai.nlp.embeddings import sentence_embedding_avg
from app.ai.nlp.word2vec import Word2VecCBOW
from app.ai.disease_w2v import train_w2v_rf


def main() -> None:
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base, "data", "raw", "Disease & Symptom Dataset.csv")
    models_dir = os.path.join(base, "models")

    if not os.path.exists(data_path):
        raise FileNotFoundError(data_path)

    df = pd.read_csv(data_path)
    df.columns = df.columns.str.strip()
    disease_col = next((c for c in df.columns if "disease" in c.lower()), None)
    symptom_cols = [c for c in df.columns if "symptom" in c.lower()]
    if not disease_col or not symptom_cols:
        raise RuntimeError("Could not detect disease/symptom columns in dataset")

    # build texts
    proc = SpacyMedicalProcessor()
    symptom_texts = (
        df[symptom_cols]
        .fillna("")
        .astype(str)
        .agg(" ".join, axis=1)
        .tolist()
    )
    labels = df[disease_col].astype(str).tolist()

    tokenized = proc.batch_tokens(symptom_texts)

    # train Word2Vec first to compute vectors
    w2v = Word2VecCBOW(vector_size=200, epochs=20, workers=4)
    w2v.train(tokenized)

    X = np.vstack([sentence_embedding_avg(toks, w2v.wv, 200) for toks in tokenized])

    # now train RF and persist both (train_w2v_rf will re-train w2v, but we want the same corpus)
    result = train_w2v_rf(tokenized, X, labels, models_dir=models_dir, vector_size=200)
    print("Training complete:", result["metrics"])


if __name__ == "__main__":
    main()

