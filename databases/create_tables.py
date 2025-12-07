# create_tables.py
from databases.database import engine
from databases.models import Base

def create_tables():
    """Создает все таблицы в базе данных"""
    Base.metadata.create_all(bind=engine)
