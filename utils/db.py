import os
import aiosqlite

from config import DATABASE_PATH


async def init_db():
    parent = os.path.dirname(os.path.abspath(DATABASE_PATH))
    if parent:
        os.makedirs(parent, exist_ok=True)
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                premium_until TIMESTAMP
            )
        ''')
        await db.commit()

async def add_user(user_id: int, username: str = None):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
            (user_id, username)
        )
        await db.commit()

async def is_premium(user_id: int) -> bool:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT premium_until FROM users WHERE user_id = ?",
            (user_id,)
        )
        row = await cursor.fetchone()
        if row and row[0]:
            from datetime import datetime
            return datetime.fromisoformat(row[0]) > datetime.now()
        return False