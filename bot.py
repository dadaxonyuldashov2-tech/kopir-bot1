import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import init_db
from handlers import common, delivery, reservation, admin

logging.basicConfig(level=logging.INFO)

async def main():
    # Database yaratish
    await init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Routerlarni ulash
    dp.include_router(admin.router)
    dp.include_router(common.router)
    dp.include_router(delivery.router)
    dp.include_router(reservation.router)

    print("✅ Ko'pir Restoran Bot ishga tushdi!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
