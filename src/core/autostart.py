"""
Автозагрузка Windows через реестр.
"""

import sys
from pathlib import Path
import winreg


class AutoStartManager:
    """Управляет автозагрузкой в Windows."""
    
    REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_NAME = "WeatherApp"
    
    @classmethod
    def is_enabled(cls) -> bool:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH, 0, winreg.KEY_READ) as key:
                winreg.QueryValueEx(key, cls.APP_NAME)
                return True
        except FileNotFoundError:
            return False
    
    @classmethod
    def enable(cls):
        exe_path = sys.executable
        if exe_path.endswith("python.exe"):
            exe_path = exe_path.replace("python.exe", "pythonw.exe")
        
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH, 0, winreg.KEY_WRITE) as key:
            winreg.SetValueEx(key, cls.APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}"')
    
    @classmethod
    def disable(cls):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH, 0, winreg.KEY_WRITE) as key:
                winreg.DeleteValue(key, cls.APP_NAME)
        except FileNotFoundError:
            pass