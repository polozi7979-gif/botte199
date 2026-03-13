import math
from aiogram import Router, F, types, Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import Database
from config import PACKAGES, PLATEGA_MERCHANT_ID, PLATEGA_TOKEN, BOT_USERNAME, REFERRAL_PERCENT
from services.platega_service import PlategaService
from locales import TEXTS

router = Router()

@router.callback_query(F.data.startswith("buy_"))
async def buy_package(callback: types.CallbackQuery, db: Database):
    pkg_name = callback.data[4:] # Correctly skip 'buy_' prefix
    package = PACKAGES.get(pkg_name)
    
    user = await db.get_user(callback.from_user.id)
    lang = user.get('language', 'ru') if user else 'ru'
    
    if not package:
        await callback.answer(TEXTS[lang]['pkg_error'], show_alert=True)
        return

    platega_service = PlategaService(PLATEGA_MERCHANT_ID, PLATEGA_TOKEN, BOT_USERNAME)
    
    description = TEXTS[lang]['payment_desc'].format(peaches=package['peaches'])
    payload = f"user_{callback.from_user.id}_{pkg_name}"
    
    response = await platega_service.create_transaction(
        amount=package['price'],
        currency="RUB",
        description=description,
        payload=payload
    )
    
    if response and "redirect" in response:
        transaction_id = response['transactionId']
        redirect_url = response['redirect']
        
        # Save to DB
        await db.create_platega_transaction(
            transaction_id=transaction_id,
            user_id=callback.from_user.id,
            amount_peaches=package['peaches'],
            amount_rub=package['price']
        )
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=TEXTS[lang]['pay_btn'], url=redirect_url)],
            [InlineKeyboardButton(text=TEXTS[lang]['check_pay_btn'], callback_data=f"check_{transaction_id}")]
        ])
        
        await callback.message.answer(
            TEXTS[lang]['pay_hint'].format(peaches=package['peaches'], price=package['price']),
            reply_markup=keyboard
        )
        await callback.answer()
    else:
        await callback.answer(TEXTS[lang]['pay_create_error'], show_alert=True)

@router.callback_query(F.data.startswith("check_"))
async def check_payment(callback: types.CallbackQuery, db: Database):
    transaction_id = callback.data.split("_")[1]
    
    transaction = await db.get_platega_transaction(transaction_id)
    user = await db.get_user(callback.from_user.id)
    lang = user.get('language', 'ru') if user else 'ru'

    if not transaction:
        await callback.answer(TEXTS[lang]['pay_not_found'], show_alert=True)
        return
        
    if transaction['status'] == 'CONFIRMED':
        await callback.answer(TEXTS[lang]['pay_already_confirmed'], show_alert=True)
        return

    platega_service = PlategaService(PLATEGA_MERCHANT_ID, PLATEGA_TOKEN, BOT_USERNAME)
    status_response = await platega_service.get_transaction_status(transaction_id)
    
    if not status_response:
        await callback.answer(TEXTS[lang]['status_error'], show_alert=True)
        return
        
    status = status_response.get("status")
    
    if status == "CONFIRMED":
        # Update DB
        await db.update_platega_transaction_status(transaction_id, "CONFIRMED")
        await db.change_balance(transaction['user_id'], transaction['amount_peaches'])
        # Also add to general payments log
        await db.add_payment(transaction['user_id'], transaction['amount_peaches'], transaction['amount_rub'])
        
        await callback.message.edit_text(
            TEXTS[lang]['pay_confirmed'].format(peaches=transaction['amount_peaches'])
        )
        
        # Referral bonus logic
        user_info = await db.get_user(transaction['user_id'])
        if user_info and user_info['referrer_id']:
            referrer_id = user_info['referrer_id']
            referrer = await db.get_user(referrer_id)
            r_lang = referrer.get('language', 'ru') if referrer else 'ru'
            
            bonus = math.floor(transaction['amount_peaches'] * REFERRAL_PERCENT / 100)
            if bonus < 1:
                bonus = 1
            
            await db.change_balance(referrer_id, bonus)
            try:
                # Need bot instance
                await callback.bot.send_message(
                    referrer_id, 
                    TEXTS[r_lang]['referral_bonus_notify'].format(bonus=bonus),
                    parse_mode="HTML"
                )
            except:
                pass
    elif status == "PENDING":
        await callback.answer(TEXTS[lang]['pay_pending'], show_alert=True)
    elif status == "CANCELED":
        await db.update_platega_transaction_status(transaction_id, "CANCELED")
        await callback.message.edit_text(TEXTS[lang]['pay_canceled'])
    else:
        await callback.answer(f"Status: {status}")
