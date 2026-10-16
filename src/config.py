import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
    TMDB_API_KEY = os.getenv('TMDB_API_KEY')
    DB_PATH = os.path.join("data", "bot_database.db")

    @classmethod
    def validate(cls):
        if not cls.DISCORD_TOKEN or not cls.TMDB_API_KEY:
            raise ValueError("Faltan variables críticas en el archivo .env")