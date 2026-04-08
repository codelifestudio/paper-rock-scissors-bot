
import asyncio
import logging
from aiogram import Bot, Dispatcher
from handlers.routers import router

TOKEN = "8738239637:AAFTPUPnICBycthgnpCir1kit9L1bSicxxU"


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    
    dp.include_router(router)
    
    print("Bot muvaffaqiyatli ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())


