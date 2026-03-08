import asyncio

from src.core.logger import setup_logger
from src.clients.tg_bot.bot import bot, dp
from src.clients.tg_bot.databases.create_tables import create_tables
from src.clients.tg_bot.handlers.server.work_with_server import close_client
from src.clients.tg_bot.router import register_handlers

logger = setup_logger()

create_tables()
register_handlers()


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
