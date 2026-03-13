import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME", "visionika_bot")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
N8KED_API_TOKEN = os.getenv("N8KED_API_TOKEN")
N8KED_BASE_URL = os.getenv("N8KED_BASE_URL", "https://use.n8ked.app/api")
DATABASE_PATH = os.getenv("DATABASE_PATH", "./bot.db")
DEFAULT_PEACHES = int(os.getenv("DEFAULT_PEACHES", 1))
PLATEGA_MERCHANT_ID = os.getenv("PLATEGA_MERCHANT_ID")
PLATEGA_TOKEN = os.getenv("PLATEGA_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")
CHANNEL_URL = os.getenv("CHANNEL_URL")
REFERRAL_PERCENT = int(os.getenv("REFERRAL_PERCENT", 30))
SUPPORT_CONTACT = os.getenv("SUPPORT_CONTACT", "@visionika_support")

PACKAGES = {
    "1_photo": {"peaches": 1, "price": 79},
    "3_photos": {"peaches": 3, "price": 199},
    "5_photos": {"peaches": 5, "price": 299},
    "10_photos": {"peaches": 10, "price": 500},
}
