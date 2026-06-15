"""
Форматирование данных для отображения.
"""

from datetime import datetime


def format_date(date_str: str) -> str:
    """Форматирует дату: 'Сегодня, 14.06' или '15.06'."""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return date_str
    
    today = datetime.now().date()
    
    if dt.date() == today:
        return f"Сегодня, {dt.day:02d}.{dt.month:02d}"
    
    return f"{dt.day:02d}.{dt.month:02d}"


def format_wind(speed: float) -> str:
    """Форматирует скорость ветра с единицами."""
    if speed < 1:
        return "0 км/ч"
    return f"{speed:.1f} км/ч"


def format_humidity(humidity: int) -> str:
    """Описание влажности."""
    if humidity < 30:
        return "сухо"
    elif humidity < 60:
        return "комфортно"
    else:
        return "влажно"