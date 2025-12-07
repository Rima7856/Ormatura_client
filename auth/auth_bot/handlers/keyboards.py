from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
# import asyncio
# from emoji import emoji

def polkonf_pravilapolz():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[

                [InlineKeyboardButton(text="Политика Конфиденциальности🏇:", url="https://www.mos.ru/")],
                [InlineKeyboardButton(text="Правила Пользования", url="https://www.mos.ru/")],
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

        ]
    )
    return keyboard

def yesaccount():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
                [InlineKeyboardButton(text="Изменить Ник", callback_data="changelogin")],
                [InlineKeyboardButton(text="Изменить Пароль", callback_data="changepassword")],
                [InlineKeyboardButton(text="Назад", callback_data="back")]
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
                [InlineKeyboardButton(text="Назад", callback_data="back")]
        ]
    )
    return keyboard
