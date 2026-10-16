import logging
import discord
from discord.ext import commands
from src.database import Database

class AnimeBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents, help_command=None)
        self.db = Database()

    async def setup_hook(self):
        await self.db.init_db()
        await self.load_extension("src.cogs.setup_ui")
        await self.load_extension("src.cogs.notifier")
        await self.tree.sync()
        logging.info("Comandos sincronizados correctamente.")

    async def on_ready(self):
        logging.info(f"Bot conectado como {self.user} (ID: {self.user.id})")
        await self.change_presence(
            activity=discord.Game(name="Watching your favorite shows!"),
            status=discord.Status.do_not_disturb
        )

    async def close(self):
        if hasattr(self.db, "close"):
            await self.db.close()
        await super().close()