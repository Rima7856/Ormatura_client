import logging

import os
from dotenv import load_dotenv


logger = logging.getLogger("ormatura")


def get_config(get_id_tg: bool = False, get_token_for_registration: bool = False) -> dict[str, str]:
    load_dotenv()
    config = {}

    if get_id_tg:
        val = os.getenv('ID_TG_BOT')
        if not val:
            logger.exception(
                "ID_TG_BOT is missing")
            raise ValueError("ID_TG_BOT is missing")
        config['id_tg_bot'] = val

    if get_token_for_registration:
        val = os.getenv('SECRET_KEY_FOR_REGISTRATION')
        if not val:
            logger.exception(
                "SECRET_KEY_FOR_REGISTRATION is missing")
            raise ValueError("SECRET_KEY_FOR_REGISTRATION is missing")
        config['SECRET_KEY_FOR_REGISTRATION'] = val

    return config
