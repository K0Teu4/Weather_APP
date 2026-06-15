"""
Конфигурация приложения.
"""

from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

DATA_DIR.mkdir(exist_ok=True)

WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"
GEO_API_URL = "https://geocoding-api.open-meteo.com/v1/search"

DEFAULT_CITY = "Moscow"
DEFAULT_LAT = 55.7558
DEFAULT_LON = 37.6173

UPDATE_INTERVAL_MIN = 30