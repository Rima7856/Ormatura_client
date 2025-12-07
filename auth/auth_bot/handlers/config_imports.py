from aiogram import Dispatcher, Bot, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.filters import Command
import asyncio

from databases.create_tables import create_tables
from databases.work_with_db_get_put_user import *

from auth.config import id_tg_bot

from auth.auth_bot.handlers.working_with_server import *
from auth.auth_bot.handlers.support import save_suggestion
from auth.auth_bot.handlers.keyboards import get_phone_button, polkonf_pravilapolz, menu, noaccount, yesaccount, noaccount_only_add_client_db, nazadtomenu
from auth.auth_bot.handlers.identify import *
