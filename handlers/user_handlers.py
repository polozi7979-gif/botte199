import base64
from aiogram import Router, F, types, Bot
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from database import Database
from config import BOT_USERNAME
from services.n8ked_service import N8kedService
from utils.images import file_to_base64, base64_to_bytes
from keyboards.pay_kb import get_packages_kb, get_language_kb
from keyboards.main_kb import get_main_kb
from locales import TEXTS

router = Router()

@router.message(F.text.in_([TEXTS['ru']['profile_btn'], TEXTS['en']['profile_btn']]))
@router.message(Command("profile"))
async def show_profile(message: types.Message, db: Database):
    user = await db.get_user(message.from_user.id)
    if not user:
        return
    lang = user.get('language', 'ru')
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=TEXTS[lang]['change_lang_btn'], callback_data="change_language_profile")]
    ])
    
    await message.answer(
        TEXTS[lang]['profile_text'].format(user_id=user['user_id'], balance=user['balance']),
        reply_markup=keyboard,
        parse_mode="HTML"
    )

@router.callback_query(F.data == "change_language_profile")
async def change_language_profile(callback: types.CallbackQuery, db: Database):
    user = await db.get_user(callback.from_user.id)
    lang = user.get('language', 'ru') if user else 'ru'
    await callback.message.edit_text(TEXTS[lang]['select_language'], reply_markup=get_language_kb())
    await callback.answer()

@router.message(F.text.in_([TEXTS['ru']['top_up_btn'], TEXTS['en']['top_up_btn']]))
async def top_up_balance(message: types.Message, db: Database):
    user = await db.get_user(message.from_user.id)
    lang = user.get('language', 'ru') if user else 'ru'
    await message.answer(TEXTS[lang]['select_package'], reply_markup=get_packages_kb())

@router.message(F.text.in_([TEXTS['ru']['rules_btn'], TEXTS['en']['rules_btn']]))
@router.message(Command("rules"))
async def rules_command(message: types.Message, db: Database):
    user = await db.get_user(message.from_user.id)
    lang = user.get('language', 'ru') if user else 'ru'
    await message.answer(TEXTS[lang]['rules_text'], parse_mode="HTML", disable_web_page_preview=False)

@router.message(Command("paysupport"))
async def paysupport_command(message: types.Message, db: Database):
    user = await db.get_user(message.from_user.id)
    lang = user.get('language', 'ru') if user else 'ru'
    await message.answer(TEXTS[lang]['support_hint'])

@router.message(F.text.in_([TEXTS['ru']['help_btn'], TEXTS['en']['help_btn']]))
async def help_command(message: types.Message, db: Database):
    user = await db.get_user(message.from_user.id)
    lang = user.get('language', 'ru')
    await message.answer(
        TEXTS[lang]['help_text'],
        parse_mode="HTML"
    )

@router.message(F.text.in_([TEXTS['ru']['referral_btn'], TEXTS['en']['referral_btn']]))
async def referral_menu(message: types.Message, db: Database):
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    if not user:
        return
    lang = user.get('language', 'ru')
    count = await db.get_referral_count(user_id)
    
    ref_link = f"https://t.me/{BOT_USERNAME}?start=ref_{user_id}"
    
    await message.answer(
        TEXTS[lang]['referral_text'].format(ref_link=ref_link, count=count),
        parse_mode="HTML"
    )

@router.message(F.text.in_([TEXTS['ru']['make_photo_btn'], TEXTS['en']['make_photo_btn']]))
async def make_photo_prompt(message: types.Message, db: Database):
    user = await db.get_user(message.from_user.id)
    lang = user.get('language', 'ru') if user else 'ru'
    await message.answer(TEXTS[lang]['send_photo_hint'])

@router.message(F.photo)
async def process_photo(message: types.Message, db: Database, bot: Bot, n8ked_service: N8kedService):
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    if not user:
        return
    lang = user.get('language', 'ru')
    
    if user['balance'] <= 0:
        await message.answer(TEXTS[lang]['insufficient_peaches'], reply_markup=get_packages_kb())
        return

    # Deduct balance atomically (optimistic)
    await db.change_balance(user_id, -1)
    
    status_msg = await message.answer(TEXTS[lang]['processing'])
    
    try:
        # Get best quality photo
        photo = message.photo[-1]
        image_b64 = await file_to_base64(bot, photo.file_id)
        
        # Process via API
        result = await n8ked_service.process_image(image_b64, endpoint="paid")
        
        result_image_b64 = result.get("image")
        if not result_image_b64:
             raise Exception("No image in response")
             
        result_bytes = base64_to_bytes(result_image_b64)
        input_file = BufferedInputFile(result_bytes, filename="result.webp")
        
        await message.answer_photo(input_file, caption=TEXTS[lang]['done'], has_spoiler=True)
        await status_msg.delete()
        
    except Exception as e:
        # Refund on error
        await db.change_balance(user_id, 1)
        error_text = TEXTS[lang]['error_occurred'].format(error=str(e))
        await status_msg.edit_text(error_text)
