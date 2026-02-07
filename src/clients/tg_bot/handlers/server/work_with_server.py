import logging

import requests
from src.clients.config import path_URL_to_server, HEADERS
from src.clients.registration import register_user
from src.clients.tg_bot.handlers.server.endpoints import (health_endpoint,
                                                          phone_user_in_db_endpoint,
                                                          support_endpoint)


logger = logging.getLogger("ormatura")


def is_server_running(url: str = path_URL_to_server) -> bool:
    endpoint = health_endpoint

    try:
        response = requests.get(url+endpoint, timeout=5)

        if response.status_code == 200 and response.json().get('status') == 'ok':
            return True
    except requests.exceptions.RequestException as e:
        logger.info(f"Сервер не работает ❌ \n{e}")
    return False


def user_in_db(phone_number: str) -> bool:
    endpoint = phone_user_in_db_endpoint

    this_headers = HEADERS.copy()
    this_headers.update({'X-Phone-Number': phone_number})
    if_user_in_bd = requests.get(path_URL_to_server + endpoint, headers=this_headers)

    return if_user_in_bd.json()['user_in_db']

# Регистрирует пользователя в БД


def register_user_tg_bot(phone_number: str, username: str, password: str) -> tuple[bool, str, str]:
    """Возвращает: (успех, сообщение, данные)"""
    success, message_text, user_data = register_user(phone_number, username, password)

    return success, message_text, user_data


def supporting_user(user_id: int, username: str, user_first_ser_names: str, text: str):
    endpoint = support_endpoint

    body = {
        "user_id": user_id,
        "username": username,
        "user_first_ser_names": user_first_ser_names,
        'text': text
    }

    response = requests.post(path_URL_to_server + endpoint, json=body, headers=HEADERS)

    if response.status_code != 200:
        logger.info(f'Ошибка: {response.status_code}, содержание ответа сервера: {response.text}')

    success = response.status_code == 200

    if success:
        return True, 'Ваше сообщение успешно отправлено разработчикам!'
    else:
        return False, f'Ошибка на стороне сервера {response.status_code}'


# endpoint_i = '/users/indefications'
#
# def get_all_user_indefications():
#
#     users = requests.get(path_URL_to_server + endpoint_i, headers=HEADERS)
#     if users.status_code != 200:
#         logger.info(f"Ошибка запроса:  {users.text_no}")
#         return False
#     return users.json()
