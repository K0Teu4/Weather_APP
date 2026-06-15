"""
SQLite кэш погоды и настроек.
Хранит прогнозы, историю, настройки пользователя.
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

from src.core.config import DB_PATH
from src.models.weather import Weather, Forecast
from src.models.location import Location


class Database:
    """Простой ORM-подобный класс для SQLite."""
    
    def __init__(self):
        self._init_db()
    
    @contextmanager
    def _connect(self):
        """Контекстный менеджер соединения."""
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()
    
    def _init_db(self):
        """Создаёт таблицы при первом запуске."""
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS locations (
                    id INTEGER PRIMARY KEY,
                    name TEXT UNIQUE NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    country TEXT,
                    is_default INTEGER DEFAULT 0
                );
                
                CREATE TABLE IF NOT EXISTS weather_cache (
                    id INTEGER PRIMARY KEY,
                    location_id INTEGER NOT NULL,
                    temperature REAL,
                    feels_like REAL,
                    humidity INTEGER,
                    wind_speed REAL,
                    weather_code INTEGER,
                    description TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (location_id) REFERENCES locations(id)
                );
                
                CREATE TABLE IF NOT EXISTS forecast_cache (
                    id INTEGER PRIMARY KEY,
                    location_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    max_temp REAL,
                    min_temp REAL,
                    weather_code INTEGER,
                    description TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (location_id) REFERENCES locations(id)
                );
                
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                );
                
                CREATE INDEX IF NOT EXISTS idx_weather_time 
                    ON weather_cache(timestamp);
                CREATE INDEX IF NOT EXISTS idx_forecast_time 
                    ON forecast_cache(timestamp);
            """)
    
    def save_location(self, location: Location) -> int:
        """Сохраняет или обновляет локацию. Возвращает ID."""
        with self._connect() as conn:
            cursor = conn.execute(
                """INSERT OR REPLACE INTO locations 
                   (name, latitude, longitude, country, is_default)
                   VALUES (?, ?, ?, ?, ?)
                   RETURNING id""",
                (location.name, location.lat, location.lon,
                 location.country, 1 if location.is_default else 0)
            )
            return cursor.fetchone()[0]
    
    def get_default_location(self) -> Optional[Location]:
        """Возвращает локацию по умолчанию."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM locations WHERE is_default = 1 LIMIT 1"
            ).fetchone()
            if row:
                return Location(
                    name=row["name"],
                    lat=row["latitude"],
                    lon=row["longitude"],
                    country=row["country"],
                    is_default=bool(row["is_default"])
                )
            return None
    
    def save_weather(self, location_id: int, weather: Weather):
        """Кэширует текущую погоду."""
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO weather_cache 
                   (location_id, temperature, feels_like, humidity,
                    wind_speed, weather_code, description)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (location_id, weather.temperature, weather.feels_like,
                 weather.humidity, weather.wind_speed, weather.weather_code,
                 weather.description)
            )
    
    def get_latest_weather(self, location_id: int) -> Optional[Weather]:
        """Возвращает последний кэшированный прогноз."""
        with self._connect() as conn:
            row = conn.execute(
                """SELECT * FROM weather_cache 
                   WHERE location_id = ?
                   ORDER BY timestamp DESC LIMIT 1""",
                (location_id,)
            ).fetchone()
            if row:
                # Проверяем свежесть (менее 30 минут)
                cache_time = datetime.fromisoformat(row["timestamp"])
                if datetime.now() - cache_time < timedelta(minutes=30):
                    return Weather(
                        temperature=row["temperature"],
                        feels_like=row["feels_like"],
                        humidity=row["humidity"],
                        wind_speed=row["wind_speed"],
                        weather_code=row["weather_code"],
                        description=row["description"]
                    )
            return None
    
    def save_forecast(self, location_id: int, forecasts: List[Forecast]):
        """Кэширует прогноз на неделю."""
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM forecast_cache WHERE location_id = ?",
                (location_id,)
            )
            for fc in forecasts:
                conn.execute(
                    """INSERT INTO forecast_cache 
                       (location_id, date, max_temp, min_temp,
                        weather_code, description)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (location_id, fc.date, fc.max_temp, fc.min_temp,
                     fc.weather_code, fc.description)
                )
    
    def get_forecast(self, location_id: int) -> List[Forecast]:
        """Возвращает кэшированный прогноз."""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT * FROM forecast_cache 
                   WHERE location_id = ?
                   ORDER BY date""",
                (location_id,)
            ).fetchall()
            return [
                Forecast(
                    date=row["date"],
                    max_temp=row["max_temp"],
                    min_temp=row["min_temp"],
                    weather_code=row["weather_code"],
                    description=row["description"]
                )
                for row in rows
            ]
    
    def set_setting(self, key: str, value: str):
        """Сохраняет настройку."""
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                (key, value)
            )
    
    def get_setting(self, key: str, default: str = "") -> str:
        """Читает настройку."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT value FROM settings WHERE key = ?", (key,)
            ).fetchone()
            return row["value"] if row else default