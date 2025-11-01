from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import joblib
import numpy as np

# Load model once at startup
model = joblib.load("D:\Development\oviya_helath\chd_model.pkl")

from . import crud, models, schemas
from .database import SessionLocal, engine, get_db

# Create all database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Oviya Health API")

# --- CORS Middleware ---
# This is crucial to allow your HTML frontend
# to communicate with this backend.
origins = [
    "null", # Allows local file:// access (for testing)
    "http://localhost",
    "http://localhost:8080",
    # Add your frontend's deployed URL here
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- API Endpoints ---

@app.get("/")
def read_root():
    return {"message": "Welcome to the Oviya Health API!"}

@app.post("/submit-survey", response_model=schemas.SurveyResponse)
def submit_survey(
    survey: schemas.SurveyResponseCreate,
    db: Session = Depends(get_db)
):
    # 1️⃣ Calculate BMI
    height_m = survey.height / 100
    bmi = round(survey.weight / (height_m ** 2), 2)

    # 2️⃣ Convert categorical strings → numeric (for model)
    def yn(value: str) -> int:
        return 1 if str(value).lower() == "yes" else 0

    male = 1 if survey.gender.lower() == "male" else 0
    current_smoker = yn(survey.currentSmoker)
    bp_meds = yn(survey.bpMeds)
    prevalent_stroke = yn(survey.prevalentStroke)
    prevalent_hyp = yn(survey.prevalentHyp)
    diabetes = yn(survey.diabetes)

    # 3️⃣ Prepare numeric feature array (match training order)
    features = [[
        male, survey.age, survey.education,
        current_smoker, survey.cigsPerDay,
        bp_meds, prevalent_stroke, prevalent_hyp,
        diabetes, survey.totChol, survey.sysBP,
        survey.diaBP, bmi, survey.heartRate, survey.glucose
    ]]

    # 4️⃣ Predict CHD
    chd_prediction = int(model.predict(features)[0])

    # 5️⃣ Save to DB
    db_response = crud.create_survey_response(
        db=db,
        survey=survey,
        bmi=bmi,
        chd_prediction=chd_prediction,
    )

    return db_response


@app.get("/dashboard-stats", response_model=schemas.DashboardStats)
def get_dashboard_data(db: Session = Depends(get_db)):
    """
    Fetch all data, aggregate it, and return the
    stats needed for the dashboard charts.
    """
    stats = crud.get_dashboard_stats(db)
    return stats

@app.get("/all-responses", response_model=list[schemas.SurveyResponse])
def get_all_responses(db: Session = Depends(get_db)):
    """
    Get all survey responses from the database.
    """
    return crud.get_all_survey_responses(db)