from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import PACKAGES
from locales import TEXTS

def get_rules_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=TEXTS[lang]['accept_rules_btn'], callback_data="accept_rules")]
    ])

def get_language_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
            InlineKeyboardButton(text="🇺🇸 English", callback_data="lang_en")
        ]
    ])

def get_packages_kb() -> InlineKeyboardMarkup:
    # Packages remain same buttons, but text might need translation if we have any.
    # Currently it's just Peaches and RUB. 
    # But usually good to pass lang just in case.
    buttons = []
    for pkg_name, pkg_data in PACKAGES.items():
        text = f"{pkg_data['peaches']} 🍑 - {pkg_data['price']} RUB"
        buttons.append([InlineKeyboardButton(text=text, callback_data=f"buy_{pkg_name}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
