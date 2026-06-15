"""
Датаклассы для погодных данных.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Weather:
    """Текущая погода."""
    temperature: float
    feels_like: float
    humidity: int
    wind_speed: float
    weather_code: int
    description: str
    emoji: str = "☀️"
    
    @property
    def temp_str(self) -> str:
        return f"{self.temperature:+.1f}°C"


@dataclass
class Forecast:
    """Прогноз на день."""
    date: str
    max_temp: float
    min_temp: float
    weather_code: int
    description: str
    emoji: str = "☀️"
    
    @property
    def range_str(self) -> str:
        return f"{self.min_temp:+.0f}° / {self.max_temp:+.0f}°"


@dataclass
class HourlyForecast:
    """Почасовой прогноз."""
    time: str  # HH:MM
    temperature: float
    weather_code: int
    description: str
    emoji: str = "☀️"