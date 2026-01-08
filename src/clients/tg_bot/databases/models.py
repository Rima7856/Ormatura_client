# app/models.py
from sqlalchemy import Integer, Column, String, DateTime, BigInteger
# from sqlalchemy.orm import relationship
from datetime import datetime  # , UTC

from src.clients.tg_bot.databases.database import Base


class UserPhone(Base):
    __tablename__ = "user_phones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, unique=True)
    phone = Column(String(32), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)  # <- без timezone

    def __repr__(self):
        return f"<UserPhone user_id={self.user_id} phone={self.phone}>"
