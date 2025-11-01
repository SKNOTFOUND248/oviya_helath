from sqlalchemy.orm import Session
from . import models, schemas
from sqlalchemy import desc, func

def create_survey_response(
    db: Session,
    survey: schemas.SurveyResponseCreate,
    bmi: float,
    chd_prediction: int
):
    """
    Create a new survey response in the database.
    Converts yes/no categorical fields to numeric values.
    Keeps gender as a string (e.g., 'male'/'female').
    """
    def yn(value: str) -> int:
        return 1 if str(value).lower() == "yes" else 0

    data = survey.model_dump()

    # Convert yes/no fields to 0/1 but keep gender as string
    data.update({
        "currentSmoker": yn(survey.currentSmoker),
        "bpMeds": yn(survey.bpMeds),
        "prevalentStroke": yn(survey.prevalentStroke),
        "prevalentHyp": yn(survey.prevalentHyp),
        "diabetes": yn(survey.diabetes),
        "bmi": bmi,
        "chd_prediction": chd_prediction,
    })

    # ✅ Just to be safe: remove any non-table keys
    data.pop("male", None)

    db_response = models.SurveyResponse(**data)
    db.add(db_response)
    db.commit()
    db.refresh(db_response)
    return db_response


def get_all_survey_responses(db: Session, skip: int = 0, limit: int = 100):
    """
    Get all survey responses from the database, newest first.
    """
    return db.query(models.SurveyResponse)\
             .order_by(desc(models.SurveyResponse.created_at))\
             .offset(skip)\
             .limit(limit)\
             .all()


def get_dashboard_stats(db: Session) -> schemas.DashboardStats:
    """
    Query the database and calculate all stats needed for the dashboard.
    """
    responses = db.query(models.SurveyResponse).all()
    
    total_participants = len(responses)
    
    if total_participants == 0:
        # Return empty/default stats if no data
        return schemas.DashboardStats(
            total_participants=0, avg_age=0, avg_bmi=0, chd_risk_percentage=0,
            age_distribution={}, gender_distribution={},
            chd_breakdown={}, risk_factor_prevalence={}
        )

    # Calculate Averages
    avg_age = sum(r.age for r in responses) / total_participants
    avg_bmi = sum(r.bmi for r in responses) / total_participants
    
    # Calculate Percentages
    total_chd = sum(1 for r in responses if r.chd_prediction == 1)
    chd_risk_percentage = (total_chd / total_participants) * 100

    # Calculate Age Distribution
    age_bins = {'<30': 0, '30-39': 0, '40-49': 0, '50-59': 0, '60+': 0}
    for r in responses:
        if r.age < 30: age_bins['<30'] += 1
        elif 30 <= r.age <= 39: age_bins['30-39'] += 1
        elif 40 <= r.age <= 49: age_bins['40-49'] += 1
        elif 50 <= r.age <= 59: age_bins['50-59'] += 1
        else: age_bins['60+'] += 1

    # ✅ Gender distribution: counts of 'male'/'female'
    gender_dist = {}
    for r in responses:
        gender = (r.gender or '').lower()
        gender_dist[gender] = gender_dist.get(gender, 0) + 1

    # CHD Risk breakdown
    chd_breakdown = {
        'No Risk (0)': total_participants - total_chd,
        'At Risk (1)': total_chd
    }

    # ✅ Risk factor prevalence
    risk_factors = {
        'Current Smokers': sum(1 for r in responses if r.currentSmoker == 1),
        'Hypertensive': sum(1 for r in responses if r.prevalentHyp == 1),
        'Diabetes': sum(1 for r in responses if r.diabetes == 1)
    }
    
    return schemas.DashboardStats(
        total_participants=total_participants,
        avg_age=round(avg_age, 1),
        avg_bmi=round(avg_bmi, 1),
        chd_risk_percentage=round(chd_risk_percentage, 1),
        age_distribution=age_bins,
        gender_distribution=gender_dist,
        chd_breakdown=chd_breakdown,
        risk_factor_prevalence=risk_factors
    )
