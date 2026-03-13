from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import CHANNEL_ID, CHANNEL_URL
from database import Database
from locales import TEXTS

class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        
        # Skip check if CHANNEL_ID is not configured
        if not CHANNEL_ID:
            return await handler(event, data)
        
        user = data.get("event_from_user")
        if not user:
            return await handler(event, data)

        # Skip check for language selection
        if isinstance(event, CallbackQuery) and event.data and event.data.startswith("lang_"):
            return await handler(event, data)
            
        bot = data["bot"]
        
        try:
            member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user.id)
            if member.status in ["left", "kicked", "banned"]:
                db: Database = data["db"]
                db_user = await db.get_user(user.id)
                lang = db_user.get('language', 'ru') if db_user else 'ru'
                return await self.send_subscription_request(event, lang)
        except Exception as e:
            # Log error or better yet, fail open if we can't check subscription (e.g. bot not admin in channel)
            print(f"Error checking subscription: {e}")
            return await handler(event, data)

        return await handler(event, data)
    
    async def send_subscription_request(self, event: Message | CallbackQuery, lang: str):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=TEXTS[lang]['sub_btn'], url=CHANNEL_URL)],
            [InlineKeyboardButton(text=TEXTS[lang]['sub_check_btn'], callback_data="check_subscription")]
        ])
        
        text = TEXTS[lang]['sub_needed']
        
        if isinstance(event, Message):
            await event.answer(text, reply_markup=keyboard)
        elif isinstance(event, CallbackQuery):
            if event.data == "check_subscription":
                 await event.answer(TEXTS[lang]['sub_not_active'], show_alert=True)
                 return
            
            await event.message.answer(text, reply_markup=keyboard)
            await event.answer()
