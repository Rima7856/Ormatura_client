# app/dependencies.py
from src.clients.tg_bot.databases.database import SessionLocal


def get_db():
    return SessionLocal()
