"""
Компактное окно — без рамок, красивый виджет погоды.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QPoint, QSettings
from PySide6.QtGui import QFont, QColor, QMouseEvent

from src.models.weather import Weather
from src.models.location import Location


class MiniWindow(QWidget):
    """Мини-режим погоды."""
    
    def __init__(self, app):
        super().__init__()
        self.app = app
        
        self.settings = QSettings("WeatherApp", "MiniWindow")
        pos = self.settings.value("position", QPoint(100, 100))
        
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.setFixedSize(150, 160)
        self.move(pos)
        
        self._drag_pos = QPoint()
        self._is_dragging = False
        
        self._build_ui()
    
    def _build_ui(self):
        self.container = QWidget(self)
        self.container.setGeometry(0, 0, 150, 160)
        self.container.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #2a2a4a,
                    stop: 0.5 #3a3a6a,
                    stop: 1 #2a2a4a
                );
                border-radius: 20px;
            }
        """)
        
        shadow = QGraphicsDropShadowEffect(self.container)
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 6)
        self.container.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)
        
        # Кнопка закрытия
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(22, 22)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,12);
                color: white;
                border-radius: 11px;
                font-size: 11px;
                border: none;
            }
            QPushButton:hover {
                background-color: rgba(255,100,100,70);
            }
        """)
        close_btn.clicked.connect(self.hide)
        
        header = QHBoxLayout()
        header.addStretch()
        header.addWidget(close_btn)
        layout.addLayout(header)
        
        # Иконка
        self.icon_label = QLabel("⏳")
        self.icon_label.setFont(QFont("Segoe UI", 32))
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(self.icon_label)
        
        # Температура
        self.temp_label = QLabel("--°")
        self.temp_label.setFont(QFont("Segoe UI", 26, QFont.Bold))
        self.temp_label.setAlignment(Qt.AlignCenter)
        self.temp_label.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(self.temp_label)
        
        # Город
        self.city_label = QLabel("...")
        self.city_label.setFont(QFont("Segoe UI", 9))
        self.city_label.setAlignment(Qt.AlignCenter)
        self.city_label.setStyleSheet("color: rgba(255,255,255,160); background: transparent;")
        self.city_label.setWordWrap(False)
        layout.addWidget(self.city_label)
        
        # Подсказка
        hint = QLabel("🖱 перетащить · 2× клик")
        hint.setFont(QFont("Segoe UI", 7))
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet("color: rgba(255,255,255,80); background: transparent;")
        layout.addWidget(hint)
    
    def update_weather(self, weather: Weather, location: Location):
        self.icon_label.setText(weather.emoji)
        self.temp_label.setText(f"{weather.temperature:+.1f}°")
        
        name = location.name
        if len(name) > 18:
            name = name[:15] + "..."
        self.city_label.setText(name)
        self.city_label.setToolTip(location.display_name)
    
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self._is_dragging = False
            event.accept()
    
    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self._is_dragging = True
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
    
    def mouseReleaseEvent(self, event: QMouseEvent):
        if self._is_dragging:
            self.settings.setValue("position", self.pos())
        event.accept()
    
    def mouseDoubleClickEvent(self, event: QMouseEvent):
        self.app.show_main_window()
        self.hide()
        event.accept()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()
        event.accept()
    
    def hideEvent(self, event):
        self.settings.setValue("position", self.pos())
        event.accept()