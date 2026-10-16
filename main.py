import asyncio
import logging
from src.config import Config
from src.bot import AnimeBot

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

async def main():
    try:
        Config.validate()
        
        bot = AnimeBot()
        async with bot:
            await bot.start(Config.DISCORD_TOKEN)
            
    except ValueError as e:
        logging.critical(f"Error de Configuración: {e}")
    except Exception as e:
        logging.critical(f"Error Crítico: {e}", exc_info=True)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass