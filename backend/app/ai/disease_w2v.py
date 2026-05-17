from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import List, Dict, Optional

import joblib
import numpy as np
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from sklearn.model_selection import train_test_split

from .nlp.spacy_processor import SpacyMedicalProcessor
from .nlp.word2vec import Word2VecCBOW
from .nlp.embeddings import sentence_embedding_avg
from .persistence import save_versioned


@dataclass
class DiseaseW2VPredictor:
    models_dir: str
    w2v_path: str
    rf_path: str
    meta_path: str
    vector_size: int = 200

    spacy_proc: Optional[SpacyMedicalProcessor] = None
    w2v: Optional[Word2VecCBOW] = None
    rf: Optional[RandomForestClassifier] = None
    classes_: Optional[List[str]] = None

    def _ensure(self) -> None:
        if self.spacy_proc is None:
            self.spacy_proc = SpacyMedicalProcessor()
        if self.w2v is None:
            self.w2v = Word2VecCBOW(vector_size=self.vector_size)
            self.w2v.load(self.w2v_path)
        if self.rf is None:
            bundle = joblib.load(self.rf_path)
            self.rf = bundle["model"]
            self.classes_ = bundle["classes"]

    def embed_symptoms(self, symptoms: List[str]) -> np.ndarray:
        self._ensure()
        text = " ".join(symptoms)
        toks = self.spacy_proc.tokens(text)
        return sentence_embedding_avg(toks, self.w2v.wv, self.vector_size)

    def predict(self, symptoms: List[str], top_k: int = 3) -> Dict:
        self._ensure()
        x = self.embed_symptoms(symptoms).reshape(1, -1)
        proba = self.rf.predict_proba(x)[0]
        proba = np.nan_to_num(proba, nan=0.0, posinf=0.0, neginf=0.0)
        if proba.sum() == 0:
            proba = np.ones_like(proba, dtype=float) / len(proba)
        top_idx = np.argsort(proba)[::-1][:top_k]
        top = [
            {
                "disease": self.classes_[i],
                "probability": round(float(np.nan_to_num(proba[i], nan=0.0)) * 100, 2)
            }
            for i in top_idx
        ]
        pred = top[0]["disease"]
        conf = round(float(np.nan_to_num(proba[top_idx[0]], nan=0.0)) * 100, 2)
        return {"predicted_disease": pred, "confidence": conf, "top_predictions": top}

    def shap_explain(self, symptoms: List[str]) -> Dict:
        self._ensure()
        x = self.embed_symptoms(symptoms).reshape(1, -1)
        explainer = shap.TreeExplainer(self.rf)
        shap_values = explainer.shap_values(x)
        # multi-class => pick predicted class
        class_idx = int(np.argmax(self.rf.predict_proba(x)[0]))
        sv = shap_values[class_idx][0] if isinstance(shap_values, list) else shap_values[0]
        top_dims = np.argsort(np.abs(sv))[::-1][:10]
        return {
            "predicted_class": self.classes_[class_idx],
            "top_dimensions": top_dims.tolist(),
            "shap_values": [float(sv[i]) for i in top_dims],
            "note": "Dimensions correspond to Word2Vec averaged embedding components (not human-readable words).",
        }


def train_w2v_rf(
    corpus_tokens: List[List[str]],
    X_vectors: np.ndarray,
    y_labels: List[str],
    models_dir: str,
    vector_size: int = 200,
) -> Dict:
    os.makedirs(models_dir, exist_ok=True)
    w2v_path = os.path.join(models_dir, "word2vec_cbow.model")
    rf_path = os.path.join(models_dir, "disease_w2v_rf.joblib")
    meta_path = os.path.join(models_dir, "disease_w2v_meta.json")

    # Train Word2Vec
    w2v = Word2VecCBOW(vector_size=vector_size, epochs=20, workers=4)
    w2v.train(corpus_tokens)
    w2v.save(w2v_path)

    # Train RF
    X_train, X_test, y_train, y_test = train_test_split(
        X_vectors, y_labels, test_size=0.2, random_state=42, stratify=y_labels
    )
    rf = RandomForestClassifier(
        n_estimators=300,
        max_depth=25,
        min_samples_split=4,
        min_samples_leaf=2,
        n_jobs=-1,
        random_state=42,
        class_weight="balanced",
    )
    rf.fit(X_train, y_train)

    pred = rf.predict(X_test)
    acc = float(accuracy_score(y_test, pred))
    pr, rc, f1, _ = precision_recall_fscore_support(y_test, pred, average="weighted", zero_division=0)
    cm = confusion_matrix(y_test, pred).tolist()

    classes = list(rf.classes_)
    meta = {"accuracy": acc, "precision_w": float(pr), "recall_w": float(rc), "f1_w": float(f1), "confusion_matrix": cm}
    # Save stable "current" files
    joblib.dump({"model": rf, "classes": classes, "vector_size": vector_size}, rf_path)
    # Save versioned bundle for traceability
    save_versioned({"model": rf, "classes": classes, "vector_size": vector_size}, models_dir, "disease_w2v_rf", meta)

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return {"w2v_path": w2v_path, "rf_path": rf_path, "meta_path": meta_path, "metrics": meta}

