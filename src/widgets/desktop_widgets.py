"""
Виджет на рабочий стол — как Rainmeter.
Поверх обоев, без рамки, минималистичный.
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

from src.models.weather import Weather
from src.models.location import Location


class DesktopWidget(QWidget):
    """Виджет погоды на рабочий стол."""
    
    def __init__(self, app):
        super().__init__()
        self.app = app
        
        # Поверх всего, но кликабельный
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnBottomHint |  # ПОД другими окнами
            Qt.WindowType.Tool |
            Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.setFixedSize(200, 120)
        self.move(50, 50)  # Левый верхний угол
        
        self._build_ui()
        
        # Обновление каждые 30 мин
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh)
        self.timer.start(30 * 60 * 1000)
    
    def _build_ui(self):
        self.setStyleSheet("""
            QWidget {
                background: rgba(20, 20, 40, 180);
                border-radius: 16px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)
        
        self.city_label = QLabel("...")
        self.city_label.setFont(QFont("Segoe UI", 10))
        self.city_label.setStyleSheet("color: rgba(255,255,255,150); background: transparent;")
        layout.addWidget(self.city_label)
        
        self.temp_label = QLabel("--°")
        self.temp_label.setFont(QFont("Segoe UI", 36, QFont.Bold))
        self.temp_label.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(self.temp_label)
        
        self.desc_label = QLabel("...")
        self.desc_label.setFont(QFont("Segoe UI", 11))
        self.desc_label.setStyleSheet("color: rgba(255,255,255,180); background: transparent;")
        layout.addWidget(self.desc_label)
    
    def update_weather(self, weather: Weather, location: Location):
        self.city_label.setText(location.name)
        self.temp_label.setText(f"{weather.temperature:+.0f}°")
        self.desc_label.setText(weather.description)
    
    def _refresh(self):
        self.app._update_weather()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.app.show_main_window()