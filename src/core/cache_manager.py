"""
TTL кэширование погодных данных.
Погода: 30 мин, прогноз: 6 часов, поиск: 1 час.
"""

import json
import time
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import asdict, is_dataclass

from src.core.config import DATA_DIR
from src.models.weather import Weather, Forecast, HourlyForecast


class CacheManager:
    """Кэш с TTL (Time To Live)."""
    
    TTL = {
        "weather": 30 * 60,
        "forecast": 6 * 60 * 60,
        "search": 60 * 60,
        "geolocation": 24 * 60 * 60
    }
    
    def __init__(self):
        self.file_path = DATA_DIR / "cache.json"
        self._data = self._load()
    
    def _load(self) -> Dict[str, Any]:
        if self.file_path.exists():
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {}
    
    def _obj_to_dict(self, obj) -> dict:
        """Преобразует объект в словарь для JSON."""
        if is_dataclass(obj):
            return asdict(obj)
        elif isinstance(obj, list):
            return [self._obj_to_dict(item) for item in obj]
        elif isinstance(obj, dict):
            return {k: self._obj_to_dict(v) for k, v in obj.items()}
        return obj
    
    def _dict_to_weather(self, data: dict) -> Weather:
        """Восстанавливает Weather из словаря."""
        return Weather(**data)
    
    def _dict_to_forecast(self, data: dict) -> Forecast:
        """Восстанавливает Forecast из словаря."""
        return Forecast(**data)
    
    def _dict_to_hourly(self, data: dict) -> HourlyForecast:
        """Восстанавливает HourlyForecast из словаря."""
        return HourlyForecast(**data)
    
    def get(self, key: str, cache_type: str = "weather") -> Optional[Dict[str, Any]]:
        """Возвращает кэш если не устарел."""
        if key not in self._data:
            return None
        
        entry = self._data[key]
        timestamp = entry.get("timestamp", 0)
        ttl = self.TTL.get(cache_type, 3600)
        
        if time.time() - timestamp > ttl:
            del self._data[key]
            return None
        
        # Восстанавливаем объекты из словарей
        data = entry.get("data", {})
        
        weather_data = data.get("weather")
        forecast_data = data.get("forecast", [])
        hourly_data = data.get("hourly", [])
        
        result = {
            "weather": self._dict_to_weather(weather_data) if weather_data else None,
            "forecast": [self._dict_to_forecast(f) for f in forecast_data] if forecast_data else [],
            "hourly": [self._dict_to_hourly(h) for h in hourly_data] if hourly_data else []
        }
        
        return result
    
    def set(self, key: str, data: Dict[str, Any], cache_type: str = "weather"):
        """Сохраняет в кэш."""
        self._data[key] = {
            "timestamp": time.time(),
            "type": cache_type,
            "data": self._obj_to_dict(data)
        }
        self._save()
    
    def clear(self, cache_type: Optional[str] = None):
        """Очищает кэш."""
        if cache_type:
            self._data = {
                k: v for k, v in self._data.items()
                if v.get("type") != cache_type
            }
        else:
            self._data = {}
        self._save()
    
    def _save(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self._data, f, default=str, indent=2)