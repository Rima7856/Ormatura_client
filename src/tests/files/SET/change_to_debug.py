from src.settings import settings


def change_to_test():
    settings.TESTING = True

    debug_settings = settings.TESTING
    return debug_settings
