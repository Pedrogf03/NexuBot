import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

class Config:
    DISCORD_TOKEN: str = os.getenv("DISCORD_TOKEN", "").strip()
    TMDB_API_KEY: str = os.getenv("TMDB_API_KEY", "").strip()
    DB_PATH: str = str(BASE_DIR / "data" / "bot_database.db")

    @classmethod
    def validate(cls):
        missing = []
        if not cls.DISCORD_TOKEN:
            missing.append("DISCORD_TOKEN")
        if not cls.TMDB_API_KEY:
            missing.append("TMDB_API_KEY")

        if missing:
            raise ValueError(f"Faltan las siguientes variables en el archivo .env: {', '.join(missing)}")

        Path(cls.DB_PATH).parent.mkdir(parents=True, exist_ok=True)