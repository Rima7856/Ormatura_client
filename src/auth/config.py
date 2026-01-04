from src.auth.settings import get_config
from src.auth.tg_bot.tests.if_testing import if_testing

data = get_config(True, True)

id_tg_bot, SECRET_KEY_FOR_REGISTRATION = data.get('id_tg_bot'), data.get('SECRET_KEY_FOR_REGISTRATION')

if not if_testing:
    path_URL_to_server = 'http://ormatura_server:8000'
else:
    path_URL_to_server = 'http://127.0.0.1:8000'

HEADERS = {'X-Secret-Key': SECRET_KEY_FOR_REGISTRATION}
