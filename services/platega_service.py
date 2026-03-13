import aiohttp
import logging

class PlategaService:
    def __init__(self, merchant_id: str, token: str, bot_username: str):
        self.merchant_id = merchant_id
        self.token = token
        self.bot_username = bot_username
        self.base_url = "https://app.platega.io" # Updated from pay.platega.io
        self.api_url = "https://app.platega.io/transaction"

    async def create_transaction(self, amount: float, currency: str, description: str, payload: str):
        headers = {
            "X-MerchantId": self.merchant_id,
            "X-Secret": self.token,
            "Content-Type": "application/json"
        }
        data = {
            "paymentMethod": 2, # QR SBP by default as per spec
            "paymentDetails": {
                "amount": amount,
                "currency": currency
            },
            "description": description,
            "return": f"https://t.me/{self.bot_username}",
            "failedUrl": f"https://t.me/{self.bot_username}",
            "payload": payload
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(f"{self.api_url}/process", headers=headers, json=data) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        text = await response.text()
                        logging.error(f"Platega create error: {response.status} - {text}")
                        return None
            except Exception as e:
                logging.error(f"Platega create exception: {e}")
                return None

    async def get_transaction_status(self, transaction_id: str):
        headers = {
            "X-MerchantId": self.merchant_id,
            "X-Secret": self.token
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(f"{self.api_url}/{transaction_id}", headers=headers) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        text = await response.text()
                        logging.error(f"Platega status error: {response.status} - {text}")
                        return None
            except Exception as e:
                logging.error(f"Platega status exception: {e}")
                return None
