from src.core.logger import setup_logger

import re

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
from src.clients.tg_bot.handlers.server.work_with_server import (
    user_in_db,
    supporting_user,
    register_user_tg_bot,
    update_username,
    update_password,
    close_client,
    get_username_by_id,
    # get_ormatura_id_by_phone
    )
from src.clients.tg_bot.handlers.support import suggestion

from src.clients.tg_bot.databases.create_tables import create_tables
from src.clients.tg_bot.databases.dependencies import get_db
from src.clients.tg_bot.databases.work_with_db_get_put_user import (add_user_phone,
                                                                    update_user_phone,
                                                                    get_user_by_phone,
                                                                    get_user_by_id,
                                                                    get_ormatura_id_by_tg_id)

logger = setup_logger()

create_tables()

bot = Bot(token=id_tg_bot)
dp = Dispatcher()

user_has_agree_with_policy = {}
user_temp_data = {}
user_username = {}
user_password = {}
user_change = {}
user_delete_messages = {}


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


def add_to_list_delete_messages_in_user_delete_messages(user_id: int, messages: list) -> None:
    user_delete_messages.setdefault(user_id, {})
    user_delete_messages[user_id].setdefault("message_delete", [])
    user_delete_messages[user_id]["message_delete"].extend(messages)


async def delete_messages_in_user_temp_data(user_id: int):
    if not user_delete_messages.get(user_id):
        return
    if not user_delete_messages[user_id].get("message_delete"):
        return

    messages_delete = user_delete_messages.get(user_id).get("message_delete")
    if not messages_delete:
        return

    for i in messages_delete:
        await bot.delete_message(chat_id=user_id, message_id=i)
        del user_delete_messages[user_id]
        return


def callback_data_back(user_id: int):
    if user_id in user_temp_data:
        del user_temp_data[user_id]
    if user_id in user_username:
        del user_username[user_id]
    if user_id in user_change:
        del user_change[user_id]


async def text_to_inline_has_acc(user_id: int, message: Message) -> str:
    ormatura_id = await get_ormatura_id_by_tg_id(get_db(), user_id)
    if not ormatura_id:
        return 'Добавьте номер телефона'
    username_ormatura = await get_username_by_id(ormatura_id)

    return f'Ваш username: {username_ormatura}'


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
            text_yes = await text_to_inline_has_acc(user_id, message=callback.message)
            await indentify_account(user_data_phone, callback.message, text_no, text_yes, True)

        elif callback.data == 'support':
            await callback.message.edit_text('Сообщи об ошибке', reply_markup=nazadtomenu())
            user_temp_data[user_id] = {"action": "support"}

        elif callback.data == 'back':
            callback_data_back(user_id)

            await callback.message.edit_text('Меню', reply_markup=menu())

        # Кнопки работы с аккаунтом
        elif flag_user_data_phone:
            if callback.data == 'reg':
                await callback.message.edit_text('Введите username пользователя:',
                                                 reply_markup=nazadtomenu())
                user_temp_data[user_id] = {"action": "registration_username"}
                # бот собирает сообщение пользваотеля,после чего разделяет его split и добаляет в бд
            elif callback.data == 'changelogin':
                this_message = await callback.message.edit_text('Введите пароль от аккаунта:',
                                                                reply_markup=nazadtomenu())
                add_to_list_delete_messages_in_user_delete_messages(user_id,
                                                                    [this_message.message_id])

                user_temp_data[user_id] = {"action": "password_reset"}
                user_change[user_id] = {"change": "username"}
                # бот собирает сообщение пользваотеля,после чего изменяет его ник в бд
            elif callback.data == 'changepassword':
                this_message = await callback.message.edit_text('Введите пароль от аккаунта:',
                                                                reply_markup=nazadtomenu())
                add_to_list_delete_messages_in_user_delete_messages(user_id, [this_message.message_id])

                user_temp_data[user_id] = {"action": "password_reset"}
                user_change[user_id] = {"change": "password"}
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

    if existing_by_user:
        update_user_phone(db, user_id, phone)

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
        await message.answer('Введите username пользователя:', reply_markup=nazadtomenu())
        user_temp_data[user_id] = {"action": "registration_username"}

        return

    identified, user_data_phone, flag_user_data_phone = await identify_user(message, user_has_agree_with_policy,
                                                                            user_id, False, True)

    if identified:
        text_no = text_to_remove_button
        text_yes = await text_to_inline_has_acc(user_id, message)
        await indentify_account(user_data_phone, message, text_no, text_yes)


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


async def validate_change_credential(user_id: int, message: Message, text: str, type_: str) -> bool:
    password = user_password.get(user_id)

    if not password:
        user_temp_data[user_id]["action"] = "password_reset"
        await message.answer("Введите пароль снова:",
                             reply_markup=nazadtomenu())
        return False

    ormatura_id = await get_ormatura_id_by_tg_id(get_db(), user_id)

    if not ormatura_id:
        await message.answer("Ошибка: пользователь не найден")
        callback_data_back(user_id)

        await message.answer('Меню', reply_markup=menu())
        return False

    text = text.strip()

    valid, error_valid = validate_input(text, type_)

    if not valid:
        await message.answer(f"❌ {error_valid}")
        if type_ == "password":
            await message.answer("Введите пароль снова:",
                                 reply_markup=nazadtomenu())
        else:
            await message.answer("Введите username снова:",
                                 reply_markup=nazadtomenu())
        return False

    return True


@dp.message(F.text)
async def handle_text_input(message: Message):
    if not await identify_answer_server(message):
        return
    user = message.from_user
    user_id = user.id
    text = message.text.strip()

    await delete_messages_in_user_temp_data(user_id)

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

            success, text_success = await supporting_user(user_id, username, user_first_ser_names, text)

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
                    await message.answer("Введите username снова:",
                                         reply_markup=nazadtomenu())
                    return

                user_username[user_id] = {'username': text}

                this_message = await message.answer('Введите пароль пользователя:',
                                                    reply_markup=nazadtomenu())
                add_to_list_delete_messages_in_user_delete_messages(user_id, [this_message.message_id])
                user_temp_data[user_id] = {"action": "registration_password"}

            elif action == "registration_password":
                text = text.strip()

                await message.delete()

                type_ = "password"
                valid, error_valid = validate_input(text, type_)

                if not valid:
                    this_message = await message.answer(f"❌ {error_valid}")
                    this_message2 = await message.answer("Введите пароль снова:",
                                                         reply_markup=nazadtomenu())
                    add_to_list_delete_messages_in_user_delete_messages(
                        user_id,
                        [this_message.message_id, this_message2.message_id])

                    return

                username = user_username.get(user_id).get('username')
                password = text

                success, result_msg, user_data = await register_user_tg_bot(
                    phone_number,
                    username,
                    password
                )
                if success:
                    await message.answer(f"✅ {result_msg}", reply_markup=menu())
                elif result_msg == 'Ошибка 400':
                    await message.answer(f"❌ {user_data}")
                    del user_username[user_id]
                    user_temp_data[user_id] = {"action": "registration_username"}
                    await message.answer("Введите username снова:",
                                         reply_markup=nazadtomenu())
                    return
                else:
                    await message.answer(f"❌ {result_msg}. {user_data}")
                    del user_username[user_id]
                    user_temp_data[user_id] = {"action": "registration_username"}
                    await message.answer("Введите username снова:",
                                         reply_markup=nazadtomenu())
                    return

                del user_temp_data[user_id]

            elif action == "password_reset":
                text = text.strip()

                await message.delete()

                type_ = "password"
                valid, error_valid = validate_input(text, type_)

                if not valid:
                    this_message = await message.answer(f"❌ {error_valid}")
                    this_message2 = await message.answer("Введите пароль снова:",
                                                         reply_markup=nazadtomenu())

                    add_to_list_delete_messages_in_user_delete_messages(
                        user_id,
                        [this_message.message_id, this_message2.message_id])
                    return

                password = text
                user_password[user_id] = {'password': password}

                if user_change.get(user_id):
                    if user_change.get(user_id).get('change') == "username":
                        user_temp_data[user_id]["action"] = "change_username"
                        await message.answer('Введите новый username:', reply_markup=nazadtomenu())
                    if user_change.get(user_id).get('change') == "password":
                        user_temp_data[user_id]["action"] = "change_password"
                        this_message = await message.answer('Введите новый пароль:', reply_markup=nazadtomenu())
                        add_to_list_delete_messages_in_user_delete_messages(user_id, [this_message.message_id])
                else:
                    callback_data_back(user_id)
                    return

            elif action == "change_username":
                text = text.strip()
                valid = await validate_change_credential(user_id, message, text, 'username')
                if not valid:
                    # callback_data_back(user_id)
                    return

                get_connect_server_message = await message.answer('Получение ответа от сервера 🔄')

                password = user_password.get(user_id).get('password')
                ormatura_id = await get_ormatura_id_by_tg_id(get_db(), user_id)
                new_username = text
                success, error = await update_username(ormatura_id, password, new_username)

                await bot.delete_message(chat_id=user_id, message_id=get_connect_server_message.message_id)

                if success:
                    await message.answer(f"✅ Ваш username успешно изменен на {new_username}", reply_markup=menu())
                else:
                    await message.answer(f"❌ {error}")

                callback_data_back(user_id)
                return

            elif action == "change_password":
                text = text.strip()

                await message.delete()

                new_password = text
                valid = await validate_change_credential(user_id, message, text, 'password')
                if not valid:
                    # callback_data_back(user_id)
                    return

                get_connect_server_message = await message.answer('Получение ответа от сервера 🔄')

                password = user_password.get(user_id).get('password')
                ormatura_id = await get_ormatura_id_by_tg_id(get_db(), user_id)
                success, error = await update_password(ormatura_id, password, new_password)

                await bot.delete_message(chat_id=user_id,
                                         message_id=get_connect_server_message.message_id)

                if success:
                    await message.answer("✅ Ваш пароль успешно изменен",
                                         reply_markup=menu())
                else:
                    await message.answer(f"❌ Ошибка: {error}")

                callback_data_back(user_id)
                return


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
