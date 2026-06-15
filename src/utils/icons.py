"""
Маппинг погодных кодов на эмодзи.
Теперь используется из модели Weather, но оставляем для совместимости.
"""

from src.core.weather_api import WeatherAPI


def get_emoji(weather_code: int) -> str:
    """Возвращает эмодзи по WMO коду."""
    _, _, emoji = WeatherAPI.WEATHER_CODES.get(weather_code, ("", "", "❓"))
    return emoji


def get_icon_name(weather_code: int) -> str:
    """Возвращает ключ иконки."""
    _, icon_key, _ = WeatherAPI.WEATHER_CODES.get(weather_code, ("", "unknown", ""))
    return icon_key