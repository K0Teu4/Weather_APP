"""
Управление цветовыми темами приложения.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional

from PySide6.QtCore import QObject, Signal


class ThemeManager(QObject):
    """Менеджер тем оформления."""

    theme_changed = Signal(str)

    BUILT_IN_THEMES = {
        "dark_blue": {
            "name": "🌙 Тёмно-синяя",
            "background": {
                "start": "#1a1a2e",
                "middle": "#222240",
                "end": "#1a1a2e"
            },
            "accent": "#4FC3F7",
            "text": "#ffffff"
        },
        "dark_green": {
            "name": "🌿 Тёмно-зелёная",
            "background": {
                "start": "#1a2e1a",
                "middle": "#224022",
                "end": "#1a2e1a"
            },
            "accent": "#66BB6A",
            "text": "#ffffff"
        },
        "dark_orange": {
            "name": "🍊 Тёмно-оранжевая",
            "background": {
                "start": "#2e1a0a",
                "middle": "#402a12",
                "end": "#2e1a0a"
            },
            "accent": "#FFA726",
            "text": "#ffffff"
        }
    }

    def __init__(self):
        super().__init__()
        self.themes_dir = Path(__file__).parent.parent.parent / "themes"
        self._current = "dark_blue"
        self._themes = {}
        self._load_all()

    def _load_all(self):
        self._themes = dict(self.BUILT_IN_THEMES)

        if self.themes_dir.exists():
            for file in self.themes_dir.glob("*.json"):
                try:
                    with open(file, 'r', encoding='utf-8') as f:
                        self._themes[file.stem] = json.load(f)
                except Exception:
                    pass

    def get_theme(self, name: Optional[str] = None) -> Dict[str, Any]:
        name = name or self._current
        return self._themes.get(name, self._themes.get("dark_blue", self.BUILT_IN_THEMES["dark_blue"]))

    def list_themes(self) -> list:
        return [
            {"id": k, "name": v.get("name", k)}
            for k, v in self._themes.items()
        ]

    def set_theme(self, name: str):
        if name in self._themes:
            self._current = name
            self.theme_changed.emit(name)

    def apply_to_widget(self, widget, theme_name: Optional[str] = None):
        theme = self.get_theme(theme_name)
        bg = theme.get("background", {})
        accent = theme.get("accent", "#4FC3F7")

        qss = f"""
            QWidget {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 {bg.get('start', '#1a1a2e')},
                    stop: 0.5 {bg.get('middle', '#222240')},
                    stop: 1 {bg.get('end', '#1a1a2e')}
                );
            }}
            QTabBar::tab:selected {{
                background: {accent}40;
            }}
            QProgressBar::chunk {{
                background-color: {accent};
            }}
        """
        widget.setStyleSheet(qss)

    @property
    def current(self) -> str:
        return self._current
