from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Fields that the frontend sends
class SurveyResponseCreate(BaseModel):
    name: str
    age: int
    gender: str              # 'male' or 'female'
    education: int
    height: float
    weight: float
    currentSmoker: str       # "yes" or "no" from frontend
    cigsPerDay: int
    bpMeds: str              # "yes" or "no"
    prevalentStroke: str     # "yes" or "no"
    prevalentHyp: str        # "yes" or "no"
    diabetes: str            # "yes" or "no"
    totChol: float
    sysBP: float
    diaBP: float
    heartRate: float
    glucose: float


# Returned to frontend after saving
class SurveyResponse(BaseModel):
    id: int
    name: str
    age: int
    gender: str
    education: int
    height: float
    weight: float
    bmi: float
    currentSmoker: int           # ✅ changed to int (stored as 0/1 in DB)
    cigsPerDay: int
    bpMeds: int                  # ✅ int
    prevalentStroke: int         # ✅ int
    prevalentHyp: int            # ✅ int
    diabetes: int                # ✅ int
    totChol: float
    sysBP: float
    diaBP: float
    heartRate: float
    glucose: float
    chd_prediction: int
    created_at: datetime

    class Config:
        from_attributes = True   # allows reading SQLAlchemy ORM objects


# For dashboard summary visualization
class DashboardStats(BaseModel):
    total_participants: int
    avg_age: float
    avg_bmi: float
    chd_risk_percentage: float
    age_distribution: dict
    gender_distribution: dict
    chd_breakdown: dict
    risk_factor_prevalence: dict
