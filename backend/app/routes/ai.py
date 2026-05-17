from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
import json
import numpy as np

from ..ai.engine import get_ai_engine
from ..database import get_db
from ..security.auth import get_current_user, require_roles
from ..security.audit import log_action
from ..security.rate_limit import check_rate_limit, get_client_ip
from ..models.user import User, Role
from ..models.prediction import Prediction
from ..models.feedback import DoctorFeedback
from ..schemas.prediction import FeedbackCreate
from ..ai.disease_w2v import DiseaseW2VPredictor
import os

router = APIRouter(tags=["AI Engine"])

_nlp_predictor = None


def get_nlp_predictor() -> DiseaseW2VPredictor:
    global _nlp_predictor
    if _nlp_predictor is None:
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        models_dir = os.path.join(base, "models")
        _nlp_predictor = DiseaseW2VPredictor(
            models_dir=models_dir,
            w2v_path=os.path.join(models_dir, "word2vec_cbow.model"),
            rf_path=os.path.join(models_dir, "disease_w2v_rf.joblib"),
            meta_path=os.path.join(models_dir, "disease_w2v_meta.json"),
            vector_size=200,
        )
    return _nlp_predictor


class SymptomInput(BaseModel):
    symptoms: List[str]
    patient_id: Optional[int] = None


class DrugProfileInput(BaseModel):
    age: int
    sex: str           # M or F
    bp: str            # LOW / NORMAL / HIGH
    cholesterol: str   # NORMAL / HIGH
    na_to_k: float


class MedicineQuery(BaseModel):
    disease: str


class SideEffectsQuery(BaseModel):
    medicine_name: str


# ─────────────────────────────────────────────────────────────
# DISEASE PREDICTION
# ─────────────────────────────────────────────────────────────
def _nlp_prediction_available() -> bool:
    predictor = get_nlp_predictor()
    return os.path.exists(predictor.w2v_path) and os.path.exists(predictor.rf_path)


@router.post("/predict")
async def predict_disease(
    input_data: SymptomInput,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not input_data.symptoms:
        raise HTTPException(status_code=400, detail="At least one symptom is required")

    ip = get_client_ip(request)
    check_rate_limit(f"predict:user:{current_user.id}", max_requests=30, window_seconds=60, action="prediction")

    if _nlp_prediction_available():
        try:
            predictor = get_nlp_predictor()
            result = predictor.predict(input_data.symptoms)
            result["used_nlp"] = True
            result["risk_level"] = get_ai_engine()._calculate_risk(
                result["predicted_disease"], result["confidence"] / 100.0
            )
            result["recommended_department"] = get_ai_engine()._get_department(result["predicted_disease"])
            result["recommended_medicines"] = get_ai_engine().get_medicines_for_disease(
                result["predicted_disease"]
            )
        except Exception as ex:
            result = get_ai_engine().predict_disease(input_data.symptoms)
            result["used_nlp"] = False
            result["error_note"] = f"NLP fallback: {str(ex)}"
    else:
        result = get_ai_engine().predict_disease(input_data.symptoms)
        result["used_nlp"] = False

    def _sanitize_json(value):
        if isinstance(value, dict):
            return {k: _sanitize_json(v) for k, v in value.items()}
        if isinstance(value, list):
            return [_sanitize_json(v) for v in value]
        if isinstance(value, tuple):
            return tuple(_sanitize_json(v) for v in value)
        if isinstance(value, np.generic):
            return value.item()
        if isinstance(value, float):
            if np.isnan(value) or np.isinf(value):
                return None
            return value
        return value

    result = _sanitize_json(result)

    # Save prediction to DB
    prediction_record = Prediction(
        patient_id=input_data.patient_id,
        doctor_id=current_user.id if current_user.role == Role.DOCTOR else None,
        input_symptoms=", ".join(input_data.symptoms),
        predicted_disease=result["predicted_disease"],
        confidence=result["confidence"],
        risk_level=result["risk_level"],
        risk_score=result.get("risk_score", 0),
        recommended_department=result.get("recommended_department", "General Medicine"),
        recommended_medicines=json.dumps(result.get("recommended_medicines", [])),
        top_predictions=json.dumps(result.get("top_predictions", []))
    )
    db.add(prediction_record)
    db.commit()
    db.refresh(prediction_record)

    log_action(
        "PREDICT",
        user_id=current_user.id,
        user_email=current_user.email,
        user_role=current_user.role.value,
        resource=f"prediction/{prediction_record.id}",
        ip_address=ip,
        details=f"Disease: {result['predicted_disease']} | Risk: {result['risk_level']}"
    )

    result["prediction_id"] = prediction_record.id
    return {"success": True, "data": result}


@router.post("/predict-nlp")
async def predict_disease_nlp(
    input_data: SymptomInput,
    current_user: User = Depends(get_current_user),
):
    """
    Disease prediction using spaCy + Word2Vec CBOW sentence embeddings + RandomForest.
    Requires models trained via: backend/scripts/train_nlp_models.py
    """
    if not input_data.symptoms:
        raise HTTPException(status_code=400, detail="At least one symptom is required")
    predictor = get_nlp_predictor()
    if not os.path.exists(predictor.rf_path) or not os.path.exists(predictor.w2v_path):
        raise HTTPException(status_code=503, detail="NLP models not trained yet. Run scripts/train_nlp_models.py")
    result = predictor.predict(input_data.symptoms)
    ai_engine = get_ai_engine()
    result["risk_level"] = ai_engine._calculate_risk(result["predicted_disease"], (result["confidence"] / 100.0))
    result["recommended_department"] = ai_engine._get_department(result["predicted_disease"])
    result["recommended_medicines"] = ai_engine.get_medicines_for_disease(result["predicted_disease"])
    return {"success": True, "data": result}


@router.post("/explain-nlp")
async def explain_prediction_nlp(
    input_data: SymptomInput,
    current_user: User = Depends(get_current_user),
):
    predictor = get_nlp_predictor()
    if not os.path.exists(predictor.rf_path) or not os.path.exists(predictor.w2v_path):
        raise HTTPException(status_code=503, detail="NLP models not trained yet. Run scripts/train_nlp_models.py")
    explanation = predictor.shap_explain(input_data.symptoms)
    return {"success": True, "data": explanation}


# ─────────────────────────────────────────────────────────────
# DRUG RECOMMENDATION BY PATIENT PROFILE
# ─────────────────────────────────────────────────────────────
@router.post("/recommend-drug")
async def recommend_drug(
    profile: DrugProfileInput,
    current_user: User = Depends(get_current_user)
):
    ai_engine = get_ai_engine()
    result = ai_engine.recommend_drug_by_profile(
        age=profile.age,
        sex=profile.sex,
        bp=profile.bp,
        cholesterol=profile.cholesterol,
        na_to_k=profile.na_to_k
    )
    return {"success": True, "data": result}


# ─────────────────────────────────────────────────────────────
# MEDICINE RECOMMENDATION FOR DISEASE
# ─────────────────────────────────────────────────────────────
@router.post("/medicines")
async def get_medicines(
    query: MedicineQuery,
    current_user: User = Depends(get_current_user)
):
    ai_engine = get_ai_engine()
    medicines = ai_engine.get_medicines_for_disease(query.disease)
    return {
        "success": True,
        "disease": query.disease,
        "medicines": medicines
    }


# ─────────────────────────────────────────────────────────────
# SIDE EFFECTS LOOKUP
# ─────────────────────────────────────────────────────────────
@router.post("/side-effects")
async def get_side_effects(
    query: SideEffectsQuery,
    current_user: User = Depends(get_current_user)
):
    ai_engine = get_ai_engine()
    side_effects = ai_engine.get_medicine_side_effects(query.medicine_name)
    return {
        "success": True,
        "medicine": query.medicine_name,
        "side_effects": side_effects
    }


# ─────────────────────────────────────────────────────────────
# DOCTOR FEEDBACK (Human-in-the-loop)
# ─────────────────────────────────────────────────────────────
@router.post("/feedback")
async def submit_feedback(
    feedback: FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [Role.DOCTOR, Role.ADMIN]:
        raise HTTPException(status_code=403, detail="Only doctors can submit feedback")

    prediction = db.query(Prediction).filter(Prediction.id == feedback.prediction_id).first()
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")

    # Update prediction with feedback
    prediction.doctor_feedback = feedback.feedback_type
    prediction.doctor_notes = feedback.notes
    if feedback.actual_disease:
        prediction.actual_disease = feedback.actual_disease

    # Save feedback record
    fb = DoctorFeedback(
        prediction_id=feedback.prediction_id,
        doctor_id=current_user.id,
        feedback_type=feedback.feedback_type,
        actual_disease=feedback.actual_disease,
        notes=feedback.notes
    )
    db.add(fb)
    db.commit()

    return {"success": True, "message": "Feedback submitted. Thank you for improving MedAssist AI!"}


# ─────────────────────────────────────────────────────────────
# SYMPTOMS LIST (for autocomplete)
# ─────────────────────────────────────────────────────────────
@router.get("/symptoms")
async def get_symptoms(
    search: str = "",
    current_user: User = Depends(get_current_user)
):
    if search:
        ai_engine = get_ai_engine()
        symptoms = ai_engine.search_symptoms(search)
    else:
        ai_engine = get_ai_engine()
        symptoms = ai_engine.get_all_symptoms()
    return {"symptoms": symptoms, "total": len(symptoms)}


# ─────────────────────────────────────────────────────────────
# PREDICTION HISTORY
# ─────────────────────────────────────────────────────────────
@router.get("/predictions")
async def get_predictions(
    patient_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Prediction)
    if current_user.role == Role.PATIENT:
        # Patient sees only their own
        from ..models.patient import Patient
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if patient:
            query = query.filter(Prediction.patient_id == patient.id)
    elif patient_id:
        query = query.filter(Prediction.patient_id == patient_id)

    predictions = query.order_by(Prediction.created_at.desc()).limit(50).all()

    result = []
    for p in predictions:
        result.append({
            "id": p.id,
            "predicted_disease": p.predicted_disease,
            "confidence": p.confidence,
            "risk_level": p.risk_level,
            "risk_score": p.risk_score,
            "recommended_department": p.recommended_department,
            "input_symptoms": p.input_symptoms,
            "doctor_feedback": p.doctor_feedback,
            "created_at": str(p.created_at)
        })
    return {"predictions": result, "total": len(result)}


# ─────────────────────────────────────────────────────────────
# AI HEALTH CHECK
# ─────────────────────────────────────────────────────────────
@router.get("/health")
async def ai_health():
    return {
        "status": "AI Engine Ready",
        "disease_model": get_ai_engine().model is not None,
        "drug_model": get_ai_engine().drug_model is not None,
        "total_symptoms": len(get_ai_engine().symptoms_list),
        "total_diseases": len(get_ai_engine().diseases_list),
        "medicine_conditions": len(get_ai_engine().medicine_lookup),
        "department_rules": len(get_ai_engine().dept_rules)
    }
