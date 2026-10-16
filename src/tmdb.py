import aiohttp
import logging
from src.config import Config

class TMDBService:
    def __init__(self):
        self.api_key = Config.TMDB_API_KEY
        self.base_url = "https://api.themoviedb.org/3"

    async def get_series_from_list(self, list_id: str):
        url = f"{self.base_url}/list/{list_id}"
        params = {"api_key": self.api_key}

        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        items = data.get('items', [])
                        return [item['id'] for item in items if item['media_type'] == 'tv']
                    return []
            except Exception as e:
                logging.error(f"Error conexión TMDB List {list_id}: {e}")
                return []

    async def get_next_episode(self, tv_id: int, language: str = "es-ES"):
        url = f"{self.base_url}/tv/{tv_id}"
        params = {"api_key": self.api_key, "language": language}

        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        next_ep = data.get('next_episode_to_air')
                        
                        if not next_ep: return None
                        
                        return {
                            "series_name": data.get('name'),
                            "episode_number": next_ep.get('episode_number'),
                            "season_number": next_ep.get('season_number'),
                            "air_date": next_ep.get('air_date'),
                            "overview": next_ep.get('overview'),
                            "poster_path": data.get('poster_path'),
                            "id": tv_id,
                            "origin_country": data.get('origin_country', []) 
                        }
                    return None
            except Exception:
                return None