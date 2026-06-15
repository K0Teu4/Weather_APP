"""
Управление настройками через JSON.
Проще, быстрее, человекочитаемо.
"""

import json
from pathlib import Path
from typing import Optional, Dict, Any

from src.core.config import DATA_DIR


class SettingsManager:
    """JSON-based хранилище настроек."""
    
    def __init__(self):
        self.file_path = DATA_DIR / "settings.json"
        self._data = self._load()
    
    def _load(self) -> Dict[str, Any]:
        """Загружает JSON."""
        if self.file_path.exists():
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return self._defaults()
    
    def _defaults(self) -> Dict[str, Any]:
        """Настройки по умолчанию."""
        return {
            "city": "Moscow",
            "lat": 55.7558,
            "lon": 37.6173,
            "auto_start": False,
            "notifications": True,
            "update_interval": 30,
            "theme": "dark_blue",
            "language": "ru",
            "saved_cities": [
                {"name": "Moscow", "lat": 55.7558, "lon": 37.6173}
            ],
            "mini_position": {"x": 100, "y": 100},
            "window_size": {"width": 440, "height": 700}
        }
    
    def get(self, key: str, default=None) -> Any:
        """Читает значение."""
        return self._data.get(key, default)
    
    def set(self, key: str, value: Any):
        """Сохраняет значение."""
        self._data[key] = value
        self._save()
    
    def save_city(self, name: str, lat: float, lon: float):
        """Сохраняет город в список."""
        cities = self._data.get("saved_cities", [])
        # Убираем дубликаты
        cities = [c for c in cities if c["name"] != name]
        cities.insert(0, {"name": name, "lat": lat, "lon": lon})
        # Максимум 10 городов
        self._data["saved_cities"] = cities[:10]
        self._save()
    
    def get_cities(self) -> list:
        """Возвращает сохранённые города."""
        return self._data.get("saved_cities", []) or []
    
    def _save(self):
        """Сохраняет в файл."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)