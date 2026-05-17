from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from ..database import get_db
from ..models.user import User, Role
from ..security.auth import require_roles
from ..models.prediction import Prediction


router = APIRouter(tags=["Analytics"])


@router.get("/disease-trends")
def disease_trends(
    days: int = Query(30, gt=0, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.ADMIN, Role.DOCTOR)),
):
    cutoff = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(
            Prediction.predicted_disease.label("disease"),
            func.count(Prediction.id).label("count"),
            func.avg(Prediction.confidence).label("avg_confidence"),
        )
        .filter(Prediction.created_at >= cutoff)
        .group_by(Prediction.predicted_disease)
        .order_by(desc("count"))
        .limit(15)
        .all()
    )
    return {
        "period_days": days,
        "trends": [
            {"disease": r.disease, "count": int(r.count), "avg_confidence": round(float(r.avg_confidence or 0), 2)}
            for r in rows
        ],
    }


@router.get("/prediction-stats")
def prediction_stats(
    days: int = Query(30, gt=0, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.ADMIN, Role.DOCTOR)),
):
    cutoff = datetime.utcnow() - timedelta(days=days)
    total = db.query(func.count(Prediction.id)).filter(Prediction.created_at >= cutoff).scalar() or 0
    corrected = (
        db.query(func.count(Prediction.id))
        .filter(Prediction.created_at >= cutoff, Prediction.actual_disease.isnot(None))
        .scalar()
        or 0
    )
    correct_fb = (
        db.query(func.count(Prediction.id))
        .filter(Prediction.created_at >= cutoff, Prediction.doctor_feedback == "correct")
        .scalar()
        or 0
    )
    incorrect_fb = (
        db.query(func.count(Prediction.id))
        .filter(Prediction.created_at >= cutoff, Prediction.doctor_feedback == "incorrect")
        .scalar()
        or 0
    )
    fb_total = correct_fb + incorrect_fb
    correction_rate = round((corrected / total) * 100, 2) if total else 0.0
    feedback_accuracy = round((correct_fb / fb_total) * 100, 2) if fb_total else 0.0

    return {
        "period_days": days,
        "total_predictions": total,
        "corrected_predictions": corrected,
        "correction_rate": correction_rate,
        "doctor_feedback": {"correct": correct_fb, "incorrect": incorrect_fb, "accuracy": feedback_accuracy},
    }


@router.get("/correction-rates")
def correction_rates_by_disease(
    days: int = Query(90, gt=0, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.ADMIN)),
):
    cutoff = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(
            Prediction.predicted_disease.label("disease"),
            func.count(Prediction.id).label("total"),
            func.sum(func.case((Prediction.actual_disease.isnot(None), 1), else_=0)).label("corrected"),
        )
        .filter(Prediction.created_at >= cutoff)
        .group_by(Prediction.predicted_disease)
        .order_by(desc("total"))
        .limit(20)
        .all()
    )
    out = []
    for r in rows:
        total = int(r.total)
        corrected = int(r.corrected or 0)
        out.append(
            {
                "disease": r.disease,
                "total": total,
                "corrected": corrected,
                "correction_rate": round((corrected / total) * 100, 2) if total else 0.0,
            }
        )
    return {"period_days": days, "by_disease": out}

