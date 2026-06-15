"""
Окно настроек.
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QCheckBox, QSpinBox, QPushButton, QGroupBox,
    QComboBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from src.models.settings import AppSettings
from src.core.autostart import AutoStartManager
from src.utils.i18n import i18n


class SettingsDialog(QDialog):
    """Диалог настроек."""

    settings_changed = Signal(AppSettings)

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.setWindowTitle(i18n.t("settings"))
        self.setMinimumWidth(380)

        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a2e;
                color: white;
            }
            QGroupBox {
                color: #4FC3F7;
                font-weight: bold;
                border: 1px solid rgba(255,255,255,15);
                border-radius: 12px;
                margin-top: 12px;
                padding-top: 16px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
            }
            QCheckBox {
                color: white;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 6px;
                border: 2px solid rgba(255,255,255,30);
            }
            QCheckBox::indicator:checked {
                background-color: #4FC3F7;
                border-color: #4FC3F7;
            }
            QSpinBox, QComboBox {
                background-color: rgba(255,255,255,10);
                color: white;
                border-radius: 8px;
                padding: 8px;
                border: 1px solid rgba(255,255,255,15);
            }
            QLabel {
                color: rgba(255,255,255,180);
            }
        """)

        self._build_ui()
        self._load_settings()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        self.title_label = QLabel(i18n.t("settings"))
        self.title_label.setFont(QFont("Segoe UI", 20, QFont.Bold))
        self.title_label.setStyleSheet("color: white;")
        layout.addWidget(self.title_label)

        # === Общие ===
        self.general_group = QGroupBox(i18n.t("general"))
        general_layout = QVBoxLayout(self.general_group)
        general_layout.setSpacing(12)

        self.autostart_check = QCheckBox(i18n.t("auto_start"))
        general_layout.addWidget(self.autostart_check)

        self.notifications_check = QCheckBox(i18n.t("notifications"))
        general_layout.addWidget(self.notifications_check)

        layout.addWidget(self.general_group)

        # === Интерфейс ===
        self.ui_group = QGroupBox(i18n.t("ui"))
        ui_layout = QVBoxLayout(self.ui_group)
        ui_layout.setSpacing(12)

        theme_row = QHBoxLayout()
        theme_row.setSpacing(12)
        self.theme_label = QLabel(i18n.t("theme") + ":")
        theme_row.addWidget(self.theme_label)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems([
            i18n.t("dark_blue"),
            i18n.t("dark_green"),
            i18n.t("dark_orange")
        ])
        theme_row.addWidget(self.theme_combo, stretch=1)
        ui_layout.addLayout(theme_row)

        lang_row = QHBoxLayout()
        lang_row.setSpacing(12)
        self.lang_label = QLabel(i18n.t("language") + ":")
        lang_row.addWidget(self.lang_label)
        self.lang_combo = QComboBox()
        self.lang_combo.addItems([
            i18n.t("russian"),
            i18n.t("english")
        ])
        lang_row.addWidget(self.lang_combo, stretch=1)
        ui_layout.addLayout(lang_row)

        layout.addWidget(self.ui_group)

        # === Обновление ===
        self.update_group = QGroupBox(i18n.t("update"))
        update_layout = QHBoxLayout(self.update_group)
        update_layout.setSpacing(12)

        self.interval_label = QLabel(i18n.t("interval") + ":")
        update_layout.addWidget(self.interval_label)

        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(5, 180)
        self.interval_spin.setSuffix(" " + i18n.t("minutes"))
        update_layout.addWidget(self.interval_spin)

        layout.addWidget(self.update_group)

        layout.addStretch()

        # === Кнопки ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.save_btn = QPushButton(i18n.t("save"))
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4FC3F7;
                color: #1a1a2e;
                border-radius: 12px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
                border: none;
            }
            QPushButton:hover {
                background-color: #29B6F6;
            }
        """)
        self.save_btn.clicked.connect(self._save)
        btn_layout.addWidget(self.save_btn)

        self.cancel_btn = QPushButton(i18n.t("cancel"))
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,12);
                color: white;
                border-radius: 12px;
                padding: 12px 24px;
                font-size: 14px;
                border: none;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,20);
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)

        layout.addLayout(btn_layout)

    def _load_settings(self):
        self.autostart_check.setChecked(AutoStartManager.is_enabled())
        self.notifications_check.setChecked(self.app.settings.get("notifications", True))
        self.interval_spin.setValue(self.app.settings.get("update_interval", 30))

        theme = self.app.settings.get("theme", "dark_blue")
        themes = ["dark_blue", "dark_green", "dark_orange"]
        if theme in themes:
            self.theme_combo.setCurrentIndex(themes.index(theme))

        lang = self.app.settings.get("language", "ru")
        self.lang_combo.setCurrentIndex(0 if lang == "ru" else 1)

    def _save(self):
        themes = ["dark_blue", "dark_green", "dark_orange"]
        theme = themes[self.theme_combo.currentIndex()]

        languages = ["ru", "en"]
        language = languages[self.lang_combo.currentIndex()]

        settings = AppSettings(
            city=self.app.settings.get("city", "Moscow"),
            lat=self.app.settings.get("lat", 55.7558),
            lon=self.app.settings.get("lon", 37.6173),
            auto_start=self.autostart_check.isChecked(),
            mini_mode=False,
            update_interval=self.interval_spin.value(),
            notifications=self.notifications_check.isChecked(),
            theme=theme,
            language=language,
        )

        self.settings_changed.emit(settings)
        self.accept()

    def retranslate(self):
        """Обновляет текст при смене языка."""
        self.setWindowTitle(i18n.t("settings"))
        self.title_label.setText(i18n.t("settings"))

        self.general_group.setTitle(i18n.t("general"))
        self.ui_group.setTitle(i18n.t("ui"))
        self.update_group.setTitle(i18n.t("update"))

        self.autostart_check.setText(i18n.t("auto_start"))
        self.notifications_check.setText(i18n.t("notifications"))

        self.theme_label.setText(i18n.t("theme") + ":")
        self.lang_label.setText(i18n.t("language") + ":")
        self.interval_label.setText(i18n.t("interval") + ":")

        self.interval_spin.setSuffix(" " + i18n.t("minutes"))

        self.save_btn.setText(i18n.t("save"))
        self.cancel_btn.setText(i18n.t("cancel"))

        current_theme = self.theme_combo.currentIndex()
        self.theme_combo.clear()
        self.theme_combo.addItems([
            i18n.t("dark_blue"),
            i18n.t("dark_green"),
            i18n.t("dark_orange")
        ])
        if current_theme >= 0:
            self.theme_combo.setCurrentIndex(current_theme)

        current_lang = self.lang_combo.currentIndex()
        self.lang_combo.clear()
        self.lang_combo.addItems([
            i18n.t("russian"),
            i18n.t("english")
        ])
        if current_lang >= 0:
            self.lang_combo.setCurrentIndex(current_lang)
