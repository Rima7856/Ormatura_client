from src.clients.tg_bot.databases.models import UserPhone
from src.clients.tg_bot.databases.database import SessionLocal
from src.clients.tg_bot.handlers.server.work_with_server import get_ormatura_id_by_phone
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


async def get_ormatura_id_by_tg_id(db: SessionLocal, tg_id: int) -> str | None:
    user = get_user_by_id(db, tg_id)
    if not user:
        return None
    phone = user.phone

    if not phone:
        return None

    ormatura_id = await get_ormatura_id_by_phone(phone)

    return ormatura_id
