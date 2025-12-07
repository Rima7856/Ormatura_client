id_tg_bot= '8288714825:AAEJDqQPL4xTPlcW2zlZP0p4PDk5rZ8SIJ4'
API_BASE_URL = "http://localhost:8000" # URL FastAPI приложения
SECRET_KEY_FOR_REGISTRATION = 'TgR7#kL9@zXq2$mP5!vBn8^sFd4*wJc6%hYt1&gMr0'
SECRET_KEY_FOR_TOKEN = "your-secret-key"
path_URL_to_server = 'http://127.0.0.1:8000'

# !
# !!
# !!! Надо секретные файлы: токен и
#       SECRET_KEY_FOR_REGISTRATION, SECRET_KEY_FOR_TOKEN,
#       засунуть в один файл .env
# !!
# !

HEADERS =  {'X-Secret-Key':SECRET_KEY_FOR_REGISTRATION}