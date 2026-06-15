"""
Системные уведомления Windows через Qt.
"""

from PySide6.QtWidgets import QSystemTrayIcon
from PySide6.QtGui import QIcon


class NotificationManager:
    """Отправляет уведомления через иконку трея."""
    
    def __init__(self, tray_icon: QSystemTrayIcon):
        self.tray = tray_icon
    
    def notify(self, title: str, message: str, icon=None):
        if self.tray and self.tray.supportsMessages():
            self.tray.showMessage(title, message, icon or QSystemTrayIcon.Information, 5000)
    
    def weather_alert(self, condition: str, advice: str):
        self.notify(f"⚠️ {condition}", advice, QSystemTrayIcon.Warning)