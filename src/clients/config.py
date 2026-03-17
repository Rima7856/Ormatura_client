import os
from src.settings import settings

telegram_id_developer = 5787343457
telegram_id_group_support = -1003546072901

id_tg_bot, SECRET_KEY_FOR_REGISTRATION = settings.ID_TG_BOT, settings.SECRET_KEY_FOR_REGISTRATION

HEADERS = {'X-Secret-Key': SECRET_KEY_FOR_REGISTRATION}

path_URL_to_server = "https://api.ormatura.ru/"

# IN_DOCKER = os.environ.get("IN_DOCKER", "0") == "1"

# if IN_DOCKER:
#     path_URL_to_server = "http://ormatura_server:8000"
# else:
#     path_URL_to_server = "http://127.0.0.1:8000"

print(f"Connecting to server at {path_URL_to_server}")
