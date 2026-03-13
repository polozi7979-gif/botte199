from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from database import Database
from config import ADMIN_IDS
from locales import TEXTS

class RulesMiddleware(BaseMiddleware):
    def __init__(self, db: Database):
        self.db = db

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        user = data.get("event_from_user")
        if not user:
            return await handler(event, data)

        if user.id in ADMIN_IDS:
            return await handler(event, data)

        # Allow /start command
        if isinstance(event, Message) and event.text and event.text.startswith("/start"):
            return await handler(event, data)

        # Allow callback for accepting rules
        if isinstance(event, CallbackQuery) and event.data == "accept_rules":
            return await handler(event, data)
            
        # Allow callback for checking subscription
        if isinstance(event, CallbackQuery) and (event.data == "check_subscription" or event.data.startswith("lang_")):
            return await handler(event, data)
        
        # Check if user exists and accepted rules
        db_user = await self.db.get_user(user.id)
        if not db_user or not db_user['rules_accepted']:
            lang = db_user.get('language', 'ru') if db_user else 'ru'
            if isinstance(event, Message):
                await event.answer(TEXTS[lang]['rules_needed'])
            elif isinstance(event, CallbackQuery):
                await event.answer(TEXTS[lang]['rules_needed'], show_alert=True)
            return

        return await handler(event, data)
