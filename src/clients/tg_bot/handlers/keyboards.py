from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
# import asyncio
# from emoji import emoji


def polkonf_pravilapolz():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
                [InlineKeyboardButton(text="Политика Конфиденциальности🏇", url="https://api.ormatura.online/police/")],
                [InlineKeyboardButton(text="Правила Пользования", url="https://api.ormatura.online/police/")],
                [InlineKeyboardButton(text="Подтвердить", callback_data="agree")]
        ]
    )
    return keyboard


def menu():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
                [InlineKeyboardButton(text="Аккаунт", callback_data="account")],
                [InlineKeyboardButton(text="Поддержка", callback_data="support")]
        ]
    )
    return keyboard


def noaccount():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
                [InlineKeyboardButton(text="Создать Аккаунт", callback_data="reg")],
                [InlineKeyboardButton(text="🔙", callback_data="back")]
        ]
    )
    return keyboard


def noaccount_only_add_client_db():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Добавить номер телефона", callback_data="reg")],
            [InlineKeyboardButton(text="🔙", callback_data="back")]
        ]

    )
    return keyboard


def yesaccount():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
                [InlineKeyboardButton(text="Изменить Username", callback_data="changelogin")],
                [InlineKeyboardButton(text="Изменить Пароль", callback_data="changepassword")],
                [InlineKeyboardButton(text="🔙", callback_data="back")]
        ]
    )
    return keyboard


def get_phone_button():
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Отправить номер телефона", request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    return kb


def nazadtomenu():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
                [InlineKeyboardButton(text="🔙", callback_data="back")]
        ]
    )
    return keyboard
