import logging
from typing import Any, Dict, List, Optional
import aiohttp
from src.config import Config

class TMDBService:
    def __init__(self):
        self.api_key = Config.TMDB_API_KEY
        self.base_url = "https://api.themoviedb.org/3"
        self._session: Optional[aiohttp.ClientSession] = None
        self._timeout = aiohttp.ClientTimeout(total=15)

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=self._timeout)
        return self._session

    async def get_series_from_list(self, list_id: str) -> List[int]:
        url = f"{self.base_url}/list/{list_id}"
        params = {"api_key": self.api_key}
        session = await self._get_session()

        try:
            async with session.get(url, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    items = data.get("items", [])
                    return [item["id"] for item in items if item.get("media_type") == "tv"]
                logging.error(f"Error al consultar lista TMDB {list_id}: HTTP {resp.status}")
                return []
        except Exception as e:
            logging.error(f"Fallo de conexión en TMDB List {list_id}: {e}")
            return []

    async def get_next_episode(self, tv_id: int, language: str = "es-ES") -> Optional[Dict[str, Any]]:
        url = f"{self.base_url}/tv/{tv_id}"
        params = {"api_key": self.api_key, "language": language}
        session = await self._get_session()

        try:
            async with session.get(url, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    next_ep = data.get("next_episode_to_air")
                    if not next_ep:
                        return None

                    return {
                        "series_name": data.get("name"),
                        "episode_number": next_ep.get("episode_number"),
                        "season_number": next_ep.get("season_number"),
                        "air_date": next_ep.get("air_date"),
                        "overview": next_ep.get("overview"),
                        "poster_path": data.get("poster_path"),
                        "id": tv_id,
                        "origin_country": data.get("origin_country", [])
                    }
                logging.warning(f"Error al consultar serie TMDB {tv_id}: HTTP {resp.status}")
                return None
        except Exception as e:
            logging.error(f"Fallo de conexión en TMDB TV {tv_id}: {e}")
            return None

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None