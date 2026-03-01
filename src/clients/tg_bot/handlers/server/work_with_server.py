import logging

import httpx

from src.clients.config import path_URL_to_server, HEADERS
from src.clients.registration import register_user
from src.clients.tg_bot.handlers.server.endpoints import (health_endpoint,
                                                          phone_user_in_db_endpoint,
                                                          support_endpoint,
                                                          change_username_endpoint,
                                                          change_password_endpoint,
                                                          info_by_id_endpoint,
                                                          login_endpoint)

client = httpx.AsyncClient(base_url=path_URL_to_server,
                           timeout=10.0)
logger = logging.getLogger("ormatura")
error_wrong_password_login = str({'detail': 'Неверный логин или пароль'})


async def close_client():
    await client.aclose()


async def is_server_running() -> bool:
    endpoint = health_endpoint

    try:
        response = await client.get(endpoint)
        response.raise_for_status()
        if response.json().get('status') == 'ok':
            return True

    except httpx.RequestError as e:
        logger.error(f"Сервер не работает ❌ \n{e}")
    except httpx.HTTPStatusError as e:
        logger.error(f"Сервер не работает ❌ \n{e}")

    return False


async def user_in_db(phone_number: str) -> bool:
    endpoint = phone_user_in_db_endpoint

    this_headers = HEADERS.copy()
    this_headers.update({'X-Phone-Number': phone_number})

    try:
        if_user_in_bd = await client.get(endpoint, headers=this_headers)

        if_user_in_bd.raise_for_status()
        return if_user_in_bd.json().get("user_in_db", False)

    except httpx.RequestError as e:
        logger.error(f"Ошибка сервера:{e}")
        return False
    except httpx.HTTPStatusError as e:
        logger.error(f"Ошибка сервера:{e}")
        return False


async def get_ormatura_id_by_phone(phone_number: str) -> str | None:
    endpoint = phone_user_in_db_endpoint

    this_headers = HEADERS.copy()
    this_headers.update({'X-Phone-Number': phone_number})

    try:
        if_user_in_bd = await client.get(endpoint, headers=this_headers)

        if_user_in_bd.raise_for_status()
        return if_user_in_bd.json().get("id", None)

    except httpx.RequestError as e:
        logger.error(f"Ошибка сервера:{e}")
        return None
    except httpx.HTTPStatusError as e:
        logger.error(f"Ошибка сервера:{e}")
        return None


async def register_user_tg_bot(phone_number: str, username: str, password: str) -> tuple[bool, str, str]:
    success, message_text, user_data = await register_user(client, phone_number, username, password)

    return success, message_text, user_data


async def login(username: str, password: str) -> tuple[str | None, str] | None:
    endpoint = login_endpoint

    payload = {
        "username": username,
        "password": password
    }

    try:
        response = await client.post(endpoint, json=payload)
        response.raise_for_status()

        data = response.json()
        token = data.get("access_token")
        return token, ''
    except httpx.RequestError as e:
        logger.error(f"Ошибка сервера: {e}")
        return None, str(e)
    except httpx.HTTPStatusError as e:
        logger.error(f"Ошибка сервера: {e}")
        return None, str(e.response.json())


async def supporting_user(user_id: int, username: str, user_first_ser_names: str, text: str):
    endpoint = support_endpoint

    body = {
        "user_id": user_id,
        "username": username,
        "user_first_ser_names": user_first_ser_names,
        'text': text
    }
    try:
        response = await client.post(endpoint, json=body, headers=HEADERS)

        if response.status_code != 200:
            logger.info(f'Ошибка: \n{response.status_code},\nсодержание ответа сервера:\n{response.text}')

        success = response.status_code == 200

        if success:
            return True, 'Спасибо за помощь!\nМы сообщим вам, когда ошибка будет исправлена.'
        else:
            return False, f'Ошибка на стороне сервера: \n{response.status_code}'
    except httpx.RequestError as e:
        logger.error(f"Ошибка сервера:{e}")
        return False, f'Ошибка сети: \n{e}'


async def get_username_by_id(ormatura_id: str) -> str | None:
    endpoint = info_by_id_endpoint+f'?user_id={ormatura_id}'

    try:
        response = await client.get(endpoint)
        response.raise_for_status()
        data = response.json()
        return data.get("user", {}).get("username")
    except httpx.RequestError as e:
        logger.error(f"Ошибка сервера:{e}")
        return None
    except httpx.HTTPStatusError as e:
        logger.error(f"Ошибка сервера:{e}")
        return None


async def update_username(ormatura_id: str,
                          password: str,
                          new_username: str) -> tuple[bool, str]:
    # По id узнаем ник пользователя
    username = await get_username_by_id(ormatura_id)

    if not username:
        return False, 'Аккаунт не найден'

    token, error = await login(username, password)
    if not token:
        if error == error_wrong_password_login:
            return False, 'Ошибка авторизации: неверный пароль'
        return False, f'Ошибка авторизации: \n{error}'

    headers = {"Authorization": f"Bearer {token}"}

    endpoint = change_username_endpoint
    try:
        response = await client.patch(endpoint,
                                      json={'username': new_username},
                                      headers=headers)
        if response.status_code != 200:
            error = response.json()
            return False, f'Ошибка изменения username: \n{error}'
        return True, ''
    except httpx.RequestError as e:
        logger.error(f"Ошибка сервера:{e}")
        return False, f'Ошибка сети: \n{e}'


async def update_password(ormatura_id: str, password: str, new_password: str):
    # По id узнаем ник пользователя
    username = await get_username_by_id(ormatura_id)
    if not username:
        return False, 'Аккаунт не найден'

    token, error = await login(username, password)
    if not token:
        if error == error_wrong_password_login:
            return False, 'Ошибка авторизации: неверный пароль'
        return False, f'Ошибка авторизации: \n{error}'
    headers = {"Authorization": f"Bearer {token}"}

    endpoint = change_password_endpoint
    try:
        response = await client.patch(endpoint,
                                      json={'old_password': password,
                                            'new_password': new_password},
                                      headers=headers)
        if response.status_code != 200:
            error = response.json()
            return False, f'Ошибка изменения password: \n{error}'

        return True, ''
    except httpx.RequestError as e:
        return False, f'Ошибка сети: \n{e}'
