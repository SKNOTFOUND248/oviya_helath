from sqlalchemy import Column, Integer, String, Float,DateTime
from sqlalchemy.sql import func
from .database import Base

class SurveyResponse(Base):
    __tablename__ = "survey_responses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    age = Column(Integer)
    gender = Column(String(10))  
    education = Column(Integer)
    currentSmoker = Column(Integer)
    cigsPerDay = Column(Float)
    bpMeds = Column(Integer)
    prevalentStroke = Column(Integer)
    prevalentHyp = Column(Integer)
    diabetes = Column(Integer)
    totChol = Column(Float)
    sysBP = Column(Float)
    diaBP = Column(Float)
    heartRate = Column(Float)
    glucose = Column(Float)
    height = Column(Float)
    weight = Column(Float)
    bmi = Column(Float)
    chd_prediction = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

