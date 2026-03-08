from aiogram import Bot, Dispatcher
from src.clients.config import id_tg_bot

# Bot and dispatcher instances used across the bot package
bot = Bot(token=id_tg_bot)
dp = Dispatcher()
