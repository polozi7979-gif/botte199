import aiosqlite
import datetime
from typing import Optional, List, Tuple

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def create_tables(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    balance INTEGER DEFAULT 0,
                    rules_accepted BOOLEAN DEFAULT FALSE,
                    referrer_id INTEGER,
                    language TEXT DEFAULT 'ru',
                    reg_date TIMESTAMP
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    amount_peaches INTEGER,
                    amount_fiat INTEGER,
                    date TIMESTAMP
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS platega_transactions (
                    transaction_id TEXT PRIMARY KEY,
                    user_id INTEGER,
                    amount_peaches INTEGER,
                    amount_rub INTEGER,
                    status TEXT,
                    date TIMESTAMP
                )
            """)
            await db.commit()

    async def get_user(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None

    async def create_user(self, user_id: int, username: str, default_balance: int, referrer_id: Optional[int] = None, language: str = 'ru'):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (user_id, username, balance, rules_accepted, referrer_id, language, reg_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (user_id, username, default_balance, False, referrer_id, language, datetime.datetime.now())
            )
            await db.commit()

    async def set_language(self, user_id: int, language: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET language = ? WHERE user_id = ?", (language, user_id))
            await db.commit()

    async def accept_rules(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET rules_accepted = TRUE WHERE user_id = ?", (user_id,))
            await db.commit()

    async def get_balance(self, user_id: int) -> int:
        user = await self.get_user(user_id)
        return user['balance'] if user else 0

    async def change_balance(self, user_id: int, delta: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (delta, user_id))
            await db.commit()

    async def add_payment(self, user_id: int, amount_peaches: int, amount_fiat: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO payments (user_id, amount_peaches, amount_fiat, date) VALUES (?, ?, ?, ?)",
                (user_id, amount_peaches, amount_fiat, datetime.datetime.now())
            )
            await db.commit()

    async def create_platega_transaction(self, transaction_id: str, user_id: int, amount_peaches: int, amount_rub: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO platega_transactions (transaction_id, user_id, amount_peaches, amount_rub, status, date) VALUES (?, ?, ?, ?, ?, ?)",
                (transaction_id, user_id, amount_peaches, amount_rub, "PENDING", datetime.datetime.now())
            )
            await db.commit()

    async def get_platega_transaction(self, transaction_id: str):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM platega_transactions WHERE transaction_id = ?", (transaction_id,)) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None

    async def update_platega_transaction_status(self, transaction_id: str, status: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE platega_transactions SET status = ? WHERE transaction_id = ?", (status, transaction_id))
            await db.commit()

    async def count_users(self) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0

    async def count_new_users_since(self, dt: datetime.datetime) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users WHERE reg_date > ?", (dt,)) as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    
    async def get_all_users(self) -> List[int]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT user_id FROM users") as cursor:
                rows = await cursor.fetchall()
                return [row[0] for row in rows]

    async def get_referral_count(self, user_id: int) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users WHERE referrer_id = ?", (user_id,)) as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0

    async def get_referral_earnings(self, user_id: int) -> int:
        # Sum of payments where user is a referrer. 
        # Actually, it's easier to just sum all payments from users who have this referrer_id.
        # But we don't log "bonus" specifically in payments table currently.
        # So we'll just return the count for now, as earnings aren't explicitly tracked in a separate column yet.
        # However, to be more useful, let's assume earnings are what we gave them.
        # Since we don't have a separate earnings table, we'll just focus on the count for now.
        return 0 
