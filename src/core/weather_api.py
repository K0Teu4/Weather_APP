"""
Работа с погодными API.
С почасовым прогнозом и улучшенным парсингом.
"""

from typing import Optional, List, Tuple, Dict
from datetime import datetime, timedelta
import traceback

import httpx

from src.core.config import GEO_API_URL
from src.models.weather import Weather, Forecast, HourlyForecast
from src.models.location import Location


class WeatherAPI:
    """Клиент для погодных API."""
    
    WEATHER_CODES = {
        0: ("Ясно", "clear", "☀️"),
        1: ("Преим. ясно", "mostly_clear", "🌤️"),
        2: ("Перем. облачность", "partly_cloudy", "⛅"),
        3: ("Пасмурно", "cloudy", "☁️"),
        45: ("Туман", "fog", "🌫️"),
        48: ("Изморозь", "fog", "🌫️"),
        51: ("Морось", "drizzle", "🌦️"),
        53: ("Морось", "drizzle", "🌦️"),
        55: ("Морось", "drizzle", "🌦️"),
        61: ("Дождь", "rain", "🌧️"),
        63: ("Дождь", "rain", "🌧️"),
        65: ("Дождь", "rain", "🌧️"),
        71: ("Снег", "snow", "🌨️"),
        73: ("Снег", "snow", "🌨️"),
        75: ("Снег", "snow", "🌨️"),
        77: ("Снег", "snow", "🌨️"),
        80: ("Ливень", "rain", "🌧️"),
        81: ("Ливень", "rain", "🌧️"),
        82: ("Ливень", "rain", "🌧️"),
        85: ("Снегопад", "snow", "🌨️"),
        86: ("Снегопад", "snow", "🌨️"),
        95: ("Гроза", "thunderstorm", "⛈️"),
        96: ("Гроза", "thunderstorm", "⛈️"),
        99: ("Гроза", "thunderstorm", "⛈️"),
    }
    
    def __init__(self):
        self.client = httpx.Client(
            timeout=10.0,
            follow_redirects=True,
            verify=False,
            http2=False
        )
    
    def search_city(self, query: str) -> List[Location]:
        """Ищет город по названию."""
        try:
            response = self.client.get(
                GEO_API_URL,
                params={"name": query, "count": 10, "language": "ru"},
                timeout=8.0
            )
            data = response.json()
            
            locations = []
            for result in data.get("results", []):
                parts = [result["name"]]
                
                admin1 = result.get("admin1", "")
                if admin1 and admin1 not in parts:
                    parts.append(admin1)
                
                country = result.get("country", "")
                if country and country not in parts:
                    parts.append(country)
                
                full_name = ", ".join(parts)
                
                locations.append(Location(
                    name=full_name,
                    lat=result["latitude"],
                    lon=result["longitude"],
                    country=country,
                    is_default=False
                ))
            return locations
        except Exception as e:
            print(f"[API] Ошибка поиска: {e}")
            return []
    
    def get_weather(self, lat: float, lon: float) -> Tuple[Optional[Weather], Optional[List[Forecast]], Optional[List[HourlyForecast]]]:
        """Получает текущую погоду, прогноз и почасовой прогноз."""
        result = self._get_open_meteo(lat, lon)
        if result[0] is not None:
            return result
        
        result = self._get_yr_no(lat, lon)
        if result[0] is not None:
            return result
        
        return self._get_dummy_data()
    
    def _get_open_meteo(self, lat: float, lon: float):
        try:
            response = self.client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat, "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min",
                    "hourly": "temperature_2m,weather_code",
                    "timezone": "auto",
                    "forecast_days": 7,
                },
                timeout=8.0
            )
            if response.status_code != 200:
                return None, None, None
            
            data = response.json()
            current = data["current"]
            code = current["weather_code"]
            desc, _, emoji = self.WEATHER_CODES.get(code, ("Неизвестно", "unknown", "❓"))
            
            weather = Weather(
                temperature=round(current["temperature_2m"], 1),
                feels_like=round(current["apparent_temperature"], 1),
                humidity=current["relative_humidity_2m"],
                wind_speed=round(current["wind_speed_10m"], 1),
                weather_code=code,
                description=desc,
                emoji=emoji
            )
            
            # Прогноз на дни
            daily = data["daily"]
            forecasts = []
            for i in range(len(daily["time"])):
                code = daily["weather_code"][i]
                desc, _, emoji = self.WEATHER_CODES.get(code, ("Неизвестно", "unknown", "❓"))
                forecasts.append(Forecast(
                    date=daily["time"][i],
                    max_temp=round(daily["temperature_2m_max"][i], 1),
                    min_temp=round(daily["temperature_2m_min"][i], 1),
                    weather_code=code,
                    description=desc,
                    emoji=emoji
                ))
            
            # Почасовой прогноз (ближайшие 24 часа)
            hourly = data.get("hourly", {})
            hourly_forecasts = []
            if hourly:
                times = hourly.get("time", [])
                temps = hourly.get("temperature_2m", [])
                codes = hourly.get("weather_code", [])
                
                for i in range(min(24, len(times))):
                    code = codes[i] if i < len(codes) else 0
                    desc, _, emoji = self.WEATHER_CODES.get(code, ("Неизвестно", "unknown", "❓"))
                    hourly_forecasts.append(HourlyForecast(
                        time=times[i][11:16],  # HH:MM
                        temperature=round(temps[i], 1) if i < len(temps) else 0,
                        weather_code=code,
                        description=desc,
                        emoji=emoji
                    ))
            
            return weather, forecasts, hourly_forecasts
            
        except Exception as e:
            print(f"[API] Open-Meteo ошибка: {e}")
            return None, None, None
    
    def _get_yr_no(self, lat: float, lon: float):
        """yr.no API."""
        try:
            response = self.client.get(
                "https://api.met.no/weatherapi/locationforecast/2.0/compact",
                params={"lat": lat, "lon": lon},
                headers={"User-Agent": "WeatherApp/1.0"},
                timeout=8.0
            )
            if response.status_code != 200:
                return None, None, None
            
            data = response.json()
            timeseries = data["properties"]["timeseries"]
            
            if not timeseries:
                return None, None, None
            
            # Текущая погода
            now = timeseries[0]["data"]["instant"]["details"]
            weather = Weather(
                temperature=round(now.get("air_temperature", 0), 1),
                feels_like=round(now.get("air_temperature", 0), 1),
                humidity=int(now.get("relative_humidity", 0)),
                wind_speed=round(now.get("wind_speed", 0), 1),
                weather_code=1,
                description="Ясно",
                emoji="☀️"
            )
            
            # Группируем по дням
            daily_data = {}
            for entry in timeseries:
                date = entry["time"][:10]
                hour = int(entry["time"][11:13])
                temp = entry["data"]["instant"]["details"].get("air_temperature", 0)
                
                if date not in daily_data:
                    daily_data[date] = {"temps": [], "hours": {}}
                daily_data[date]["temps"].append(temp)
                daily_data[date]["hours"][hour] = temp
            
            # Прогноз на дни
            forecasts = []
            for date in sorted(daily_data.keys())[:7]:
                temps = daily_data[date]["temps"]
                forecasts.append(Forecast(
                    date=date,
                    max_temp=round(max(temps), 1),
                    min_temp=round(min(temps), 1),
                    weather_code=1,
                    description="Ясно",
                    emoji="☀️"
                ))
            
            # Почасовой прогноз (следующие 24 часа от текущего времени)
            hourly_forecasts = []
            current_hour = datetime.now().hour
            today = datetime.now().strftime("%Y-%m-%d")
            tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            
            for h in range(current_hour, current_hour + 24):
                actual_hour = h % 24
                date = today if h < 24 else tomorrow
                
                if date in daily_data and actual_hour in daily_data[date]["hours"]:
                    temp = daily_data[date]["hours"][actual_hour]
                    hourly_forecasts.append(HourlyForecast(
                        time=f"{actual_hour:02d}:00",
                        temperature=round(temp, 1),
                        weather_code=1,
                        description="Ясно",
                        emoji="☀️"
                    ))
            
            return weather, forecasts, hourly_forecasts
            
        except Exception as e:
            print(f"[API] yr.no ошибка: {e}")
            return None, None, None
    
    def _get_dummy_data(self):
        """Тестовые данные."""
        weather = Weather(
            temperature=20.0, feels_like=18.0,
            humidity=50, wind_speed=3.0,
            weather_code=1, description="Ясно (оффлайн)",
            emoji="☀️"
        )
        
        forecasts = []
        today = datetime.now()
        for i in range(7):
            date = (today + timedelta(days=i)).strftime("%Y-%m-%d")
            forecasts.append(Forecast(
                date=date, max_temp=22-i, min_temp=12-i,
                weather_code=1, description="Ясно", emoji="☀️"
            ))
        
        hourly = []
        for h in range(24):
            hourly.append(HourlyForecast(
                time=f"{h:02d}:00",
                temperature=20 + (h % 10) - 5,
                weather_code=1,
                description="Ясно",
                emoji="☀️"
            ))
        
        return weather, forecasts, hourly
    
    def close(self):
        self.client.close()