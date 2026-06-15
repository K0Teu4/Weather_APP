"""
Локализация приложения.
"""

TRANSLATIONS = {
    "ru": {
        "app_name": "WeatherApp",
        "search_placeholder": "🔍 Введите город...",
        "feels_like": "Ощущается",
        "humidity": "Влажность",
        "wind": "Ветер",
        "hourly_forecast": "📈 Почасовой прогноз",
        "daily_forecast": "📅 Прогноз на 7 дней",
        "mini_mode": "📱 Мини-режим",
        "settings": "⚙️ Настройки",
        "today": "Сегодня",
        "loading": "⏳ Загрузка погоды...",
        "not_found": "❌ Город не найден",
        "save": "💾 Сохранить",
        "cancel": "Отмена",
        "auto_start": "Автозапуск с Windows",
        "notifications": "Умные уведомления",
        "theme": "Тема",
        "language": "Язык",
        "interval": "Интервал",
        "minutes": "мин",
        "general": "🔔 Общие",
        "ui": "🎨 Интерфейс",
        "update": "🔄 Обновление",
        "dark_blue": "🌙 Тёмно-синяя",
        "dark_green": "🌿 Тёмно-зелёная",
        "dark_orange": "🍊 Тёмно-оранжевая",
        "russian": "🇷🇺 Русский",
        "english": "🇬🇧 English",
        "cities": "🌍 Города",
        "show": "☀️ Показать",
        "refresh": "🔄 Обновить",
        "quit": "❌ Выход",
        "remove_city": "Удалить город?",
        "yes": "Да",
        "no": "Нет",
        "cannot_remove_last": "Нельзя удалить последний город",
    },
    "en": {
        "app_name": "WeatherApp",
        "search_placeholder": "🔍 Enter city...",
        "feels_like": "Feels like",
        "humidity": "Humidity",
        "wind": "Wind",
        "hourly_forecast": "📈 Hourly Forecast",
        "daily_forecast": "📅 7-Day Forecast",
        "mini_mode": "📱 Mini Mode",
        "settings": "⚙️ Settings",
        "today": "Today",
        "loading": "⏳ Loading weather...",
        "not_found": "❌ City not found",
        "save": "💾 Save",
        "cancel": "Cancel",
        "auto_start": "Auto-start with Windows",
        "notifications": "Smart notifications",
        "theme": "Theme",
        "language": "Language",
        "interval": "Interval",
        "minutes": "min",
        "general": "🔔 General",
        "ui": "🎨 Interface",
        "update": "🔄 Update",
        "dark_blue": "🌙 Dark Blue",
        "dark_green": "🌿 Dark Green",
        "dark_orange": "🍊 Dark Orange",
        "russian": "🇷🇺 Russian",
        "english": "🇬🇧 English",
        "cities": "🌍 Cities",
        "show": "☀️ Show",
        "refresh": "🔄 Refresh",
        "quit": "❌ Exit",
        "remove_city": "Remove city?",
        "yes": "Yes",
        "no": "No",
        "cannot_remove_last": "Cannot remove the last city",
    }
}


class I18n:
    """Менеджер локализации."""

    def __init__(self, lang: str = "ru"):
        self._lang = lang if lang in TRANSLATIONS else "ru"

    def set_language(self, lang: str):
        self._lang = lang if lang in TRANSLATIONS else "ru"

    def t(self, key: str) -> str:
        """Возвращает перевод."""
        return TRANSLATIONS.get(self._lang, TRANSLATIONS["ru"]).get(key, key)

    @property
    def language(self) -> str:
        return self._lang


# Глобальный экземпляр
i18n = I18n("ru")
