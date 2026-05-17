"""
MedAssist AI Engine - Complete Version
Uses all 5 datasets via trained models:
- Disease prediction (Random Forest)
- Drug recommendation by patient profile
- Medicine lookup from Side Effects dataset
- Department mapping from Medical Transcription
- Symptom lookup from Disease & Symptom dataset
"""

import joblib
import numpy as np
import os
import logging
from typing import Optional


class MedAssistAI:
    def __init__(self):
        self.model = None
        self.symptoms_list = []
        self.diseases_list = []
        self.symptom_lookup = {}
        self.disease_symptoms = {}
        self.drug_model = None
        self.drug_encoders = {}
        self.medicine_lookup = {}
        self.medicine_side_effects = {}
        self.dept_rules = {}
        self.disease_dept_map = {}
        self._load_all_models()

    def _model_path(self, filename):
        # Go up from app/ai/ → app/ → backend/ → models/
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base, "models", filename)

    def _load_all_models(self):
        logger = logging.getLogger("medassist.ai")
        # 1. Disease prediction model
        try:
            self.model = joblib.load(self._model_path("disease_model.joblib"))
            meta = joblib.load(self._model_path("symptom_binarizer.joblib"))
            self.symptoms_list = meta.get("symptoms", [])
            self.diseases_list = meta.get("diseases", [])
            logger.info(
                "Disease model loaded | %s symptoms | %s diseases",
                len(self.symptoms_list),
                len(self.diseases_list),
            )
        except Exception as e:
            logger.exception("Disease model load error: %s", e)

        # 2. Symptom lookup (Dataset 2)
        try:
            lookup = joblib.load(self._model_path("symptom_lookup.joblib"))
            self.symptom_lookup = lookup.get("symptom_to_diseases", {})
            self.disease_symptoms = lookup.get("disease_to_symptoms", {})
            logger.info("Symptom lookup loaded | %s symptoms mapped", len(self.symptom_lookup))
        except Exception as e:
            logger.exception("Symptom lookup error: %s", e)

        # 3. Drug recommendation model (Dataset 3)
        try:
            self.drug_model = joblib.load(self._model_path("drug_model.joblib"))
            self.drug_encoders = joblib.load(self._model_path("drug_encoders.joblib"))
            logger.info("Drug recommendation model loaded")
        except Exception as e:
            logger.exception("Drug model error: %s", e)

        # 4. Medicine & side effects lookup (Dataset 4)
        try:
            med_data = joblib.load(self._model_path("medicine_lookup.joblib"))
            self.medicine_lookup = med_data.get("condition_to_medicines", {})
            self.medicine_side_effects = med_data.get("medicine_side_effects", {})
            logger.info("Medicine lookup loaded | %s conditions", len(self.medicine_lookup))
        except Exception as e:
            logger.exception("Medicine lookup error: %s", e)

        # 5. Department mapping (Dataset 5)
        try:
            dept_data = joblib.load(self._model_path("department_mapping.joblib"))
            self.dept_rules = dept_data.get("disease_dept_rules", {})
            self.disease_dept_map = dept_data.get("disease_dept_map", {})
            logger.info(
                "Department mapping loaded | %s rules | %s direct mappings",
                len(self.dept_rules),
                len(self.disease_dept_map),
            )
        except Exception as e:
            logger.exception("Department mapping error: %s", e)

    # ─────────────────────────────────────────────────────────
    # DISEASE PREDICTION
    # ─────────────────────────────────────────────────────────
    def predict_disease(self, symptoms_input: list[str]) -> dict:
        """Predict disease from symptoms using Random Forest model."""
        if not self.model or not self.symptoms_list:
            return self._fallback_prediction(symptoms_input)

        input_vector = np.zeros(len(self.symptoms_list))
        matched = []

        for symptom in symptoms_input:
            sym = symptom.lower().strip().replace(" ", "_")
            if sym in self.symptoms_list:
                idx = self.symptoms_list.index(sym)
                input_vector[idx] = 1
                matched.append(sym)

        if not matched:
            return self._fallback_prediction(symptoms_input)

        prediction = self.model.predict([input_vector])[0]
        probas = self.model.predict_proba([input_vector])[0]
        probas = np.nan_to_num(probas, nan=0.0, posinf=0.0, neginf=0.0)
        if probas.sum() == 0:
            probas = np.ones_like(probas, dtype=float) / len(probas)
        confidence = float(probas.max())

        # Top 3 predictions
        top_indices = np.argsort(probas)[::-1][:3]
        top_predictions = [
            {
                "disease": str(self.model.classes_[i]),
                "probability": round(float(np.nan_to_num(probas[i], nan=0.0)) * 100, 2)
            }
            for i in top_indices if probas[i] > 0.01
        ]

        disease = str(prediction)
        risk = self._calculate_risk(disease, confidence)
        department = self._get_department(disease)
        medicines = self.get_medicines_for_disease(disease)

        return {
            "predicted_disease": disease,
            "confidence": round(confidence * 100, 2),
            "risk_level": risk,
            "risk_score": self._risk_score(risk),
            "recommended_department": department,
            "recommended_medicines": medicines,
            "top_predictions": top_predictions,
            "matched_symptoms": matched,
            "unmatched_symptoms": [s for s in symptoms_input if s.lower().strip().replace(" ", "_") not in matched],
            "input_symptoms": symptoms_input,
            "related_symptoms": self._get_related_symptoms(disease)
        }

    def _fallback_prediction(self, symptoms_input):
        text = " ".join(symptoms_input).lower()
        if any(w in text for w in ["fever", "cough", "chills", "body pain", "fatigue", "cold"]):
            disease = "Viral Infection"
        elif any(w in text for w in ["headache", "migraine", "nausea", "vomiting"]):
            disease = "Migraine"
        elif any(w in text for w in ["chest", "heart", "palpitation"]):
            disease = "Cardiac Issue"
        else:
            disease = "General Consultation Required"

        return {
            "predicted_disease": disease,
            "confidence": 65.0,
            "risk_level": "Medium",
            "risk_score": 50,
            "recommended_department": self._get_department(disease),
            "recommended_medicines": self.get_medicines_for_disease(disease),
            "top_predictions": [{"disease": disease, "probability": 65.0}],
            "matched_symptoms": [],
            "unmatched_symptoms": symptoms_input,
            "input_symptoms": symptoms_input,
            "related_symptoms": [],
            "note": "Fallback prediction — model could not match symptoms precisely"
        }

    # ─────────────────────────────────────────────────────────
    # RISK SCORING
    # ─────────────────────────────────────────────────────────
    def _calculate_risk(self, disease: str, confidence: float) -> str:
        emergency_diseases = [
            "heart attack", "stroke", "paralysis", "brain hemorrhage",
            "myocardial infarction", "pulmonary embolism", "sepsis"
        ]
        high_diseases = [
            "diabetes", "hypertension", "pneumonia", "tuberculosis",
            "hepatitis", "cancer", "leukemia", "dengue", "malaria"
        ]
        d = disease.lower()
        if any(e in d for e in emergency_diseases):
            return "Emergency"
        if any(h in d for h in high_diseases) or confidence > 0.85:
            return "High"
        if confidence > 0.65:
            return "Medium"
        return "Low"

    def _risk_score(self, risk_level: str) -> int:
        return {"Emergency": 100, "High": 75, "Medium": 50, "Low": 25}.get(risk_level, 25)

    # ─────────────────────────────────────────────────────────
    # DEPARTMENT MAPPING
    # ─────────────────────────────────────────────────────────
    def _get_department(self, disease: str) -> str:
        # 1. Direct exact match from pre-built map
        if disease in self.disease_dept_map:
            return self.disease_dept_map[disease]
        # 2. Keyword scan (longest keyword first = most specific)
        d = disease.lower()
        for kw in sorted(self.dept_rules.keys(), key=len, reverse=True):
            if kw in d:
                return self.dept_rules[kw]
        return "General Medicine"

    # ─────────────────────────────────────────────────────────
    # MEDICINE RECOMMENDATION (from Side Effects Dataset)
    # ─────────────────────────────────────────────────────────
    def get_medicines_for_disease(self, disease: str) -> list:
        """Get top medicines for a disease from Side Effects dataset."""
        d = disease.lower().strip()

        # Direct match
        if d in self.medicine_lookup:
            meds = self.medicine_lookup[d]
            return [{"name": m["name"], "drug_class": m.get("drug_class", ""), "rating": m.get("rating", "N/A")} for m in meds[:5]]

        # Partial match
        for condition, meds in self.medicine_lookup.items():
            if d in condition or condition in d:
                return [{"name": m["name"], "drug_class": m.get("drug_class", ""), "rating": m.get("rating", "N/A")} for m in meds[:5]]

        # Fallback hardcoded
        return self._fallback_medicines(disease)

    def _fallback_medicines(self, disease: str) -> list:
        fallback = {
            "viral infection": [{"name": "Paracetamol 500mg", "drug_class": "Analgesic", "rating": "85%"},
                                 {"name": "Cetirizine 10mg", "drug_class": "Antihistamine", "rating": "80%"}],
            "migraine": [{"name": "Sumatriptan 50mg", "drug_class": "Triptan", "rating": "88%"},
                         {"name": "Ibuprofen 400mg", "drug_class": "NSAID", "rating": "82%"}],
            "diabetes": [{"name": "Metformin 500mg", "drug_class": "Biguanide", "rating": "90%"},
                         {"name": "Glipizide 5mg", "drug_class": "Sulfonylurea", "rating": "85%"}],
            "hypertension": [{"name": "Amlodipine 5mg", "drug_class": "Calcium Channel Blocker", "rating": "88%"},
                              {"name": "Lisinopril 10mg", "drug_class": "ACE Inhibitor", "rating": "87%"}],
        }
        d = disease.lower()
        for key, meds in fallback.items():
            if key in d:
                return meds
        return [{"name": "Consult Doctor for prescription", "drug_class": "", "rating": "N/A"}]

    def get_medicine_side_effects(self, medicine_name: str) -> str:
        """Get side effects for a specific medicine."""
        key = medicine_name.lower().strip()
        return self.medicine_side_effects.get(key, "Side effects information not available. Consult your doctor.")

    # ─────────────────────────────────────────────────────────
    # DRUG RECOMMENDATION BY PATIENT PROFILE (Drug Dataset)
    # ─────────────────────────────────────────────────────────
    def recommend_drug_by_profile(self, age: int, sex: str, bp: str, cholesterol: str, na_to_k: float) -> dict:
        """Recommend drug based on patient profile using Drug Dataset model."""
        if not self.drug_model or not self.drug_encoders:
            return {"error": "Drug model not loaded"}

        try:
            le_sex = self.drug_encoders['le_sex']
            le_bp = self.drug_encoders['le_bp']
            le_chol = self.drug_encoders['le_chol']
            le_drug = self.drug_encoders['le_drug']

            sex_enc = le_sex.transform([sex.upper()])[0]
            bp_enc = le_bp.transform([bp.upper()])[0]
            chol_enc = le_chol.transform([cholesterol.upper()])[0]

            features = np.array([[age, sex_enc, bp_enc, chol_enc, na_to_k]])
            pred = self.drug_model.predict(features)[0]
            proba = self.drug_model.predict_proba(features)[0].max()
            drug_name = le_drug.inverse_transform([pred])[0]

            return {
                "recommended_drug": drug_name,
                "confidence": round(float(proba) * 100, 2),
                "patient_profile": {
                    "age": age, "sex": sex, "bp": bp,
                    "cholesterol": cholesterol, "na_to_k": na_to_k
                }
            }
        except Exception as e:
            return {"error": f"Drug recommendation failed: {str(e)}"}

    # ─────────────────────────────────────────────────────────
    # RELATED SYMPTOMS (from Symptom Lookup)
    # ─────────────────────────────────────────────────────────
    def _get_related_symptoms(self, disease: str) -> list:
        return self.disease_symptoms.get(disease, [])[:8]

    def get_all_symptoms(self) -> list:
        """Return all known symptoms for autocomplete."""
        return sorted(self.symptoms_list)

    def search_symptoms(self, query: str) -> list:
        """Search symptoms by partial match."""
        q = query.lower().strip()
        return [s for s in self.symptoms_list if q in s.lower()][:20]


_ai_engine: Optional[MedAssistAI] = None


def get_ai_engine() -> MedAssistAI:
    """
    Lazily initialize the AI engine.
    Avoids import-time crashes and speeds up app startup.
    """
    global _ai_engine
    if _ai_engine is None:
        _ai_engine = MedAssistAI()
    return _ai_engine
