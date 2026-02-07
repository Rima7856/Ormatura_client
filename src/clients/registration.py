import logging
import requests
from src.clients.config import path_URL_to_server, HEADERS
from src.clients.tg_bot.handlers.server.endpoints import register_endpoint

endpoint = register_endpoint

logger = logging.getLogger("ormatura")

"""Возвращает: (успех, сообщение, данные)"""


def register_user(phone_number: str, username: str, password: str) -> tuple[bool, str, dict | str]:
    body = {
        "username": username,
        "password": password,
        "phone_number": phone_number
    }

    response = requests.post(path_URL_to_server + endpoint,
                             json=body,
                             headers=HEADERS
                             )
    if response.status_code != 200:
        logger.info(f'Регистрация, код ошибки: {response.status_code}, содержание ответа сервера: {response.text}')

    success = response.status_code == 200

    if success:
        return True, 'Успешная регистрация!', response.json()
    else:
        try:
            data = response.json()
        except ValueError:
            data = response.text

        return False, f'Ошибка {response.status_code}', data
    # """Возвращает: (успех, сообщение, данные)"""
