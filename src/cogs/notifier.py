import asyncio
from datetime import datetime
import logging
from typing import Any, Dict, List, Optional
import discord
from discord import app_commands
from discord.ext import commands, tasks
import pytz
from src.database import Database
from src.i18n import Translator
from src.tmdb import TMDBService

COUNTRY_TIMEZONES = {
    "JP": "Asia/Tokyo",
    "US": "America/New_York",
    "KR": "Asia/Seoul",
    "ES": "Europe/Madrid",
    "GB": "Europe/London",
    "FR": "Europe/Paris",
    "DE": "Europe/Berlin",
    "CA": "America/Toronto",
    "CN": "Asia/Shanghai",
    "MX": "America/Mexico_City",
    "BR": "America/Sao_Paulo",
    "AR": "America/Argentina/Buenos_Aires"
}

class NotifierCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db: Database = getattr(bot, "db", Database())
        self.tmdb = TMDBService()
        self.notified_cache: Dict[int, str] = {}
        self.check_schedule.start()

    def cog_unload(self):
        self.check_schedule.cancel()
        asyncio.create_task(self.tmdb.close())

    @commands.Cog.listener()
    async def on_guild_remove(self, guild: discord.Guild):
        logging.info(f"Expulsado del servidor {guild.name} ({guild.id}). Limpiando datos...")
        await self.db.delete_guild_data(guild.id)

    @tasks.loop(minutes=1)
    async def check_schedule(self):
        try:
            configs = await self.db.get_all_active_configs()

            for cfg in configs:
                guild = self.bot.get_guild(cfg["guild_id"])
                if not guild:
                    try:
                        guild = await self.bot.fetch_guild(cfg["guild_id"])
                    except discord.NotFound:
                        logging.info(f"Servidor {cfg['guild_id']} no encontrado. Limpiando datos huérfanos.")
                        await self.db.delete_guild_data(cfg["guild_id"])
                        continue
                    except Exception:
                        continue

                try:
                    await self.process_channel_config(cfg)
                except Exception as e:
                    logging.error(f"Error procesando canal {cfg['channel_id']}: {e}")

        except Exception as e:
            logging.error(f"Error global en scheduler: {e}")

    async def process_channel_config(self, cfg: Any):
        try:
            server_tz = pytz.timezone(cfg["timezone"])
        except Exception:
            server_tz = pytz.utc

        now_in_server = datetime.now(server_tz)
        current_time_str = now_in_server.strftime("%H:%M")
        today_date_str = now_in_server.strftime("%Y-%m-%d")

        if current_time_str == cfg["report_time"]:
            last_run = self.notified_cache.get(cfg["channel_id"])
            if last_run == today_date_str:
                return

            channel = self.bot.get_channel(cfg["channel_id"])
            if not channel:
                try:
                    channel = await self.bot.fetch_channel(cfg["channel_id"])
                except (discord.NotFound, discord.Forbidden):
                    logging.warning(f"Canal {cfg['channel_id']} inaccesible. Eliminando configuración.")
                    await self.db.delete_channel_config(cfg["channel_id"])
                    return
                except Exception:
                    return

            logging.info(f"Iniciando reporte para #{channel.name} (Hora servidor: {current_time_str})")
            await self.send_daily_report(channel, cfg, now_in_server, server_tz)
            self.notified_cache[cfg["channel_id"]] = today_date_str

    def convert_air_datetime_to_server(
        self,
        air_date_str: Optional[str],
        origin_countries: List[str],
        server_tz: pytz.BaseTzInfo
    ) -> Optional[datetime]:
        if not air_date_str:
            return None

        origin_code = origin_countries[0].upper() if origin_countries else "US"
        origin_tz_str = COUNTRY_TIMEZONES.get(origin_code, "UTC")
        origin_tz = pytz.timezone(origin_tz_str)

        try:
            if "T" in air_date_str or len(air_date_str) > 10:
                raw_dt = datetime.fromisoformat(air_date_str.replace("Z", "+00:00"))
                if raw_dt.tzinfo is None:
                    origin_dt = origin_tz.localize(raw_dt)
                else:
                    origin_dt = raw_dt
            else:
                date_part = datetime.strptime(air_date_str, "%Y-%m-%d")
                origin_dt = origin_tz.localize(datetime(date_part.year, date_part.month, date_part.day, 23, 0, 0))

            return origin_dt.astimezone(server_tz)
        except Exception as e:
            logging.warning(f"Error interpretando fecha de estreno '{air_date_str}': {e}")
            return None

    def is_airing_today(self, server_air_dt: Optional[datetime], server_now: datetime) -> bool:
        if not server_air_dt:
            return False
        return server_air_dt.date() == server_now.date()

    async def send_daily_report(self, channel: discord.abc.Messageable, cfg: Any, server_now: datetime, server_tz: pytz.BaseTzInfo):
        lang_code = cfg["language"] if "language" in cfg.keys() else "es-ES"
        series_ids = await self.tmdb.get_series_from_list(cfg["tmdb_list_id"])

        today_episodes = []

        for series_id in series_ids:
            data = await self.tmdb.get_next_episode(series_id, language=lang_code)

            if not data or not data.get("air_date"):
                await asyncio.sleep(0.05)
                continue

            origin_countries = data.get("origin_country", [])
            air_dt_in_server = self.convert_air_datetime_to_server(
                data.get("air_date"),
                origin_countries,
                server_tz
            )

            if self.is_airing_today(air_dt_in_server, server_now):
                today_episodes.append(data)

            await asyncio.sleep(0.05)

        if today_episodes:
            await self.send_embed(channel, today_episodes, server_now.date(), lang_code)

    async def send_embed(self, channel: discord.abc.Messageable, episodes: List[Dict[str, Any]], date_obj: datetime.date, lang_code: str):
        title_text = Translator.get(lang_code, "title", date=date_obj.strftime("%d/%m/%Y"))
        desc_text = Translator.get(lang_code, "found", count=len(episodes))

        embed = discord.Embed(title=title_text, description=desc_text, color=0x3498DB)

        for ep in episodes:
            series_name = ep.get("series_name", "Serie")
            origin_countries = ep.get("origin_country", [])
            suffix = Translator.get(lang_code, "jp_suffix") if "JP" in origin_countries else ""
            series_title = f"📺 {series_name}{suffix}"

            season_num = ep.get("season_number", 0)
            episode_num = ep.get("episode_number", 0)

            value = Translator.get(
                lang_code,
                "season_ep",
                season=season_num,
                episode=episode_num
            )

            overview = ep.get("overview", "").strip()
            if overview:
                overview_text = (overview[:120] + "...") if len(overview) > 120 else overview
                value += f"\n*{overview_text}*"

            embed.add_field(name=series_title, value=value, inline=False)

        poster = episodes[0].get("poster_path")
        if poster:
            embed.set_thumbnail(url=f"https://image.tmdb.org/t/p/w500{poster}")

        embed.set_footer(text=Translator.get(lang_code, "footer"))

        try:
            await channel.send(embed=embed)
        except (discord.Forbidden, discord.NotFound):
            logging.warning(f"Canal inaccesible al enviar reporte ({getattr(channel, 'id', 'desconocido')}). Borrando configuración.")
            if hasattr(channel, "id"):
                await self.db.delete_channel_config(channel.id)
        except Exception as e:
            logging.error(f"Error al enviar mensaje al canal: {e}")

    @app_commands.command(name="test_report", description="Fuerza el envío inmediato del reporte diario en este canal")
    @app_commands.default_permissions(administrator=True)
    async def test_report(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        configs = await self.db.get_guild_channels(interaction.guild_id)
        current_cfg = next((c for c in configs if c["channel_id"] == interaction.channel_id), None)

        if not current_cfg:
            await interaction.followup.send("Este canal no está configurado. Ejecuta primero /setup.", ephemeral=True)
            return

        try:
            server_tz = pytz.timezone(current_cfg["timezone"])
        except Exception:
            server_tz = pytz.utc

        now_in_server = datetime.now(server_tz)
        await self.send_daily_report(interaction.channel, current_cfg, now_in_server, server_tz)
        await interaction.followup.send("Comprobación finalizada. Revisa si se ha publicado el reporte.", ephemeral=True)

    @check_schedule.before_loop
    async def before_check(self):
        await self.bot.wait_until_ready()

async def setup(bot: commands.Bot):
    await bot.add_cog(NotifierCog(bot))