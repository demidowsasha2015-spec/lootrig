import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.exceptions import TelegramNetworkError

from config import BOT_TOKEN, BOT_PROXY
from utils.handlers.start import router as start_router
from handlers.build import router as build_router
from utils.db import init_db

logging.basicConfig(level=logging.INFO)

async def main():
    # Инициализация БД
    await init_db()
    
    # Создаём бота и диспетчер
    session = AiohttpSession(proxy=BOT_PROXY) if BOT_PROXY else AiohttpSession()
    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher()
    
    # Подключаем роутеры
    dp.include_router(start_router)
    dp.include_router(build_router)
    
    # Запускаем
    try:
        await dp.start_polling(bot)
    except TelegramNetworkError as e:
        logging.error("Network error while connecting to Telegram API: %s", e)
        logging.error("If Telegram is blocked in your network, set BOT_PROXY in .env (example: http://127.0.0.1:1080).")
        raise

if __name__ == "__main__":
    asyncio.run(main())