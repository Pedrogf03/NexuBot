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

    @tasks.loop(minutes=1)
    async def check_schedule(self):
        try:
            configs = await self.db.get_all_active_configs()
            
            for cfg in configs:
                try:
                    await self.process_channel_config(cfg)
                except Exception as e:
                    logging.error(f"Error procesando canal {cfg['channel_id']}: {e}")
                    
        except Exception as e:
            logging.error(f"Error global en scheduler: {e}")

    async def process_channel_config(self, cfg):
        # Determinar la hora actual en la Zona Horaria del SERVIDOR
        try:
            server_tz = pytz.timezone(cfg['timezone'])
        except:
            server_tz = pytz.utc
            
        now_in_server = datetime.now(server_tz)
        current_time_str = now_in_server.strftime("%H:%M")
        today_date_str = now_in_server.strftime("%Y-%m-%d")
        
        # Comprobar si coincide con la hora configurada para el reporte
        if current_time_str == cfg['report_time']:
            
            last_run = self.notified_cache.get(cfg['channel_id'])
            if last_run == today_date_str:
                return

            channel = self.bot.get_channel(cfg['channel_id'])
            if not channel: 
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
        # Como TMDB no da hora, se asume las 00:00 (medianoche) del día de estreno
        # en el país de origen como el momento "oficial" de disponibilidad.
        
        origin_tz_str = 'UTC'
        
        # Heurística simple para asignar zona horaria de origen
        if 'JP' in origin_countries:
            origin_tz_str = 'Asia/Tokyo'     # JST (UTC+9)
        elif 'US' in origin_countries:
            origin_tz_str = 'America/New_York' # EST/EDT
        elif 'KR' in origin_countries:
            origin_tz_str = 'Asia/Seoul'     # KST (UTC+9)
        elif 'ES' in origin_countries:
            origin_tz_str = 'Europe/Madrid'  # CET/CEST
        
        try:
            origin_tz = pytz.timezone(origin_tz_str)
        except:
            origin_tz = pytz.utc

        origin_dt = origin_tz.localize(datetime(ep_date.year, ep_date.month, ep_date.day, 0, 0, 0))
        
        server_tz_dt = origin_dt.astimezone(server_now_datetime.tzinfo)
        
        # Si la fecha convertida es IGUAL a la fecha actual del servidor, notificamos.
        # Ejemplo:
        # - Anime sale en Japón el día 20 a las 00:00 JST.
        # - En España (servidor) en ese instante son las 16:00 del día 19.
        # - Si el servidor está en el día 19, coincidirá y se notificará el 19 (Simulcast).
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
        except discord.Forbidden:
            logging.warning(f"No tengo permiso para enviar mensajes en {channel.name} ({channel.id})")

    @check_schedule.before_loop
    async def before_check(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(NotifierCog(bot))