"""
Retrain NLP disease model using doctor corrections from DB.

It pulls corrected predictions where `actual_disease` is set and uses
`input_symptoms` as additional training examples.
"""

from __future__ import annotations

import os
import sys
from typing import List, Tuple

import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app.database import SessionLocal
from app.models.prediction import Prediction

from app.ai.nlp.spacy_processor import SpacyMedicalProcessor
from app.ai.nlp.word2vec import Word2VecCBOW
from app.ai.nlp.embeddings import sentence_embedding_avg
from app.ai.disease_w2v import train_w2v_rf


def load_base_dataset(base_dir: str) -> Tuple[List[str], List[str]]:
    data_path = os.path.join(base_dir, "data", "raw", "Disease & Symptom Dataset.csv")
    df = pd.read_csv(data_path)
    df.columns = df.columns.str.strip()
    disease_col = next((c for c in df.columns if "disease" in c.lower()), None)
    symptom_cols = [c for c in df.columns if "symptom" in c.lower()]
    texts = df[symptom_cols].fillna("").astype(str).agg(" ".join, axis=1).tolist()
    labels = df[disease_col].astype(str).tolist()
    return texts, labels


def load_feedback_examples() -> Tuple[List[str], List[str]]:
    db = SessionLocal()
    try:
        rows = (
            db.query(Prediction)
            .filter(Prediction.actual_disease.isnot(None))
            .all()
        )
        texts = []
        labels = []
        for r in rows:
            texts.append(str(r.input_symptoms or ""))
            labels.append(str(r.actual_disease))
        return texts, labels
    finally:
        db.close()


def main() -> None:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base_dir, "models")

    base_texts, base_labels = load_base_dataset(base_dir)
    fb_texts, fb_labels = load_feedback_examples()

    texts = base_texts + fb_texts
    labels = base_labels + fb_labels

    proc = SpacyMedicalProcessor()
    tokenized = proc.batch_tokens(texts)

    w2v = Word2VecCBOW(vector_size=200, epochs=20, workers=4)
    w2v.train(tokenized)

    import numpy as np

    X = np.vstack([sentence_embedding_avg(toks, w2v.wv, 200) for toks in tokenized])
    res = train_w2v_rf(tokenized, X, labels, models_dir=models_dir, vector_size=200)
    print("Retrain complete:", res["metrics"], "feedback_examples=", len(fb_texts))


if __name__ == "__main__":
    main()

