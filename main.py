import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, DATABASE_PATH, N8KED_BASE_URL, N8KED_API_TOKEN
from database import Database
from services.n8ked_service import N8kedService
from middlewares.rules_middleware import RulesMiddleware
from middlewares.subscription import SubscriptionMiddleware

from handlers import start_handler, user_handlers, payment_handlers, admin_handlers

async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Initialize dependencies
    db = Database(DATABASE_PATH)
    await db.create_tables()
    
    n8ked_service = N8kedService(N8KED_BASE_URL, N8KED_API_TOKEN)
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # Register Middlewares
    dp.message.middleware(SubscriptionMiddleware())
    dp.message.middleware(RulesMiddleware(db))
    
    dp.callback_query.middleware(SubscriptionMiddleware())
    dp.callback_query.middleware(RulesMiddleware(db))
    
    # Register Routers
    dp.include_router(start_handler.router)
    dp.include_router(admin_handlers.router)
    dp.include_router(payment_handlers.router)
    dp.include_router(user_handlers.router)
    
    # Dependency Injection
    dp["db"] = db
    dp["n8ked_service"] = n8ked_service
    
    print("Bot started!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Bot stopped!")
