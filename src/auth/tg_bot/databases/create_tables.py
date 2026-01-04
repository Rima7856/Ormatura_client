# create_tables.py
from database import engine
from models import Base


def create_tables():
    """Создает все таблицы в базе данных"""
    Base.metadata.create_all(bind=engine)
