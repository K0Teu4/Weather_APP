"""
Модель настроек приложения.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AppSettings:
    """Настройки пользователя."""
    city: str = "Moscow"
    lat: float = 55.7558
    lon: float = 37.6173
    auto_start: bool = False
    mini_mode: bool = False
    update_interval: int = 30
    notifications: bool = True
    theme: str = "dark_blue"
    language: str = "ru"
    
    def to_dict(self) -> dict:
        return {
            "city": self.city,
            "lat": str(self.lat),
            "lon": str(self.lon),
            "auto_start": "1" if self.auto_start else "0",
            "mini_mode": "1" if self.mini_mode else "0",
            "update_interval": str(self.update_interval),
            "notifications": "1" if self.notifications else "0",
            "theme": self.theme,
            "language": self.language,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "AppSettings":
        return cls(
            city=data.get("city", "Moscow"),
            lat=float(data.get("lat", "55.7558")),
            lon=float(data.get("lon", "37.6173")),
            auto_start=data.get("auto_start", "0") == "1",
            mini_mode=data.get("mini_mode", "0") == "1",
            update_interval=int(data.get("update_interval", "30")),
            notifications=data.get("notifications", "1") == "1",
            theme=data.get("theme", "dark_blue"),
            language=data.get("language", "ru"),
        )