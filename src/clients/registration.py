import logging
import httpx
from src.clients.config import HEADERS
from src.clients.tg_bot.handlers.server.endpoints import register_endpoint
from src.clients.tg_bot.handlers.server.work_with_server import client


endpoint = register_endpoint
logger = logging.getLogger("ormatura")

"""Возвращает: (успех, сообщение, данные)"""


async def register_user(phone_number: str, username: str, password: str) -> tuple[bool, str, dict | str]:
    body = {
        "username": username,
        "password": password,
        "phone_number": phone_number
    }


    try:
        response = await client.post(endpoint,
                                 json=body,
                                 headers=HEADERS
                                 )
        if response.status_code != 200:
            logger.warning(f'Регистрация, код ошибки: {response.status_code}, содержание ответа сервера: {response.text}')

        success = response.status_code == 200
        try:
            data = response.json()
        except ValueError:
            data = response.text
        if success:
            return True, 'Успешная регистрация!', data
        else:
            return False, f'Ошибка {response.status_code}', data
            # """Возвращает: (успех, сообщение, данные)"""
    except httpx.RequestError as e:
        logger.error(f'Ошибка сети: {e}')
        return False, f'Ошибка сети: {e}', ''
