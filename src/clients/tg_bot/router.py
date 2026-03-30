import asyncio
import re

from aiogram import F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from src.clients.config import telegram_id_group_support
from src.clients.tg_bot.bot import bot, dp
from src.clients.tg_bot.handlers.identify import (identify_user,
                                                  identify_answer_server,
                                                  indentify_account)
from src.clients.tg_bot.handlers.keyboards import (menu,
                                                   nazadtomenu)
from src.clients.tg_bot.handlers.server.work_with_server import (
    user_in_db,
    supporting_user,
    register_user_tg_bot,
    update_username,
    update_password,
    get_username_by_id,
    login,
    validate_error_and_token
)
from src.clients.tg_bot.handlers.support import suggestion
from src.clients.tg_bot.databases.dependencies import get_db
from src.clients.tg_bot.databases.work_with_db_get_put_user import (
    add_user_phone,
    update_user_phone,
    get_user_by_phone,
    get_user_by_id,
    get_ormatura_id_by_tg_id,
)

user_has_agree_with_policy = {}


class UserStates(StatesGroup):
    support = State()
    registration_username = State()
    registration_password = State()
    password_reset_current = State()
    change_username = State()
    change_password = State()


async def schedule_delete(state: FSMContext, message_id: int) -> None:
    data = await state.get_data()
    messages = data.get('delete_messages', [])
    messages.append(message_id)
    await state.update_data(delete_messages=messages)


async def clear_all_state_data_and_go_back_to_menu(state: FSMContext, message: Message) -> None:
    await state.clear()
    await message.answer('Меню', reply_markup=menu())


async def delete_scheduled_messages(state: FSMContext, user_id: int) -> None:
    data = await state.get_data()
    messages = data.get('delete_messages', []) or []
    if not messages:
        return
    for m in messages:
        try:
            await bot.delete_message(chat_id=user_id, message_id=m)
        except Exception as e:
            await bot.send_message(chat_id=user_id, text=f'Не удалось удалить сообщения: {e}', reply_markup=menu())
    await state.update_data(delete_messages=[])


async def text_to_inline_has_acc(user_id: int, message: Message) -> str:
    ormatura_id = await get_ormatura_id_by_tg_id(get_db(), user_id)
    if not ormatura_id:
        return 'Добавьте номер телефона'
    username_ormatura = await get_username_by_id(ormatura_id)
    return f'Ваш username: {username_ormatura}'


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


async def start_handler(message: Message, state: FSMContext):
    if not await identify_answer_server(message):
        return

    user_id = message.from_user.id
    identified = await identify_user(message, user_has_agree_with_policy, user_id, False)
    if identified:
        await message.answer('Меню', reply_markup=menu())


async def menu_handler(message: Message, state: FSMContext):
    if not await identify_answer_server(message):
        return

    await state.clear()
    await message.answer('Меню', reply_markup=menu())


async def callback_handler(callback: CallbackQuery, state: FSMContext):
    if not await identify_answer_server(callback.message):
        return

    user_id = callback.from_user.id

    if callback.data == 'agree':
        user_has_agree_with_policy[user_id] = {'has_agree_with_policy': True}
        await state.clear()
        await callback.message.edit_text('Меню', reply_markup=menu())
        return

    identified, user_data_phone, flag_user_data_phone = await identify_user(
        callback.message,
        user_has_agree_with_policy,
        user_id,
        True,
        True,
    )

    if not identified:
        return

    if callback.data == 'account':
        text_no = 'У Вас ещё нет аккаунта'
        text_yes = await text_to_inline_has_acc(user_id, message=callback.message)
        await indentify_account(user_data_phone, callback.message, text_no, text_yes, True)
        return

    if callback.data == 'support':
        await callback.message.edit_text('Сообщи об ошибке', reply_markup=nazadtomenu())
        await state.set_state(UserStates.support)
        return

    if callback.data == 'back':
        await callback.message.edit_text('Меню', reply_markup=menu())
        await state.clear()
        return

    if not flag_user_data_phone:
        await identify_user(callback.message, user_has_agree_with_policy, user_id, True)
        return

    if callback.data == 'reg':
        await callback.message.edit_text('Введите username пользователя:', reply_markup=nazadtomenu())
        await state.set_state(UserStates.registration_username)
        return

    if callback.data == 'changelogin':
        this_message = await callback.message.edit_text('Введите пароль от аккаунта:', reply_markup=nazadtomenu())
        await schedule_delete(state, this_message.message_id)
        await state.update_data(action='username')
        await state.set_state(UserStates.password_reset_current)
        return

    if callback.data == 'changepassword':
        this_message = await callback.message.edit_text('Введите пароль от аккаунта:', reply_markup=nazadtomenu())
        await schedule_delete(state, this_message.message_id)
        await state.update_data(action='password')
        await state.set_state(UserStates.password_reset_current)
        return


async def get_contact(message: Message, state: FSMContext):
    if not await identify_answer_server(message):
        return

    phone = message.contact.phone_number
    if not phone.startswith('+'):
        phone = '+' + phone

    user_id = message.from_user.id
    if message.contact.user_id != message.from_user.id:
        await message.answer("❌ Ошибка: пожалуйста, используйте кнопку, чтобы отправить СВОЙ номер.")
        return

    db = get_db()
    existing_by_phone = get_user_by_phone(db, phone)
    existing_by_user = get_user_by_id(db, user_id)
    db.close()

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
        await state.set_state(UserStates.registration_username)
        return

    identified, user_data_phone, flag_user_data_phone = await identify_user(
        message, user_has_agree_with_policy, user_id, False, True
    )

    if identified:
        text_no = text_to_remove_button
        text_yes = await text_to_inline_has_acc(user_id, message)
        await indentify_account(user_data_phone, message, text_no, text_yes)


async def handle_text_input(message: Message, state: FSMContext):
    if not await identify_answer_server(message):
        return

    user_id = message.from_user.id
    text = message.text.strip()

    await delete_scheduled_messages(state, user_id)

    identified, user_data_phone, flag_user_data_phone = await identify_user(
        message, user_has_agree_with_policy, user_id, False, True
    )
    if not identified:
        return

    current_state = await state.get_state()
    if not current_state:
        await message.answer('Меню', reply_markup=menu())
        return

    if current_state == UserStates.support.state:
        user_first_ser_names = (f"{message.from_user.first_name} {message.from_user.last_name}"
                                if message.from_user.last_name else message.from_user.first_name)

        username = message.from_user.username or ''

        success, text_success = await supporting_user(user_id, username, user_first_ser_names, text)
        text_to_developer = suggestion(user_id, username, user_first_ser_names, text)
        await bot.send_message(chat_id=telegram_id_group_support, text=text_to_developer)

        if success:
            await bot.send_message(chat_id=user_id, text=text_success)

        await state.clear()
        return

    if current_state == UserStates.registration_username.state:
        valid, error_valid = validate_input(text, 'username')
        if not valid:
            await message.answer(f"❌ {error_valid}")
            await message.answer("Введите username снова:", reply_markup=nazadtomenu())
            return

        await state.update_data(registration_username=text)
        this_message = await message.answer('Введите пароль пользователя:', reply_markup=nazadtomenu())
        await schedule_delete(state, this_message.message_id)
        await state.set_state(UserStates.registration_password)
        return

    if current_state == UserStates.registration_password.state:

        await bot.delete_message(chat_id=user_id, message_id=message.message_id)

        valid, error_valid = validate_input(text, 'password')
        if not valid:
            this_message = await message.answer(f"❌ {error_valid}")
            this_message2 = await message.answer("Введите пароль снова:", reply_markup=nazadtomenu())
            await schedule_delete(state, this_message.message_id)
            await schedule_delete(state, this_message2.message_id)
            return

        data = await state.get_data()
        username = data.get('registration_username')
        password = text
        phone_number = user_data_phone.phone

        success, result_msg, user_data = await register_user_tg_bot(phone_number, username, password)

        if success:
            await message.answer(f"✅ {result_msg}", reply_markup=menu())
            await state.clear()
            return

        if result_msg == 'Ошибка 400':
            await message.answer(f"❌ {user_data}")
            await message.answer("Введите username снова:", reply_markup=nazadtomenu())
            await state.set_state(UserStates.registration_username)
            return

        await message.answer(f"❌ {result_msg}. {user_data}")
        await message.answer("Введите username снова:", reply_markup=nazadtomenu())
        await state.set_state(UserStates.registration_username)
        return

    if current_state == UserStates.password_reset_current.state:

        await bot.delete_message(chat_id=user_id, message_id=message.message_id)

        password = text
        valid, error_valid = validate_input(text, 'password')
        if not valid:
            this_message = await message.answer(f"❌ {error_valid}")
            this_message2 = await message.answer("Введите пароль снова:", reply_markup=nazadtomenu())
            await schedule_delete(state, this_message.message_id)
            await schedule_delete(state, this_message2.message_id)
            return

        ormatura_id = await get_ormatura_id_by_tg_id(get_db(), user_id)
        if not ormatura_id:
            await message.answer("❌ Ошибка: не найден аккаунт, связанный с этим Telegram ID.", reply_markup=menu())
            await state.clear()
            return

        username_ormatura = await get_username_by_id(ormatura_id)
        if not username_ormatura:
            await message.answer("❌ Аккаунт не найден", reply_markup=menu())
            await state.clear()
            return

        token, error = await login(username_ormatura, password)
        valid_token, error_valid = validate_error_and_token(token, error)
        if not valid_token:
            await message.answer(f"❌ {error_valid}", reply_markup=menu())
            await state.clear()
            return

        await state.update_data(current_token=token)
        action = (await state.get_data()).get('action')
        if action == 'username':
            await state.set_state(UserStates.change_username)
            await message.answer('Введите новый username:', reply_markup=nazadtomenu())
        else:
            await state.update_data(current_password=password)
            await state.set_state(UserStates.change_password)
            this_message = await message.answer('Введите новый пароль:', reply_markup=nazadtomenu())
            await schedule_delete(state, this_message.message_id)
        return

    if current_state == UserStates.change_username.state:
        valid, error_valid = validate_input(text, 'username')
        if not valid:
            await message.answer(f"❌ {error_valid}")
            await message.answer("Введите username снова:", reply_markup=nazadtomenu())
            return

        data = await state.get_data()
        token = data.get('current_token')
        new_username = text

        get_connect_server_message = await message.answer('Получение ответа от сервера 🔄')
        success, error = await update_username(token, new_username)
        await bot.delete_message(chat_id=user_id, message_id=get_connect_server_message.message_id)

        if success:
            await message.answer(f"✅ Ваш username успешно изменен на {new_username}", reply_markup=menu())
        else:
            await message.answer(f"❌ {error}")

        await state.clear()
        return

    if current_state == UserStates.change_password.state:

        await bot.delete_message(chat_id=user_id, message_id=message.message_id)

        valid, error_valid = validate_input(text, 'password')
        if not valid:
            await message.answer(f"❌ {error_valid}")
            await message.answer("Введите пароль снова:", reply_markup=nazadtomenu())
            return

        data = await state.get_data()
        password = data.get('current_password')
        new_password = text
        token = data.get('current_token')

        get_connect_server_message = await message.answer('Получение ответа от сервера 🔄')
        success, error = await update_password(token, password, new_password)
        await bot.delete_message(chat_id=user_id, message_id=get_connect_server_message.message_id)

        if success:
            await message.answer("✅ Ваш пароль успешно изменен", reply_markup=menu())
        else:
            await message.answer(f"❌ Ошибка: {error}", reply_markup=menu())

        await state.clear()
        return


def register_handlers() -> None:
    dp.message(Command('start'))(start_handler)
    dp.message(Command('menu'))(menu_handler)
    dp.callback_query()(callback_handler)
    dp.message(F.contact)(get_contact)
    dp.message(F.text)(handle_text_input)
