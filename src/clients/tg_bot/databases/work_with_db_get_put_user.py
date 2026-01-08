from src.clients.tg_bot.databases.models import UserPhone
from src.clients.tg_bot.databases.database import SessionLocal

import re


def add_user_phone(db, user_id: int, phone: str):
    if not re.match(r"^\+\d{11}$", phone):  # пример: +7XXXXXXXXXX
        raise ValueError("Некорректный номер телефона")
    user = UserPhone(user_id=user_id, phone=phone)
    db.add(user)
    db.commit()


def get_user_by_id(db: SessionLocal, user_id: int):
    return db.query(UserPhone).filter_by(user_id=user_id).first()


def get_user_by_phone(db: SessionLocal, phone: str):
    return db.query(UserPhone).filter_by(phone=phone).first()


def update_user_phone(db: SessionLocal, user_id: int, phone: str):
    user = db.query(UserPhone).filter(UserPhone.user_id == user_id).first()
    if user:
        user.phone = phone
        db.commit()
