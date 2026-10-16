import asyncio
from pathlib import Path
from typing import List, Optional
import aiosqlite
from src.config import Config

class Database:
    def __init__(self):
        self.db_path = Config.DB_PATH
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._connection: Optional[aiosqlite.Connection] = None
        self._lock = asyncio.Lock()

    async def _get_connection(self) -> aiosqlite.Connection:
        if self._connection is None:
            self._connection = await aiosqlite.connect(self.db_path)
            self._connection.row_factory = aiosqlite.Row
            await self._connection.execute("PRAGMA foreign_keys = ON;")
            await self._connection.execute("PRAGMA journal_mode = WAL;")
        return self._connection

    async def init_db(self):
        async with self._lock:
            db = await self._get_connection()
            await db.execute("""
                CREATE TABLE IF NOT EXISTS guild_settings (
                    guild_id INTEGER PRIMARY KEY,
                    timezone TEXT DEFAULT 'UTC',
                    language TEXT DEFAULT 'en-US'
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS channel_configs (
                    channel_id INTEGER PRIMARY KEY,
                    guild_id INTEGER NOT NULL,
                    tmdb_list_id TEXT NOT NULL,
                    report_time TEXT NOT NULL,
                    FOREIGN KEY(guild_id) REFERENCES guild_settings(guild_id) ON DELETE CASCADE
                )
            """)
            await db.commit()

    async def upsert_guild_settings(self, guild_id: int, timezone: str, language: str):
        async with self._lock:
            db = await self._get_connection()
            await db.execute("""
                INSERT INTO guild_settings (guild_id, timezone, language)
                VALUES (?, ?, ?)
                ON CONFLICT(guild_id) DO UPDATE SET
                    timezone = excluded.timezone,
                    language = excluded.language
            """, (guild_id, timezone, language))
            await db.commit()

    async def get_guild_settings(self, guild_id: int) -> Optional[aiosqlite.Row]:
        async with self._lock:
            db = await self._get_connection()
            async with db.execute("SELECT * FROM guild_settings WHERE guild_id = ?", (guild_id,)) as cursor:
                return await cursor.fetchone()

    async def upsert_channel_config(self, channel_id: int, guild_id: int, list_id: str, report_time: str):
        async with self._lock:
            db = await self._get_connection()
            await db.execute("""
                INSERT INTO channel_configs (channel_id, guild_id, tmdb_list_id, report_time)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(channel_id) DO UPDATE SET
                    guild_id = excluded.guild_id,
                    tmdb_list_id = excluded.tmdb_list_id,
                    report_time = excluded.report_time
            """, (channel_id, guild_id, list_id, report_time))
            await db.commit()

    async def get_all_active_configs(self) -> List[aiosqlite.Row]:
        async with self._lock:
            db = await self._get_connection()
            sql = """
                SELECT c.*, g.timezone, g.language 
                FROM channel_configs c
                INNER JOIN guild_settings g ON c.guild_id = g.guild_id
            """
            async with db.execute(sql) as cursor:
                return await cursor.fetchall()

    async def get_guild_channels(self, guild_id: int) -> List[aiosqlite.Row]:
        async with self._lock:
            db = await self._get_connection()
            sql = """
                SELECT c.*, g.timezone, g.language 
                FROM channel_configs c
                LEFT JOIN guild_settings g ON c.guild_id = g.guild_id
                WHERE c.guild_id = ?
            """
            async with db.execute(sql, (guild_id,)) as cursor:
                return await cursor.fetchall()

    async def delete_channel_config(self, channel_id: int):
        async with self._lock:
            db = await self._get_connection()
            await db.execute("DELETE FROM channel_configs WHERE channel_id = ?", (channel_id,))
            await db.commit()

    async def delete_guild_data(self, guild_id: int):
        async with self._lock:
            db = await self._get_connection()
            await db.execute("DELETE FROM channel_configs WHERE guild_id = ?", (guild_id,))
            await db.execute("DELETE FROM guild_settings WHERE guild_id = ?", (guild_id,))
            await db.commit()

    async def close(self):
        async with self._lock:
            if self._connection is not None:
                await self._connection.close()
                self._connection = None