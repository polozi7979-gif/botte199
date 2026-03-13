from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from locales import TEXTS

def get_main_kb(lang: str) -> ReplyKeyboardMarkup:
    kb = [
        [KeyboardButton(text=TEXTS[lang]['make_photo_btn'])],
        [KeyboardButton(text=TEXTS[lang]['profile_btn']), KeyboardButton(text=TEXTS[lang]['top_up_btn'])],
        [KeyboardButton(text=TEXTS[lang]['referral_btn']), KeyboardButton(text=TEXTS[lang]['help_btn'])],
        [KeyboardButton(text=TEXTS[lang]['rules_btn'])]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
