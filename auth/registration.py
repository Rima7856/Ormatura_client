import json
import requests
from auth.config import SECRET_KEY_FOR_REGISTRATION, path_URL_to_server, HEADERS
endpoint = '/auth/register'

"""Возвращает: (успех, сообщение, данные)"""
def register_user(user_id_tg_bot: int, username: str, password: str) -> tuple[bool, str, dict | str]:
    body = {
  "username": username,
  "password": password,
  "user_id_tg_bot": user_id_tg_bot
}

    response = requests.post(path_URL_to_server+endpoint,
    json=body,
    headers=HEADERS
    )
    print('Регистрация, код ошибки:', response.status_code,'содержание ответа сервера:', response.text)

    success = response.status_code == 200
    text = response.text
    if success:
        return True, 'Успешная регистрация!', response.json()
    else:
        try:
            data = response.json()
        except ValueError:
            data = response.text

        return False, f'Ошибка : {response.status_code}', data
    # """Возвращает: (успех, сообщение, данные)"""
