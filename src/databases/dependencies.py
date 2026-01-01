# app/dependencies.py
from src.databases.database import SessionLocal


def get_db():
    return SessionLocal()
