import os
from aiogram import Bot, Dispatcher
from src.clients.config import id_tg_bot
from src.settings import settings
from aiogram.client.session.aiohttp import AiohttpSession

if not settings.DEBUG:
    proxy_url = os.getenv("BOT_PROXY")
    session = AiohttpSession(proxy=proxy_url)
else:
    session = None

bot = Bot(token=id_tg_bot, session=session)
dp = Dispatcher()
