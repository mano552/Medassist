from __future__ import annotations

import re
from typing import Iterable, List

import spacy


class SpacyMedicalProcessor:
    """
    Lightweight spaCy-based preprocessing:
    - tokenize
    - lemmatize
    - stopword removal
    """

    def __init__(self, model_name: str = "en_core_web_sm") -> None:
        try:
            self.nlp = spacy.load(model_name, disable=["ner", "parser"])
        except OSError:
            # download at runtime if missing
            from spacy.cli import download

            download(model_name)
            self.nlp = spacy.load(model_name, disable=["ner", "parser"])

        self._clean_re = re.compile(r"[^a-zA-Z0-9\s_]+")
        self.custom_stop = {"patient", "doctor", "symptom", "disease", "medicine", "medication"}

    def clean(self, text: str) -> str:
        t = (text or "").lower().strip()
        t = self._clean_re.sub(" ", t)
        t = re.sub(r"\s+", " ", t).strip()
        return t

    def tokens(self, text: str) -> List[str]:
        t = self.clean(text)
        if not t:
            return []
        doc = self.nlp(t)
        out: List[str] = []
        for tok in doc:
            if tok.is_space or tok.is_punct:
                continue
            if tok.is_stop:
                continue
            lemma = tok.lemma_.strip().lower()
            if not lemma or lemma in self.custom_stop:
                continue
            if len(lemma) < 2:
                continue
            out.append(lemma)
        return out

    def batch_tokens(self, texts: Iterable[str], batch_size: int = 512) -> List[List[str]]:
        cleaned = [self.clean(t) for t in texts]
        docs = self.nlp.pipe(cleaned, batch_size=batch_size)
        result: List[List[str]] = []
        for doc in docs:
            toks: List[str] = []
            for tok in doc:
                if tok.is_space or tok.is_punct or tok.is_stop:
                    continue
                lemma = tok.lemma_.strip().lower()
                if not lemma or lemma in self.custom_stop or len(lemma) < 2:
                    continue
                toks.append(lemma)
            result.append(toks)
        return result

