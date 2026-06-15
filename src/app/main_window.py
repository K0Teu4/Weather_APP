"""
Главное окно приложения.
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QListWidget,
    QListWidgetItem, QFrame, QScrollArea,
    QTabWidget, QGraphicsOpacityEffect,
    QProgressBar, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QTimer
from PySide6.QtGui import QFont

from src.models.weather import Weather, Forecast, HourlyForecast
from src.models.location import Location
from src.utils.formatters import format_date, format_wind
from src.utils.i18n import i18n
from src.widgets.hourly_chart import HourlyChart


class WeatherCard(QFrame):
    """Карточка прогноза — компактная, без эффектов."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.NoFrame)
        self.setFixedSize(185, 110)
        self.setStyleSheet("""
            WeatherCard {
                background: transparent;
                border-radius: 12px;
            }
        """)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(6, 4, 6, 4)
        self._layout.setSpacing(2)

    def set_data(self, forecast: Forecast):
        # Clear
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                while item.layout().count():
                    sub = item.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

        # Date + description row
        top = QHBoxLayout()
        top.setSpacing(4)

        date_lbl = QLabel(format_date(forecast.date))
        date_lbl.setFont(QFont("Segoe UI", 9, QFont.Bold))
        date_lbl.setStyleSheet("color: white; background: transparent;")
        top.addWidget(date_lbl)

        top.addStretch()

        desc_lbl = QLabel(forecast.description)
        desc_lbl.setFont(QFont("Segoe UI", 8))
        desc_lbl.setStyleSheet("color: rgba(255,255,255,140); background: transparent;")
        desc_lbl.setAlignment(Qt.AlignRight)
        top.addWidget(desc_lbl)

        self._layout.addLayout(top)

        # Icon + temp row
        bottom = QHBoxLayout()
        bottom.setSpacing(6)

        icon_lbl = QLabel(forecast.emoji)
        icon_lbl.setFont(QFont("Segoe UI", 24))
        icon_lbl.setStyleSheet("color: white; background: transparent;")
        bottom.addWidget(icon_lbl)

        bottom.addStretch()

        temp_lbl = QLabel(forecast.range_str)
        temp_lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))
        temp_lbl.setStyleSheet("color: #FFD700; background: transparent;")
        temp_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        bottom.addWidget(temp_lbl)

        self._layout.addLayout(bottom)


class DetailItem(QWidget):
    """Элемент детали погоды."""

    def __init__(self, icon: str, title: str, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(4)

        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont("Segoe UI", 14))
        icon_lbl.setStyleSheet("background: transparent;")
        layout.addWidget(icon_lbl)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(0)

        self.title_label = QLabel(title)
        self.title_label.setFont(QFont("Segoe UI", 9))
        self.title_label.setStyleSheet("color: rgba(255,255,255,120); background: transparent;")
        text_layout.addWidget(self.title_label)

        self.value_label = QLabel("--")
        self.value_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.value_label.setStyleSheet("color: white; background: transparent;")
        text_layout.addWidget(self.value_label)

        layout.addLayout(text_layout)
        layout.addStretch()


class MainWindow(QMainWindow):
    """Главное окно."""

    weather_updated = Signal()
    location_changed = Signal(Location)
    search_requested = Signal(str)
    mini_mode_requested = Signal()
    city_removed = Signal(str)

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.setWindowTitle(i18n.t("app_name"))
        self.setMinimumSize(420, 720)
        self.setMaximumWidth(480)

        self._current_theme = "dark_blue"
        self._apply_theme(self._current_theme)

        central = QWidget()
        self.setCentralWidget(central)

        self.layout = QVBoxLayout(central)
        self.layout.setSpacing(6)
        self.layout.setContentsMargins(16, 10, 16, 10)

        self._build_ui()
        self._apply_animations()

        self.current_weather = None
        self.current_forecast = []
        self.current_hourly = []

    def _apply_theme(self, theme_name: str):
        """Применяет тему к окну."""
        themes = {
            "dark_blue": ("#1a1a2e", "#222240", "#1a1a2e", "#4FC3F7"),
            "dark_green": ("#1a2e1a", "#224022", "#1a2e1a", "#66BB6A"),
            "dark_orange": ("#2e1a0a", "#402a12", "#2e1a0a", "#FFA726"),
        }
        start, mid, end, accent = themes.get(theme_name, themes["dark_blue"])
        self._current_theme = theme_name

        self.setStyleSheet(f"""
            QMainWindow {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 {start},
                    stop: 0.5 {mid},
                    stop: 1 {end}
                );
            }}
        """)

    def apply_theme(self, theme_name: str):
        """Публичный метод для применения темы извне."""
        self._apply_theme(theme_name)

    def _build_ui(self):
        # === ВКЛАДКИ ГОРОДОВ ===
        self.city_tabs = QTabWidget()
        self.city_tabs.setDocumentMode(True)
        self.city_tabs.setTabsClosable(True)
        self.city_tabs.setMovable(True)
        self.city_tabs.setElideMode(Qt.ElideRight)
        self.city_tabs.setUsesScrollButtons(True)
        self.city_tabs.setStyleSheet("""
            QTabWidget::pane { border: none; background: transparent; margin: 0px; padding: 0px; }
            QTabBar::tab {
                background: rgba(255,255,255,8);
                color: rgba(255,255,255,150);
                padding: 6px 12px;
                border-radius: 8px;
                margin-right: 4px;
                font-size: 12px;
                min-width: 50px;
                max-width: 100px;
            }
            QTabBar::tab:selected { background: rgba(79,195,247,35); color: white; }
            QTabBar::tab:hover { background: rgba(255,255,255,15); }
            QTabBar::close-button { image: none; subcontrol-position: right; padding-left: 4px; }
            QTabBar::close-button:hover { background: rgba(255,80,80,70); border-radius: 4px; }
        """)
        self.city_tabs.tabCloseRequested.connect(self._on_tab_close_requested)
        self.city_tabs.currentChanged.connect(self._on_tab_changed)
        self.layout.addWidget(self.city_tabs)

        # === ШАПКА ===
        header = QHBoxLayout()
        header.setSpacing(8)

        self.city_label = QLabel(i18n.t("loading"))
        self.city_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.city_label.setStyleSheet("color: white; background: transparent;")
        self.city_label.setWordWrap(True)
        header.addWidget(self.city_label, stretch=1)

        settings_btn = QPushButton("⚙️")
        settings_btn.setFixedSize(32, 32)
        settings_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,10);
                border-radius: 16px;
                border: none;
                font-size: 14px;
            }
            QPushButton:hover { background-color: rgba(255,255,255,20); }
        """)
        settings_btn.clicked.connect(self.app.show_settings)
        header.addWidget(settings_btn)

        self.layout.addLayout(header)

        # === ПОИСК ===
        search_row = QHBoxLayout()
        search_row.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(i18n.t("search_placeholder"))
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255,255,255,10);
                border-radius: 12px;
                border: none;
                padding: 10px 14px;
                color: white;
                font-size: 14px;
            }
        """)
        self.search_input.returnPressed.connect(self._search_city)
        search_row.addWidget(self.search_input, stretch=1)

        # Кнопка геолокации
        geo_btn = QPushButton("📍")
        geo_btn.setFixedSize(36, 36)
        geo_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,12);
                border-radius: 18px;
                border: none;
                font-size: 14px;
            }
            QPushButton:hover { background-color: rgba(255,255,255,22); }
        """)
        geo_btn.setToolTip("Определить местоположение")
        geo_btn.clicked.connect(self._search_by_geolocation)
        search_row.addWidget(geo_btn)

        search_btn = QPushButton("🔍")
        search_btn.setFixedSize(36, 36)
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,12);
                border-radius: 18px;
                border: none;
                font-size: 13px;
            }
            QPushButton:hover { background-color: rgba(255,255,255,22); }
        """)
        search_btn.clicked.connect(self._search_city)
        search_row.addWidget(search_btn)

        self.layout.addLayout(search_row)

        # Индикатор загрузки
        self.search_progress = QProgressBar()
        self.search_progress.setRange(0, 0)
        self.search_progress.setMaximumHeight(2)
        self.search_progress.setStyleSheet("""
            QProgressBar { background: transparent; border: none; }
            QProgressBar::chunk { background-color: #4FC3F7; }
        """)
        self.search_progress.setVisible(False)
        self.layout.addWidget(self.search_progress)

        # Результаты поиска
        self.search_results = QListWidget()
        self.search_results.setMaximumHeight(200)
        self.search_results.setStyleSheet("""
            QListWidget {
                background-color: rgba(25,25,40,250);
                border-radius: 12px;
                border: none;
                color: white;
                padding: 6px;
            }
            QListWidget::item { padding: 10px; border-radius: 8px; }
            QListWidget::item:hover { background-color: rgba(255,255,255,10); }
        """)
        self.search_results.itemClicked.connect(self._select_city)
        self.search_results.setVisible(False)
        self.layout.addWidget(self.search_results)

        # === ТЕКУЩАЯ ПОГОДА ===
        self.weather_container = QWidget()
        self.weather_container.setStyleSheet("background: transparent;")
        weather_layout = QVBoxLayout(self.weather_container)
        weather_layout.setSpacing(6)
        weather_layout.setContentsMargins(0, 0, 0, 0)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        self.icon_label = QLabel("⏳")
        self.icon_label.setFont(QFont("Segoe UI", 48))
        self.icon_label.setStyleSheet("color: white; background: transparent;")
        top_row.addWidget(self.icon_label, alignment=Qt.AlignCenter)

        temp_col = QVBoxLayout()
        temp_col.setSpacing(2)

        self.temp_label = QLabel("--°")
        self.temp_label.setFont(QFont("Segoe UI", 42, QFont.Bold))
        self.temp_label.setStyleSheet("color: white; background: transparent;")
        self.temp_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        temp_col.addWidget(self.temp_label)

        self.desc_label = QLabel("...")
        self.desc_label.setFont(QFont("Segoe UI", 13))
        self.desc_label.setStyleSheet("color: rgba(255,255,255,170); background: transparent;")
        temp_col.addWidget(self.desc_label)

        top_row.addLayout(temp_col)
        weather_layout.addLayout(top_row)

        # Детали
        details = QHBoxLayout()
        details.setSpacing(4)

        self.feels_item = DetailItem("🌡️", i18n.t("feels_like"))
        self.humidity_item = DetailItem("💧", i18n.t("humidity"))
        self.wind_item = DetailItem("💨", i18n.t("wind"))

        for item in [self.feels_item, self.humidity_item, self.wind_item]:
            details.addWidget(item, stretch=1)

        weather_layout.addLayout(details)
        self.layout.addWidget(self.weather_container)

        # === ЗАГРУЗКА ===
        self.loading_label = QLabel(i18n.t("loading"))
        self.loading_label.setFont(QFont("Segoe UI", 14))
        self.loading_label.setStyleSheet("color: rgba(255,255,255,120); background: transparent;")
        self.loading_label.setAlignment(Qt.AlignCenter)
        self.loading_label.setVisible(False)
        self.layout.addWidget(self.loading_label)

        # === ПОЧАСОВОЙ ПРОГНОЗ ===
        hourly_container = QWidget()
        hourly_container.setStyleSheet("background: transparent;")
        hourly_layout = QVBoxLayout(hourly_container)
        hourly_layout.setContentsMargins(0, 0, 0, 0)
        hourly_layout.setSpacing(8)

        hourly_header = QLabel(i18n.t("hourly_forecast"))
        hourly_header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        hourly_header.setStyleSheet("color: white; background: transparent;")
        hourly_layout.addWidget(hourly_header)

        self.hourly_chart = HourlyChart()
        hourly_layout.addWidget(self.hourly_chart)

        self.layout.addWidget(hourly_container)
        self.hourly_container = hourly_container

        # === ПРОГНОЗ НА 7 ДНЕЙ ===
        forecast_container = QWidget()
        forecast_container.setStyleSheet("background: transparent;")
        forecast_layout = QVBoxLayout(forecast_container)
        forecast_layout.setContentsMargins(0, 0, 0, 0)
        forecast_layout.setSpacing(8)

        forecast_header = QLabel(i18n.t("daily_forecast"))
        forecast_header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        forecast_header.setStyleSheet("color: white; background: transparent;")
        forecast_layout.addWidget(forecast_header)

        self.forecast_scroll = QScrollArea()
        self.forecast_scroll.setWidgetResizable(True)
        self.forecast_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.forecast_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.forecast_scroll.setFrameShape(QFrame.NoFrame)
        self.forecast_scroll.setFixedHeight(120)
        self.forecast_scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:horizontal {
                height: 6px;
                background: rgba(255,255,255,10);
                border-radius: 3px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background: rgba(255,255,255,50);
                border-radius: 3px;
                min-width: 40px;
            }
            QScrollBar::handle:horizontal:hover { background: rgba(255,255,255,70); }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }
        """)

        self.forecast_widget = QWidget()
        self.forecast_widget.setStyleSheet("background: transparent;")
        self.forecast_layout = QHBoxLayout(self.forecast_widget)
        self.forecast_layout.setSpacing(8)
        self.forecast_layout.setContentsMargins(0, 0, 0, 0)
        self.forecast_layout.setAlignment(Qt.AlignLeft)

        self.forecast_scroll.setWidget(self.forecast_widget)
        forecast_layout.addWidget(self.forecast_scroll)

        self.layout.addWidget(forecast_container)
        self.forecast_container = forecast_container

        # Кнопка мини-режима
        mini_btn = QPushButton(i18n.t("mini_mode"))
        mini_btn.setCursor(Qt.PointingHandCursor)
        mini_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,10);
                color: white;
                border-radius: 12px;
                padding: 10px 24px;
                font-size: 13px;
                border: none;
            }
            QPushButton:hover { background-color: rgba(255,255,255,18); }
        """)
        mini_btn.clicked.connect(self._activate_mini_mode)
        self.layout.addWidget(mini_btn, alignment=Qt.AlignCenter)

        self.layout.addStretch()

    def _apply_animations(self):
        self.opacity_effect = QGraphicsOpacityEffect(self.centralWidget())
        self.centralWidget().setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0)

        self.fade_in = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_in.setDuration(350)
        self.fade_in.setStartValue(0)
        self.fade_in.setEndValue(1)
        self.fade_in.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_in.start()

    def _activate_mini_mode(self):
        self.mini_mode_requested.emit()
        self.hide()

    def show_loading(self):
        self.weather_container.setVisible(False)
        self.hourly_container.setVisible(False)
        self.forecast_container.setVisible(False)
        self.loading_label.setVisible(True)
        self.loading_label.setText(i18n.t("loading"))
        QApplication.processEvents()

    def hide_loading(self):
        self.loading_label.setVisible(False)
        self.weather_container.setVisible(True)
        self.hourly_container.setVisible(True)
        self.forecast_container.setVisible(True)

    def _on_tab_changed(self, index):
        if index < 0:
            return
        cities = self.app.settings.get_cities()
        if 0 <= index < len(cities):
            city = cities[index]
            loc = Location(name=city["name"], lat=city["lat"], lon=city["lon"])
            self.show_loading()
            self.location_changed.emit(loc)

    def _on_tab_close_requested(self, index):
        cities = self.app.settings.get_cities()
        if index < 0 or index >= len(cities):
            return

        city_name = cities[index]["name"]

        if len(cities) <= 1:
            QMessageBox.warning(self, i18n.t("app_name"), i18n.t("cannot_remove_last"))
            return

        reply = QMessageBox.question(
            self, i18n.t("remove_city"), f"{city_name}?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.city_removed.emit(city_name)

    def update_tabs(self, cities: list, current_city: str = None):
        self.city_tabs.blockSignals(True)

        while self.city_tabs.count() > 0:
            self.city_tabs.removeTab(0)

        current_index = 0
        for i, city in enumerate(cities):
            tab_widget = QWidget()
            tab_widget.setStyleSheet("background: transparent;")
            self.city_tabs.addTab(tab_widget, city["name"])
            if current_city and city["name"] == current_city:
                current_index = i

        self.city_tabs.setCurrentIndex(current_index)
        self.city_tabs.blockSignals(False)

    def update_weather(
        self, weather: Weather, forecast: list[Forecast], 
        hourly: list[HourlyForecast], location: Location
    ):
        self.hide_loading()

        self.current_weather = weather
        self.current_forecast = forecast
        self.current_hourly = hourly

        name = location.display_name
        if len(name) > 35:
            name = name[:32] + "..."
        self.city_label.setText(name)
        self.city_label.setToolTip(location.display_name)

        self.icon_label.setText(weather.emoji)
        self.temp_label.setText(f"{weather.temperature:+.1f}°")
        self.desc_label.setText(weather.description)

        self.feels_item.value_label.setText(f"{weather.feels_like:+.1f}°")
        self.humidity_item.value_label.setText(f"{weather.humidity}%")
        self.wind_item.value_label.setText(format_wind(weather.wind_speed))

        self.hourly_chart.update_data(hourly)

        while self.forecast_layout.count():
            item = self.forecast_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if forecast:
            for i, fc in enumerate(forecast):
                card = WeatherCard()
                card.set_data(fc)
                self.forecast_layout.addWidget(card)
        else:
            no_data = QLabel(i18n.t("not_found"))
            no_data.setStyleSheet("color: rgba(255,255,255,80); background: transparent;")
            self.forecast_layout.addWidget(no_data)

        self.search_results.setVisible(False)
        self.search_progress.setVisible(False)
        self.search_input.clear()

    def show_search_results(self, locations: list[Location]):
        self.search_progress.setVisible(False)
        self.search_results.clear()

        if locations:
            for loc in locations:
                item = QListWidgetItem(f"📍 {loc.name}")
                item.setData(Qt.UserRole, loc)
                item.setFont(QFont("Segoe UI", 11))
                item.setToolTip(f"{loc.lat:.4f}, {loc.lon:.4f}")
                self.search_results.addItem(item)
            self.search_results.setVisible(True)
        else:
            item = QListWidgetItem(i18n.t("not_found"))
            item.setFont(QFont("Segoe UI", 11))
            self.search_results.addItem(item)
            self.search_results.setVisible(True)

    def _search_city(self):
        query = self.search_input.text().strip()
        if not query:
            return
        self.search_results.setVisible(False)
        self.search_progress.setVisible(True)
        self.search_requested.emit(query)

    def _search_by_geolocation(self):
        """Поиск по текущей геопозиции."""
        self.search_input.setText(i18n.t("loading"))
        self.search_results.setVisible(False)
        self.search_progress.setVisible(True)
        self.search_requested.emit("__GEOLOCATION__")

    def _select_city(self, item: QListWidgetItem):
        location = item.data(Qt.UserRole)
        if isinstance(location, Location):
            self.search_results.setVisible(False)
            self.search_input.clear()
            self.show_loading()
            self.location_changed.emit(location)

    def retranslate(self):
        self.setWindowTitle(i18n.t("app_name"))
        self.search_input.setPlaceholderText(i18n.t("search_placeholder"))
        self.loading_label.setText(i18n.t("loading"))
        self.feels_item.title_label.setText(i18n.t("feels_like"))
        self.humidity_item.title_label.setText(i18n.t("humidity"))
        self.wind_item.title_label.setText(i18n.t("wind"))

        if self.current_weather:
            self.update_weather(self.current_weather, self.current_forecast, 
                              self.current_hourly, self.app.current_location)
