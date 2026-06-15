#!/usr/bin/env python3
"""
WeatherApp — точка входа.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontInfo  # <-- ДОБАВИЛИ

from src.app.tray_icon import TrayApplication


def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("WeatherApp")
    app.setOrganizationName("WeatherAppDev")
    
    # Шрифт Inter если доступен
    font = QFont("Inter", 10)
    if not QFontInfo(font).exactMatch():
        font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    tray_app = TrayApplication()
    tray_app.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()