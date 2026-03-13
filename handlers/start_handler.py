import os
from aiogram import Router, F, types
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile
from database import Database
from config import DEFAULT_PEACHES
from keyboards.pay_kb import get_rules_kb, get_language_kb
from keyboards.main_kb import get_main_kb
from locales import TEXTS

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message, db: Database):
    user_id = message.from_user.id
    username = message.from_user.username
    
    user = await db.get_user(user_id)
    
    if not user:
        referrer_id = None
        args = message.text.split()
        if len(args) > 1 and args[1].startswith("ref_"):
            try:
                ref_candidate = int(args[1].replace("ref_", ""))
                if ref_candidate != user_id:
                    referrer_id = ref_candidate
            except ValueError:
                pass
        
        await db.create_user(user_id, username, DEFAULT_PEACHES, referrer_id)
        user = await db.get_user(user_id)

    if not user['rules_accepted']:
        await message.answer(TEXTS['ru']['select_language'], reply_markup=get_language_kb())
    else:
        lang = user.get('language', 'ru')
        await message.answer(TEXTS[lang]['welcome_back'], reply_markup=get_main_kb(lang))

@router.callback_query(F.data.startswith("lang_"))
async def set_language_callback(callback: types.CallbackQuery, db: Database):
    lang = callback.data.split("_")[1]
    user_id = callback.from_user.id
    
    await db.set_language(user_id, lang)
    user = await db.get_user(user_id)
    
    if not user:
        # If user doesn't exist for some reason, create them
        await db.create_user(user_id, callback.from_user.username, DEFAULT_PEACHES, language=lang)
        user = await db.get_user(user_id)
    
    await callback.message.delete()
    
    if user and not user['rules_accepted']:
        await callback.message.answer(
            TEXTS[lang]['rules_caption'],
            reply_markup=get_rules_kb(lang),
            parse_mode="HTML"
        )
    else:
        await callback.message.answer(TEXTS[lang]['welcome_back'], reply_markup=get_main_kb(lang))
    await callback.answer()

@router.callback_query(F.data == "accept_rules")
async def accept_rules(callback: types.CallbackQuery, db: Database):
    user_id = callback.from_user.id
    user = await db.get_user(user_id)
    
    if not user:
        await callback.message.answer(TEXTS['ru']['select_language'], reply_markup=get_language_kb())
        await callback.answer()
        return

    lang = user.get('language', 'ru')
    
    await db.accept_rules(user_id)
    await callback.message.delete()
    await callback.message.answer(
        TEXTS[lang]['rules_accepted'].format(peaches=DEFAULT_PEACHES),
        reply_markup=get_main_kb(lang),
        parse_mode="HTML"
    )
    await callback.answer()

@router.callback_query(F.data == "check_subscription")
async def check_subscription(callback: types.CallbackQuery, db: Database):
    user_id = callback.from_user.id
    user = await db.get_user(user_id)
    lang = user.get('language', 'ru') if user else 'ru'
    
    await callback.message.delete()
    
    if not user:
        await callback.message.answer(TEXTS['ru']['select_language'], reply_markup=get_language_kb())
        return
        
    if not user['rules_accepted']:
        await callback.message.answer(
            TEXTS[lang]['rules_caption'],
            reply_markup=get_rules_kb(lang),
            parse_mode="HTML"
        )
    else:
        await callback.message.answer(TEXTS[lang]['welcome_back'], reply_markup=get_main_kb(lang))
        
    await callback.answer()
