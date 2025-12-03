import requests
import json
from auth.config import SECRET_KEY_FOR_REGISTRATION, path_URL_to_server, HEADERS
from auth.registration import register_user
endpoint = '/users/indefications'

def get_all_user_indefications():
    users = requests.get(path_URL_to_server + endpoint, headers=HEADERS)
    if users.status_code != 200:
        print("Ошибка запроса:", users.text)
        return False
    return users.json()

# Пользователь в БД
def user_in_db(user_id: int) -> bool:
    list_all_user_indefications = get_all_user_indefications()
    return any(u['user_id_tg_bot'] == user_id for u in list_all_user_indefications)


# Регистрирует пользователя в БД

def register_user_tg_bot(user_id: int, username: str, password: str) -> tuple[bool, str]:
    """Возвращает: (успех, сообщение, данные)"""
    success, message_text, user_data = register_user(user_id, username, password)

    return success, message_text
















# def register_user(user_id_tg_bot: int, username: str, password: str) -> Tuple[bool, str]:
#     """Регистрирует пользователя в БД"""
#     try:
#         async with aiohttp.ClientSession() as session:
#             data = {
#                 "user_id_tg_bot": user_id_tg_bot,
#                 "username": username,
#                 "password": password
#             }
#
#             async with session.post(
#                     f"{API_BASE_URL}/auth/register",
#                     json=data,
#                     HEADERS={"Content-Type": "application/json"}
#             ) as response:
#
#                 if response.status == 200:
#                     return True, "Регистрация успешна!"
#                 else:
#                     # Пытаемся получить JSON ошибки
#                     try:
#                         error_data = await response.json()
#                         error_msg = error_data.get('detail', 'Ошибка регистрации')
#                     except:
#                         # Если не JSON, читаем как текст
#                         error_text = await response.text()
#                         error_msg = f"Ошибка сервера: {error_text}"
#
#                     return False, error_msg
#
#     except Exception as e:
#         return False, f"Ошибка соединения: {e}"
# """Обновляет username пользователя"""
# async def update_username(user_id_tg_bot: int, new_username: str) -> Tuple[bool, str]:
#
#     try:
#         async with aiohttp.ClientSession() as session:
#             data = {"username": new_username}
#             async with session.put(f"{API_BASE_URL}/auth/user/{user_id_tg_bot}/username", json=data) as response:
#                 if response.status == 200:
#                     return True, "Никнейм успешно изменен!"
#                 else:
#                     error_data = await response.json()
#                     return False, error_data.get('detail', 'Ошибка изменения')
#     except Exception as e:
#         return False, f"Ошибка соединения: {e}"
#
# """Получает данные пользователя по Telegram ID"""
# async def get_user_by_tg_id(user_id_tg_bot: int) -> Optional[dict]:
#
#     try:
#         async with aiohttp.ClientSession() as session:
#             async with session.get(f"{API_BASE_URL}/auth/user/{user_id_tg_bot}") as response:
#                 if response.status == 200:
#                     return await response.json()
#                 return None
#     except Exception as e:
#         print(f"Error getting user: {e}")
#         return None
#
# """Обновляет пароль пользователя"""
# async def update_password(user_id_tg_bot: int, new_password: str) -> Tuple[bool, str]:
#
#     try:
#         async with aiohttp.ClientSession() as session:
#             data = {"password": new_password}
#             async with session.put(f"{API_BASE_URL}/auth/user/{user_id_tg_bot}/password", json=data) as response:
#                 if response.status == 200:
#                     return True, "Пароль успешно изменен!"
#                 else:
#                     error_data = await response.json()
#                     return False, error_data.get('detail', 'Ошибка изменения')
#     except Exception as e:
#         return False, f"Ошибка соединения: {e}"
