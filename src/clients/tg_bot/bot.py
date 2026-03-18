import os
from aiogram import Bot, Dispatcher
from src.clients.config import id_tg_bot
from aiogram.client.session.aiohttp import AiohttpSession

# Bot and dispatcher instances used across the bot package
proxy_url = os.getenv("BOT_PROXY")
session = AiohttpSession(proxy=proxy_url)

bot = Bot(token=id_tg_bot, session=session)
dp = Dispatcher()
