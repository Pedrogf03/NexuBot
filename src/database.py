import aiosqlite
import logging
from src.config import Config
import os

class Database:
    def __init__(self):
        os.makedirs("data", exist_ok=True)
        self.db_path = Config.DB_PATH

    async def init_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            # Configuración Global del Servidor (Idioma y Zona Horaria)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS guild_settings (
                    guild_id INTEGER PRIMARY KEY,
                    timezone TEXT DEFAULT 'UTC',
                    language TEXT DEFAULT 'en-US'
                )
            """)
            
            # Configuración por Canal (Solo Lista y Hora)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS channel_configs (
                    channel_id INTEGER PRIMARY KEY,
                    guild_id INTEGER,
                    tmdb_list_id TEXT,
                    report_time TEXT,
                    FOREIGN KEY(guild_id) REFERENCES guild_settings(guild_id)
                )
            """)
            await db.commit()

    # --- Guild Settings ---
    async def upsert_guild_settings(self, guild_id, timezone, language):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO guild_settings (guild_id, timezone, language)
                VALUES (?, ?, ?)
                ON CONFLICT(guild_id) DO UPDATE SET
                    timezone=excluded.timezone,
                    language=excluded.language
            """, (guild_id, timezone, language))
            await db.commit()

    async def get_guild_settings(self, guild_id):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM guild_settings WHERE guild_id = ?", (guild_id,))
            return await cursor.fetchone()

    # --- Channel Configs ---
    async def upsert_channel_config(self, channel_id, guild_id, list_id, time):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO channel_configs (channel_id, guild_id, tmdb_list_id, report_time)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(channel_id) DO UPDATE SET
                    tmdb_list_id=excluded.tmdb_list_id,
                    report_time=excluded.report_time
            """, (channel_id, guild_id, list_id, time))
            await db.commit()

    async def get_all_active_configs(self):
        """Obtiene config de canal + settings del servidor unido"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            sql = """
            SELECT c.*, g.timezone, g.language 
            FROM channel_configs c
            INNER JOIN guild_settings g ON c.guild_id = g.guild_id
            """
            cursor = await db.execute(sql)
            return await cursor.fetchall()

    async def get_guild_channels(self, guild_id):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT c.*, g.timezone, g.language 
                FROM channel_configs c
                LEFT JOIN guild_settings g ON c.guild_id = g.guild_id
                WHERE c.guild_id = ?
            """, (guild_id,))
            return await cursor.fetchall()
        
    async def delete_channel_config(self, channel_id):
        """Elimina la configuración de un canal específico."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM channel_configs WHERE channel_id = ?", (channel_id,))
            await db.commit()

    async def delete_guild_data(self, guild_id):
        """Elimina TODOS los datos de un servidor (Configuración y Canales)."""
        async with aiosqlite.connect(self.db_path) as db:
            # Primero borramos los canales asociados
            await db.execute("DELETE FROM channel_configs WHERE guild_id = ?", (guild_id,))
            # Luego la configuración global
            await db.execute("DELETE FROM guild_settings WHERE guild_id = ?", (guild_id,))
            await db.commit()