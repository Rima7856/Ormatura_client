# create_tables.py
from src.clients.tg_bot.databases.database import engine
from src.clients.tg_bot.databases.models import Base


def create_tables():
    """Создает все таблицы в базе данных"""
    Base.metadata.create_all(bind=engine)
