"""
Определение местоположения.
По IP (приблизительно) или GPS (если доступен).
"""

from typing import Optional
import httpx


class GeoLocator:
    """Определяет город пользователя."""
    
    def get_location(self) -> Optional[dict]:
        """Возвращает примерное местоположение по IP."""
        try:
            with httpx.Client(timeout=5.0) as client:
                response = client.get(
                    "http://ip-api.com/json/?fields=status,city,lat,lon,country,regionName"
                )
                data = response.json()
                
                if data["status"] == "success":
                    return {
                        "name": data["city"],
                        "lat": data["lat"],
                        "lon": data["lon"],
                        "country": data["country"],
                        "region": data.get("regionName", "")
                    }
        except Exception:
            pass
        
        return None
    
    def get_gps_location(self) -> Optional[dict]:
        """
        GPS-локация (требует разрешения браузера/системы).
        Для десктопа используем Windows Location API или ручной ввод.
        """
        # На десктопе GPS обычно недоступен без дополнительных библиотек
        # Можно использовать geopy + Nominatim для обратной геокодировки
        return None