"""
Главный класс приложения.
"""

from PySide6.QtWidgets import (
    QSystemTrayIcon, QMenu, QApplication
)
from PySide6.QtGui import QAction
from PySide6.QtCore import QTimer, Qt, QThread, Signal

from src.core.weather_api import WeatherAPI
from src.core.geolocation import GeoLocator
from src.core.autostart import AutoStartManager
from src.core.notifications import NotificationManager
from src.core.settings_manager import SettingsManager
from src.core.cache_manager import CacheManager
from src.models.location import Location
from src.models.settings import AppSettings
from src.utils.i18n import i18n
from src.app.main_window import MainWindow
from src.app.mini_window import MiniWindow
from src.app.settings_dialog import SettingsDialog
from src.app.theme_manager import ThemeManager


class Worker(QThread):
    """Универсальный поток для API-запросов."""

    finished = Signal(object, object, object)
    search_finished = Signal(list)
    geo_finished = Signal(object)
    error = Signal(str)

    def __init__(self, api: WeatherAPI, geo: GeoLocator = None, mode: str = "weather", **kwargs):
        super().__init__()
        self.api = api
        self.geo = geo
        self.mode = mode
        self.kwargs = kwargs

    def run(self):
        try:
            if self.mode == "weather":
                result = self.api.get_weather(self.kwargs["lat"], self.kwargs["lon"])
                self.finished.emit(*result)
            elif self.mode == "search":
                query = self.kwargs["query"]
                if query == "__GEOLOCATION__" and self.geo:
                    loc = self.geo.get_location()
                    if loc:
                        location = Location(
                            name=loc["name"],
                            lat=loc["lat"],
                            lon=loc["lon"],
                            country=loc.get("country", ""),
                            is_default=False
                        )
                        self.geo_finished.emit(location)
                    else:
                        self.search_finished.emit([])
                else:
                    result = self.api.search_city(query)
                    self.search_finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class TrayApplication(QSystemTrayIcon):
    """Главный класс — иконка в трее + управление окнами."""

    def __init__(self):
        super().__init__()

        self.api = WeatherAPI()
        self.geo = GeoLocator()
        self.settings = SettingsManager()
        self.cache = CacheManager()
        self.theme_manager = ThemeManager()

        self.current_location = self._get_initial_location()

        self.current_weather = None
        self.forecast = []
        self.hourly = []
        self._last_weather_code = None

        self._worker = None

        self.main_window = None
        self.mini_window = None
        self.settings_dialog = None

        self._setup_tray()
        self._setup_menu()
        self._setup_timer()

        self.show()
        QTimer.singleShot(500, self._update_weather)

    def _get_initial_location(self) -> Location:
        cities = self.settings.get_cities()
        if cities:
            first = cities[0]
            return Location(name=first["name"], lat=first["lat"], lon=first["lon"], is_default=True)

        city = self.settings.get("city", "Moscow")
        lat = self.settings.get("lat", 55.7558)
        lon = self.settings.get("lon", 37.6173)
        return Location(name=city, lat=lat, lon=lon, is_default=True)

    def _setup_tray(self):
        self.setIcon(QApplication.style().standardIcon(
            QApplication.style().StandardPixmap.SP_ComputerIcon
        ))
        self.setToolTip("WeatherApp — загрузка...")
        self.activated.connect(self._on_tray_activated)

    def _setup_menu(self):
        menu = QMenu()

        show_action = QAction("☀️ Показать", self)
        show_action.triggered.connect(self.show_main_window)
        menu.addAction(show_action)

        mini_action = QAction("📱 Мини-режим", self)
        mini_action.triggered.connect(self.show_mini_window)
        menu.addAction(mini_action)

        menu.addSeparator()

        cities = self.settings.get_cities()
        if len(cities) > 1:
            cities_menu = menu.addMenu("🌍 Города")
            for city in cities:
                action = QAction(city["name"], self)
                action.triggered.connect(lambda checked, c=city: self._switch_city(c))
                cities_menu.addAction(action)
            menu.addSeparator()

        refresh_action = QAction("🔄 Обновить", self)
        refresh_action.triggered.connect(self._update_weather)
        menu.addAction(refresh_action)

        settings_action = QAction("⚙️ Настройки", self)
        settings_action.triggered.connect(self.show_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("❌ Выход", self)
        quit_action.triggered.connect(self._quit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)
        self.notifier = NotificationManager(self)

    def _setup_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_weather)
        interval = self.settings.get("update_interval", 30) * 60 * 1000
        self.timer.start(interval)

    def _on_tray_activated(self, reason):
        if reason in [QSystemTrayIcon.ActivationReason.DoubleClick, 
                      QSystemTrayIcon.ActivationReason.Trigger]:
            self.show_main_window()

    def show_main_window(self):
        if self.main_window is None:
            self.main_window = MainWindow(self)
            self.main_window.weather_updated.connect(self._update_weather)
            self.main_window.location_changed.connect(self._on_location_changed)
            self.main_window.search_requested.connect(self._search_city)
            self.main_window.mini_mode_requested.connect(self.show_mini_window)
            self.main_window.city_removed.connect(self._on_city_removed)

            # Sync tabs with current city
            self.main_window.update_tabs(
                self.settings.get_cities(),
                current_city=self.current_location.name
            )

            # Apply current theme
            current_theme = self.settings.get("theme", "dark_blue")
            self.main_window.apply_theme(current_theme)

        if not self.main_window.isVisible():
            self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()

        if self.current_weather:
            self.main_window.update_weather(
                self.current_weather, self.forecast, self.hourly, self.current_location
            )

    def show_mini_window(self):
        if self.mini_window is None:
            self.mini_window = MiniWindow(self)

        self.mini_window.show()
        self.mini_window.raise_()

        if self.main_window and self.main_window.isVisible():
            self.main_window.hide()

        if self.current_weather:
            self.mini_window.update_weather(self.current_weather, self.current_location)

    def show_settings(self):
        if self.settings_dialog is None:
            self.settings_dialog = SettingsDialog(self)
            self.settings_dialog.settings_changed.connect(self._on_settings_changed)

        self.settings_dialog.show()
        self.settings_dialog.raise_()

    def _update_weather(self):
        if self._worker and self._worker.isRunning():
            return

        self.setToolTip("WeatherApp — обновление...")

        cache_key = f"{self.current_location.lat:.4f},{self.current_location.lon:.4f}"
        cached = self.cache.get(cache_key, "weather")

        if cached:
            self.current_weather = cached["weather"]
            self.forecast = cached["forecast"]
            self.hourly = cached.get("hourly", [])
            self._update_ui()

        self._worker = Worker(self.api, "weather", 
                             lat=self.current_location.lat, 
                             lon=self.current_location.lon)
        self._worker.finished.connect(self._on_weather_loaded)
        self._worker.error.connect(self._on_weather_error)
        self._worker.start()

    def _on_weather_loaded(self, weather, forecast, hourly):
        if weather:
            self.current_weather = weather
            self.forecast = forecast or []
            self.hourly = hourly or []

            cache_key = f"{self.current_location.lat:.4f},{self.current_location.lon:.4f}"
            self.cache.set(cache_key, {
                "weather": weather,
                "forecast": forecast or [],
                "hourly": hourly or []
            }, "weather")

            self._update_ui()
            self._check_smart_alerts(weather)
        else:
            self.setToolTip("WeatherApp — ошибка загрузки")

    def _on_weather_error(self, error_msg):
        print(f"[Tray] Ошибка: {error_msg}")
        self.setToolTip("WeatherApp — ошибка сети")

        cache_key = f"{self.current_location.lat:.4f},{self.current_location.lon:.4f}"
        cached = self.cache.get(cache_key, "weather")
        if cached:
            self.current_weather = cached["weather"]
            self.forecast = cached["forecast"]
            self.hourly = cached.get("hourly", [])
            self._update_ui()

    def _check_smart_alerts(self, weather):
        if not self.settings.get("notifications", True):
            return

        if self._last_weather_code is None:
            self._last_weather_code = weather.weather_code
            return

        if weather.weather_code == self._last_weather_code:
            return

        if weather.weather_code in [61, 63, 65, 80, 81, 82]:
            self.notifier.weather_alert("🌧️ Дождь", "Сейчас идёт дождь. Возьми зонт!")
        elif weather.weather_code in [71, 73, 75, 85, 86]:
            self.notifier.weather_alert("🌨️ Снег", "Идёт снег. Одевайся теплее!")
        elif weather.weather_code in [95, 96, 99]:
            self.notifier.weather_alert("⛈️ Гроза", "Гроза! Оставайся в помещении.")

        self._last_weather_code = weather.weather_code

    def _search_city(self, query: str):
        if self._worker and self._worker.isRunning():
            return

        self._worker = Worker(self.api, self.geo, "search", query=query)
        self._worker.search_finished.connect(self._on_search_results)
        self._worker.geo_finished.connect(self._on_geo_result)
        self._worker.error.connect(self._on_search_error)
        self._worker.start()

    def _on_search_results(self, locations):
        if self.main_window and self.main_window.isVisible():
            self.main_window.show_search_results(locations)

    def _on_geo_result(self, location: Location):
        if self.main_window and self.main_window.isVisible():
            self.main_window.search_results.clear()
            item = QListWidgetItem(f"📍 {location.name}")
            item.setData(Qt.UserRole, location)
            from PySide6.QtGui import QFont
            item.setFont(QFont("Segoe UI", 11))
            self.main_window.search_results.addItem(item)
            self.main_window.search_results.setVisible(True)
            self.main_window.search_progress.setVisible(False)

    def _on_search_error(self, error_msg):
        print(f"[Tray] Ошибка поиска: {error_msg}")
        if self.main_window and self.main_window.isVisible():
            self.main_window.search_progress.setVisible(False)

    def _on_location_changed(self, location: Location):
        self.current_location = location
        self.settings.save_city(location.name, location.lat, location.lon)
        self.settings.set("city", location.name)
        self.settings.set("lat", location.lat)
        self.settings.set("lon", location.lon)

        if self.main_window and self.main_window.isVisible():
            self.main_window.show_loading()
            # Update tabs to show new city as active
            self.main_window.update_tabs(
                self.settings.get_cities(),
                current_city=location.name
            )

        self._update_weather()

    def _on_city_removed(self, city_name: str):
        cities = self.settings.get_cities()
        cities = [c for c in cities if c["name"] != city_name]
        self.settings.set("saved_cities", cities)

        if cities:
            first = cities[0]
            loc = Location(name=first["name"], lat=first["lat"], lon=first["lon"])
            self._on_location_changed(loc)

        if self.main_window:
            self.main_window.update_tabs(cities, current_city=self.current_location.name)

    def _switch_city(self, city: dict):
        loc = Location(name=city["name"], lat=city["lat"], lon=city["lon"])
        self._on_location_changed(loc)

    def _on_settings_changed(self, settings: AppSettings):
        self.settings.set("auto_start", settings.auto_start)
        self.settings.set("notifications", settings.notifications)
        self.settings.set("update_interval", settings.update_interval)
        self.settings.set("theme", settings.theme)
        self.settings.set("language", settings.language)

        # Apply theme immediately
        if self.main_window:
            self.main_window.apply_theme(settings.theme)

        # Apply language
        if settings.language != i18n.language:
            i18n.set_language(settings.language)
            if self.main_window:
                self.main_window.retranslate()
            if self.settings_dialog:
                self.settings_dialog.retranslate()

        # Autostart
        if settings.auto_start:
            AutoStartManager.enable()
        else:
            AutoStartManager.disable()

        self.timer.setInterval(settings.update_interval * 60 * 1000)

    def _update_ui(self):
        if self.main_window and self.main_window.isVisible():
            self.main_window.update_weather(
                self.current_weather, self.forecast, self.hourly, self.current_location
            )

        if self.mini_window and self.mini_window.isVisible():
            self.mini_window.update_weather(self.current_weather, self.current_location)

        if self.current_weather and hasattr(self.current_weather, 'description'):
            self.setToolTip(
                f"WeatherApp — {self.current_location.name}\n"
                f"{self.current_weather.description} {self.current_weather.temp_str}"
            )

    def _quit(self):
        self.timer.stop()
        if self._worker and self._worker.isRunning():
            self._worker.wait(1000)
        self.api.close()
        QApplication.quit()
