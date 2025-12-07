# app/dependencies.py
from databases.database import SessionLocal

def get_db():
    return SessionLocal()
