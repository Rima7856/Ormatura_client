from aiogram.types import Message

from databases.work_with_db_get_put_user import get_user_by_id
from databases.dependencies import get_db

from auth.auth_bot.handlers.working_with_server import user_in_db, is_server_running
from auth.auth_bot.handlers.keyboards import get_phone_button, polkonf_pravilapolz

def check_user_agree_privacy(user_has_agree_with_policy, user_id):
    return not ((
        not user_has_agree_with_policy[user_id]['has_agree_with_policy']
        if 'has_agree_with_policy' in user_has_agree_with_policy[
        user_id] else True
    ) if user_id in user_has_agree_with_policy else True)

async def identify_user(message:Message, user_has_agree_with_policy, user_id: int, edit_keyboard: bool = False, if_for_acc_and_settings: bool = False):
    user_data_phone = get_user_by_id(get_db(), user_id)

    # Индефицируем, что номер телефона есть в БД
    if user_data_phone is not None:

        flag_user_data_phone = True
        phone_number = user_data_phone.phone

        if user_in_db(phone_number):
            user_has_agree_with_policy[user_id] = {'has_agree_with_policy': True}

    else:
        flag_user_data_phone = False

    flag_has_agree_policy = check_user_agree_privacy(user_has_agree_with_policy, user_id)

    # Если нет согласия с политикой
    if not flag_has_agree_policy:

        if edit_keyboard:
            await message.edit_text(
                'Нажимая на кнопку "Подтвердить" вы соглашаетесь с политикой конфиденциальности и правилами пользованиями ТГ-бота',
                reply_markup=polkonf_pravilapolz())

        else:
            await message.answer(
                'Нажимая на кнопку "Подтвердить" вы соглашаетесь с политикой конфиденциальности и правилами пользованиями ТГ-бота',
                reply_markup=polkonf_pravilapolz())

        if if_for_acc_and_settings:
            return False, user_data_phone, flag_user_data_phone
        return False

    # Если номера нет в БД и не выбрано if_for_acc_and_settings
    if not flag_user_data_phone and not if_for_acc_and_settings:

        keyboard = get_phone_button()
        if edit_keyboard:
            await message.edit_text('Вы вышли из меню 🔚')

        await message.answer("Пожалуйста, нажмите кнопку, чтобы отправить номер телефона:", reply_markup=keyboard)

        if if_for_acc_and_settings:
            return False, user_data_phone, flag_user_data_phone
        return False

    elif if_for_acc_and_settings:
        return True, user_data_phone, flag_user_data_phone

    return True

async def identify_answer_server(message):
    if not is_server_running():
        await message.answer('⚠️ Извините, сервер временно недоступен. Попробуйте позже.')
        return False
    return True
