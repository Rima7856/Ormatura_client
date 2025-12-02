from aiogram import Dispatcher, Bot, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
#from emoji import emoji_class
import asyncio

from .handlers.bot_database import *
from .handlers.support import save_suggestion
from .handlers.keyboards import polkonf_pravilapolz, menu, noaccount, yesaccount
from auth.config import id_tg_bot



def check_user_agree_privacy(user_has_agree_with_policy, user_id):
    return not ((
        not user_has_agree_with_policy[user_id]['has_agree_with_policy']
        if 'has_agree_with_policy' in user_has_agree_with_policy[
        user_id] else True
    ) if user_id in user_has_agree_with_policy else True)

bot=Bot(token=id_tg_bot)
dp=Dispatcher()
user_has_agree_with_policy = {}
user_temp_data = {}
@dp.message(Command('start'))
async def start_handler(message:Message):
    user_id = message.from_user.id
    # Индефицируем согласие с политикой
    if user_in_db(user_id):
        user_has_agree_with_policy[user_id] = {'has_agree_with_policy': True}

    flag_has_agree_policy = check_user_agree_privacy(user_has_agree_with_policy, user_id)

    if not flag_has_agree_policy:
        await message.answer('Нажимая на кнопку "Подтвердить" вы соглашаетесь с политикой конфиденциальности и правилами пользованиями ТГ-бота', reply_markup=polkonf_pravilapolz())
    # Индефицируем согласие с политикой


    else:
        await message.answer('Меню', reply_markup=menu())

@dp.message(Command('menu'))
async def menu_handler(message:Message):
    await message.answer('Меню', reply_markup=menu())

@dp.callback_query()
async def test_inline_k(callback:CallbackQuery):
    user_id = callback.from_user.id

    # Индефицируем согласие с политикой
    if user_in_db(user_id):
        user_has_agree_with_policy[user_id] = {'has_agree_with_policy': True}
    # Индефицируем согласие с политикой

    if callback.data == 'agree':
        user_has_agree_with_policy[user_id] = {'has_agree_with_policy' : True} # ФЛАЖОК TRUE НА СОГЛАСИЕ С ПОЛ. КОНФ. И ПРАВИЛАМИ ПОЛЗ.
        # функция,которая добавляет в БД : АЙДИ ПОЛЬЗОВАТЕЛЯ,
        await callback.message.edit_text('Меню', reply_markup=menu())



    # Индефицируем согласие с политикой
    flag_has_agree_policy = check_user_agree_privacy(user_has_agree_with_policy, user_id)

    if not flag_has_agree_policy:
        await callback.message.edit_text('''Пожалуйста, согласитесь с политикой кофиденциальностии правилами пользованиями ТГ-бота.''', reply_markup=polkonf_pravilapolz())
    # Индефицируем согласие с политикой


    elif callback.data=='account':
        # проверка на наличие аккаунта в БД у пользователя
        if not user_in_db(user_id):
            await callback.message.edit_text('У Вас ещё нет аккаунта', reply_markup=noaccount())
        else:
            await callback.message.edit_text('Предложи идею/задай вопрос', reply_markup=yesaccount())
    elif callback.data=='support':
        await callback.message.edit_text('Сообщи об ошибке')
        user_temp_data[user_id] = {"action": "support"}
    elif callback.data == 'back':
        await callback.message.edit_text('Меню', reply_markup=menu())

    elif callback.data=='reg':
        await callback.message.edit_text('Введите ник и пароль в формате: [НИК][ПРОБЕЛ][ПАРОЛЬ]')
        user_temp_data[user_id] = {"action": "registration"}
        #бот собирает сообщение пользваотеля,после чего разделяет его split и добаляет в бд
    elif callback.data=='changelogin':
        await callback.message.edit_text('Введите новый никнейм')
        user_temp_data[user_id] = {"action": "change_username"}
        # бот собирает сообщение пользваотеля,после чего изменяет его ник в бд
    elif callback.data=='changepassword':
        await callback.message.edit_text('Введите новый пароль')
        user_temp_data[user_id] = {"action": "change_password"}
        # бот собирает сообщение пользваотеля,после чего изменяет его пароль в бд


@dp.message(F.text)
async def handle_text_input(message: Message):
    user = message.from_user
    user_id = user.id
    text = message.text.strip()

    # Индефицируем согласие с политикой
    if user_in_db(user_id):
        user_has_agree_with_policy[user_id] = {'has_agree_with_policy': True}


    flag_has_agree_policy = check_user_agree_privacy(user_has_agree_with_policy, user_id)

    if not flag_has_agree_policy:
        await message.answer(
            '''Пожалуйста, согласитесь с политикой кофиденциальностии правилами пользованиями ТГ-бота.''',
            reply_markup=polkonf_pravilapolz())
        return
    # Индефицируем согласие с политикой



    if not user_id in user_temp_data:
        await message.answer('Меню', reply_markup=menu())
        return
    action = user_temp_data[user_id]["action"]

    if action == "registration":
        # Обработка регистрации
        parts = text.split()
        if len(parts) != 2:
            await message.answer("❌ Неправильный формат. Введите: НИК ПАРОЛЬ")
            return

        username, password = parts
        success, result_msg = register_user_tg_bot(user_id, username, password)

        if success:
            await message.answer(f"✅ {result_msg}", reply_markup=menu())
        else:
            await message.answer(f"❌ {result_msg}")

        del user_temp_data[user_id]
    elif action == 'support':
        user_first_ser_names = f"{user.first_name} {user.last_name}" if user.last_name else user.first_name
        username = user.username if user.username else ''
        save_suggestion(user_id, username, user_first_ser_names, text)
        await bot.send_message(chat_id = user_id, text = 'Ваше сообщение успешно отправлено разработчикам!')
        del user_temp_data[user_id]

    # elif action == "change_username":
    #     #     Обработка смены никнейма
    #         success, result_msg = await update_username(user_id_tg_bot, text)
    #
    #         if success:
    #             await message.answer(f"✅ {result_msg}", reply_markup=menu())
    #         else:
    #             await message.answer(f"❌ {result_msg}")
    #
    #         del user_temp_data[user_id_tg_bot]

    # elif action == "change_password":
    #     # Обработка смены пароля
    #     success, result_msg = await update_password(user_id_tg_bot, text)
    #
    #     if success:
    #         await message.answer(f"✅ {result_msg}", reply_markup=menu())
    #     else:
    #         await message.answer(f"❌ {result_msg}")
    #
    #     del user_temp_data[user_id_tg_bot]


async def main():
    await dp.start_polling(bot)
if __name__ == "__main__":
    try:
        print('Бот регистрации запущен')
        asyncio.run(main())
    except Exception as e:
        print("Бот остановлен пользователем")