from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# --- MySQL Connection Info 
# --- Build the MySQL connection URL ---
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://admin:shreekb2@database-1.cyhio2e64jps.us-east-1.rds.amazonaws.com:3306/oviya_health"

# --- Create SQLAlchemy engine and session ---
engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# --- Dependency for FastAPI routes ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
