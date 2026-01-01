from src.settings import get_config

data = get_config(True, True)

id_tg_bot, SECRET_KEY_FOR_REGISTRATION = data.get('id_tg_bot'), data.get('SECRET_KEY_FOR_REGISTRATION')

# API_BASE_URL = "http://localhost:8000" # URL FastAPI приложения

if_testing = True
if not if_testing:
    path_URL_to_server = 'http://web:8000/api/'
else:
    path_URL_to_server = 'http://127.0.0.1:8000'
# !
# !!
# !!! Надо секретные файлы: токен и
#       SECRET_KEY_FOR_REGISTRATION
#       засунуть в один файл .env
# !!
# !

HEADERS =  {'X-Secret-Key': SECRET_KEY_FOR_REGISTRATION}
