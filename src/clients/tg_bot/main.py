from src.core.logger import setup_logger

from aiogram import Dispatcher, Bot, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.filters import Command
import asyncio

from src.clients.config import id_tg_bot, telegram_id_group_support

from src.clients.tg_bot.handlers.identify import (identify_user,
                                                  identify_answer_server,
                                                  indentify_account)  # , if_get_contact_this_user
from src.clients.tg_bot.handlers.keyboards import (menu,
                                                   nazadtomenu)
from src.clients.tg_bot.handlers.server.work_with_server import (user_in_db,
                                                                 supporting_user,
                                                                 register_user_tg_bot,
                                                                 update_username,
                                                                 update_password,
                                                                 close_client)
from src.clients.tg_bot.handlers.support import suggestion

from src.clients.tg_bot.databases.create_tables import create_tables
from src.clients.tg_bot.databases.dependencies import get_db
from src.clients.tg_bot.databases.work_with_db_get_put_user import (add_user_phone,
                                                                    update_user_phone,
                                                                    get_user_by_phone,
                                                                    get_user_by_id)

logger = setup_logger()

create_tables()

bot = Bot(token=id_tg_bot)
dp = Dispatcher()

user_has_agree_with_policy = {}
user_temp_data = {}
user_username_password = {}

@dp.message(Command('start'))
async def start_handler(message: Message):
    if not await identify_answer_server(message):
        return

    user_id = message.from_user.id

    identified = await identify_user(message, user_has_agree_with_policy, user_id, False)
    if identified:
        await message.answer('Меню', reply_markup=menu())


@dp.message(Command('menu'))
async def menu_handler(message: Message):
    if not await identify_answer_server(message):
        return
    await message.answer('Меню', reply_markup=menu())


@dp.callback_query()
async def test_inline_k(callback: CallbackQuery):
    if not await identify_answer_server(callback.message):
        return

    user_id = callback.from_user.id
    if callback.data == 'agree':
        user_has_agree_with_policy[user_id] = {'has_agree_with_policy': True}
        await callback.message.edit_text('Меню', reply_markup=menu())
        return

    identified, user_data_phone, flag_user_data_phone = await identify_user(callback.message,
                                                                            user_has_agree_with_policy, user_id, True,
                                                                            True)

    if identified:
        if callback.data == 'account':
            text_no = 'У Вас ещё нет аккаунта'
            text_yes = 'Предложи идею/задай вопрос'
            await indentify_account(user_data_phone, callback.message, text_no, text_yes, True)

        elif callback.data == 'support':
            await callback.message.edit_text('Сообщи об ошибке', reply_markup=nazadtomenu())
            user_temp_data[user_id] = {"action": "support"}

        elif callback.data == 'back':
            if user_id in user_temp_data:
                del user_temp_data[user_id]
            await callback.message.edit_text('Меню', reply_markup=menu())

        # Кнопки работы с аккаунтом
        elif flag_user_data_phone:
            if callback.data == 'reg':
                await callback.message.edit_text('Введите username пользователя:',
                                                 reply_markup=nazadtomenu())
                user_temp_data[user_id] = {"action": "registration_username"}
                # бот собирает сообщение пользваотеля,после чего разделяет его split и добаляет в бд
            elif callback.data == 'changelogin':
                await callback.message.edit_text('Введите новый никнейм', reply_markup=nazadtomenu())
                user_temp_data[user_id] = {"action": "change_username"}
                # бот собирает сообщение пользваотеля,после чего изменяет его ник в бд
            elif callback.data == 'changepassword':
                await callback.message.edit_text('Введите новый пароль', reply_markup=nazadtomenu())
                user_temp_data[user_id] = {"action": "change_password"}
                # бот собирает сообщение пользваотеля,после чего изменяет его пароль в бд
        # В случае если номер телефона не в БД у тг-бота
        else:
            await identify_user(callback.message, user_has_agree_with_policy, user_id, True)


@dp.message(F.contact)
async def get_contact(message: Message):
    if not await identify_answer_server(message):
        return

    phone = message.contact.phone_number
    if not phone.startswith('+'):
        phone = '+' + phone

    user_id = message.from_user.id
    # global if_get_contact_this_user
    #
    # if not if_get_contact_this_user.get(user_id):
    #     await message.answer("Этот аккаунт зарегистрирован с другим номером")
    #     return

    if message.contact.user_id != message.from_user.id:
        await message.answer("❌ Ошибка: пожалуйста, используйте кнопку, чтобы отправить СВОЙ номер.")
        return

    db = get_db()

    existing_by_phone = get_user_by_phone(db, phone)
    existing_by_user = get_user_by_id(db, user_id)

    db.close()

    # Убираем клавиатуру
    deleting_keyboard = await message.answer('Обновление базы данных 🔄', reply_markup=ReplyKeyboardRemove())

    # Добавить сюда логику добавления пользователя на сервер
    if existing_by_user:
        # уже есть пользователь — обновляем номер
        update_user_phone(db, user_id, phone)

        # del if_get_contact_this_user[user_id]

        text_to_remove_button = f"Ваш номер обновлен на {phone[:2] + '*' * len(phone[2:-4]) + phone[-4:]} 🔄"
    elif existing_by_phone:
        text_to_remove_button = (f"Этот номер ({phone[:2] + '*' * len(phone[2:-4]) + phone[-4:]})"
                                 "уже занят другим пользователем ❌")
    else:
        add_user_phone(db, user_id, phone)
        text_to_remove_button = f"Номер {phone[:2] + '*' * len(phone[2:-4]) + phone[-4:]} успешно сохранён! ✅"
    sent_message_id = deleting_keyboard.message_id

    await asyncio.sleep(1)
    await bot.delete_message(chat_id=message.chat.id, message_id=sent_message_id)

    await message.answer(text_to_remove_button)
    user_not_in_db_server = not await user_in_db(phone)

    if user_not_in_db_server:
        await message.answer('Введите ник и пароль в формате: НИК ПАРОЛЬ', reply_markup=nazadtomenu())
        user_temp_data[user_id] = {"action": "registration"}

        return

    identified, user_data_phone, flag_user_data_phone = await identify_user(message, user_has_agree_with_policy,
                                                                            user_id, False, True)

    if identified:
        text_no = text_to_remove_button
        text_yes = 'Предложи идею/задай вопрос'
        await indentify_account(user_data_phone, message, text_no, text_yes)


import re


def validate_input(text: str, field: str) -> tuple[bool, str]:
    if field == "username":
        if not (3 <= len(text) <= 32):
            return False, "Имя пользователя должно быть от 3 до 32 символов"
        if not re.match(r"^[a-zA-Z0-9_]+$", text):
            return False, "Имя пользователя может содержать только латинские буквы, цифры и _"
        return True, "OK"

    elif field == "password":
        if not (3 <= len(text) <= 32):
            return False, "Пароль должен быть от 3 до 32 символов"
        if re.search(r"\s", text):
            return False, "Пароль не должен содержать пробелы"
        return True, "OK"

    else:
        return False, "Неверное поле для проверки"


@dp.message(F.text)
async def handle_text_input(message: Message):
    if not await identify_answer_server(message):
        return
    user = message.from_user
    user_id = user.id
    text = message.text.strip()

    identified, user_data_phone, flag_user_data_phone = await identify_user(message, user_has_agree_with_policy,
                                                                            user_id, False, True)

    if identified:
        # Если обычное сообщение - просто выводим меню
        if user_id not in user_temp_data:
            await message.answer('Меню', reply_markup=menu())
            return

        action = user_temp_data[user_id]["action"]

        if action == 'support':
            user_first_ser_names = f"{user.first_name} {user.last_name}" if user.last_name else user.first_name
            username = user.username if user.username else ''

            success, text_success = supporting_user(user_id, username, user_first_ser_names, text)

            text_to_developer = suggestion(user_id, username, user_first_ser_names, text)
            await bot.send_message(chat_id=telegram_id_group_support, text=text_to_developer)

            if success:
                await bot.send_message(chat_id=user_id, text=text_success)

            del user_temp_data[user_id]
            return

        identified = await identify_user(message, user_has_agree_with_policy, user_id, False)
        if identified:
            phone_number = user_data_phone.phone

            # Обработка регистрации
            if action == "registration_username":

                text = text.strip()
                type_ = "username"
                valid, error_valid = validate_input(text, type_)

                if not valid:
                    await message.answer(f"❌ {error_valid}")
                    await message.answer("Введите username снова:")
                    return

                user_username_password[user_id] = {'username': text}

                await message.answer('Введите пароль пользователя:',
                                                 reply_markup=nazadtomenu())
                user_temp_data[user_id] = {"action": "registration_password"}

            elif action == "registration_password":
                text = text.strip()

                type_ = "password"
                valid, error_valid = validate_input(text, type_)

                if not valid:
                    await message.answer(f"❌ {error_valid}")
                    await message.answer("Введите пароль снова:")
                    return

                user_username_password[user_id]['password'] = text

                username = user_username_password.get(user_id).get('username')
                password = user_username_password.get(user_id).get('password')

                success, result_msg, user_data =  await register_user_tg_bot(phone_number, username, password)
                if success:
                    await message.answer(f"✅ {result_msg}", reply_markup=menu())
                elif result_msg == 'Ошибка 400':
                    await message.answer(f"❌ {user_data}. Введите: заново пароль")
                    user_temp_data[user_id] = {"action": "registration_username"}
                    return
                else:
                    await message.answer(f"❌ {result_msg}. {user_data}")
                    user_temp_data[user_id] = {"action": "registration_username"}

                await message.delete()
                del user_temp_data[user_id]

            elif action == "change_username":

                # #     Обработка смены никнейма
                # success, result_msg = await update_username(phone_number, text_no)
                #
                # if success:
                #     await message.answer(f"✅ {result_msg}", reply_markup=menu())
                # else:
                #     await message.answer(f"❌ {result_msg}")

                del user_temp_data[user_id]

            elif action == "change_password":
                # # Обработка смены пароля
                # success, result_msg = await update_password(phone_number, text_no)
                #
                # if success:
                #     await message.answer(f"✅ {result_msg}", reply_markup=menu())
                # else:
                #     await message.answer(f"❌ {result_msg}")

                del user_temp_data[user_id]


async def main():
    await dp.start_polling(bot)


async def main_wrapper():
    try:
        await main()
    finally:
        await close_client()

if __name__ == "__main__":
    logger.info("Bot starting...")
    try:
        asyncio.run(main_wrapper())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.exception(f"Bot stopped with error: {e}")
