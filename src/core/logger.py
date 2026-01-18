import logging
import sys
import os
from pathlib import Path
from src.settings import settings

BASE_DIR = Path(__file__).resolve().parent.parent
TEST_LOGS_DIR = BASE_DIR / "tests" / "logs"
CORE_LOGS_DIR = BASE_DIR / "core" / "logs"

LOG_DIR = TEST_LOGS_DIR if settings.TESTING else CORE_LOGS_DIR
os.makedirs(LOG_DIR, exist_ok=True)


def setup_logger():
    logger = logging.getLogger("ormatura")
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(filename)s: %(lineno)d | %(message)s"
    )

    # ===== ВСЕ ЛОГИ =====
    all_handler = logging.FileHandler(
        LOG_DIR / "all.log", encoding="utf-8"
    )
    all_handler.setLevel(logging.DEBUG)
    all_handler.setFormatter(formatter)

    # ===== ТОЛЬКО ОШИБКИ =====
    error_handler = logging.FileHandler(
        LOG_DIR / "errors.log", encoding="utf-8"
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)

    # ===== КОНСОЛЬ =====
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)

    logger.addHandler(all_handler)
    logger.addHandler(error_handler)
    logger.addHandler(console_handler)

    # ===== GLOBAL EXCEPTIONS =====
    def log_uncaught_exceptions(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return

        logger.critical(
            "Необработанное исключение",
            exc_info=(exc_type, exc_value, exc_traceback)
        )

    sys.excepthook = log_uncaught_exceptions
    return logger
