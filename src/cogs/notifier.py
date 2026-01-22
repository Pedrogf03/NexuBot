import discord
from discord.ext import tasks, commands
import logging
from datetime import datetime, timedelta
import pytz
import asyncio
from src.database import Database
from src.tmdb import TMDBService
from src.i18n import Translator

class NotifierCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = Database()
        self.tmdb = TMDBService()
        self.check_schedule.start()
        
        # Cache para evitar notificar dos veces el mismo día
        self.notified_cache = {}

    @commands.Cog.listener()
    async def on_guild_remove(self, guild):
        """
        Evento: Cuando el bot es expulsado de un servidor.
        Acción: Borrar TODOS los datos de ese servidor (Cumplimiento GDPR/Privacidad).
        """
        logging.info(f"🗑️ Expulsado del servidor {guild.name} ({guild.id}). Eliminando datos asociados...")
        await self.db.delete_guild_data(guild.id)

    @tasks.loop(minutes=1)
    async def check_schedule(self):
        try:
            configs = await self.db.get_all_active_configs()
            
            for cfg in configs:
                guild = self.bot.get_guild(cfg['guild_id'])
                if not guild:
                    try:
                        guild = await self.bot.fetch_guild(cfg['guild_id'])
                    except discord.NotFound:
                        logging.info(f"Servidor {cfg['guild_id']} no encontrado. Limpiando datos huérfanos.")
                        await self.db.delete_guild_data(cfg['guild_id'])
                        continue
                    except Exception:
                        continue

                try:
                    await self.process_channel_config(cfg)
                except Exception as e:
                    logging.error(f"Error procesando canal {cfg['channel_id']}: {e}")
                    
        except Exception as e:
            logging.error(f"Error global en scheduler: {e}")

    async def process_channel_config(self, cfg):
        try:
            server_tz = pytz.timezone(cfg['timezone'])
        except:
            server_tz = pytz.utc
            
        now_in_server = datetime.now(server_tz)
        current_time_str = now_in_server.strftime("%H:%M")
        today_date_str = now_in_server.strftime("%Y-%m-%d")
        
        if current_time_str == cfg['report_time']:
            
            last_run = self.notified_cache.get(cfg['channel_id'])
            if last_run == today_date_str:
                return

            channel = self.bot.get_channel(cfg['channel_id'])
            
            if not channel: 
                try:
                    channel = await self.bot.fetch_channel(cfg['channel_id'])
                except (discord.NotFound, discord.Forbidden):
                    logging.warning(f"Canal {cfg['channel_id']} no existe o sin acceso. Borrando configuración.")
                    await self.db.delete_channel_config(cfg['channel_id'])
                    return
                except Exception:
                    return

            logging.info(f"🚀 Iniciando reporte para {channel.name} (Hora servidor: {current_time_str})")
            
            await self.send_daily_report(channel, cfg, now_in_server)
            
            self.notified_cache[cfg['channel_id']] = today_date_str

    def is_airing_today(self, ep_date_str, origin_countries, server_now_datetime):
        """
        Determina si un episodio debe notificarse hoy basándose en la fecha de TMDB
        y la diferencia horaria entre el país de origen y el servidor.
        """
        if not ep_date_str: return False
        
        try:
            ep_date = datetime.strptime(ep_date_str, "%Y-%m-%d").date()
        except ValueError:
            return False

        # --- Lógica de Origen ---
        origin_tz_str = 'UTC'
        
        if 'JP' in origin_countries:
            origin_tz_str = 'Asia/Tokyo'
        elif 'US' in origin_countries:
            origin_tz_str = 'America/New_York'
        elif 'KR' in origin_countries:
            origin_tz_str = 'Asia/Seoul'
        elif 'ES' in origin_countries:
            origin_tz_str = 'Europe/Madrid'
        
        try:
            origin_tz = pytz.timezone(origin_tz_str)
        except:
            origin_tz = pytz.utc

        origin_dt = origin_tz.localize(datetime(ep_date.year, ep_date.month, ep_date.day, 0, 0, 0))
        server_tz_dt = origin_dt.astimezone(server_now_datetime.tzinfo)
        
        return server_tz_dt.date() == server_now_datetime.date()

    async def send_daily_report(self, channel, cfg, server_now):
        lang_code = cfg['language']
        series_ids = await self.tmdb.get_series_from_list(cfg['tmdb_list_id'])
        
        today_episodes = []

        for series_id in series_ids:
            data = await self.tmdb.get_next_episode(series_id, language=lang_code)
            
            if not data or not data['air_date']: 
                await asyncio.sleep(0.1)
                continue

            if self.is_airing_today(data['air_date'], data.get('origin_country', []), server_now):
                today_episodes.append(data)
            
            await asyncio.sleep(0.1)

        if today_episodes:
            await self.send_embed(channel, today_episodes, server_now.date(), lang_code)

    async def send_embed(self, channel, episodes, date_obj, lang_code):
        title_text = Translator.get(lang_code, 'title', date=date_obj.strftime('%d/%m/%Y'))
        desc_text = Translator.get(lang_code, 'found', count=len(episodes))

        embed = discord.Embed(title=title_text, description=desc_text, color=0x3498db)

        for ep in episodes:
            series_title = f"📺 {ep['series_name']}"
            
            value = Translator.get(lang_code, 'season_ep', 
                                   season=ep['season_number'], 
                                   episode=ep['episode_number'])

            if ep['overview']:
                overview = (ep['overview'][:90] + '...') if len(ep['overview']) > 90 else ep['overview']
                value += f"\n*{overview}*"
            
            embed.add_field(name=series_title, value=value, inline=False)

        if episodes and episodes[0].get('poster_path'):
            embed.set_thumbnail(url=f"https://image.tmdb.org/t/p/w500{episodes[0]['poster_path']}")

        embed.set_footer(text=Translator.get(lang_code, 'footer'))
        
        try:
            await channel.send(embed=embed)
        except (discord.Forbidden, discord.NotFound):
            logging.warning(f"No se pudo enviar mensaje a {channel.name} ({channel.id}). Borrando de DB.")
            await self.db.delete_channel_config(channel.id)
        except Exception as e:
            logging.error(f"Error desconocido enviando mensaje a {channel.id}: {e}")

    @check_schedule.before_loop
    async def before_check(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(NotifierCog(bot))