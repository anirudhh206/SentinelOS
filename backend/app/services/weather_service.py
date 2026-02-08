"""
Weather Service - Fetch data from external weather APIs.
"""
from typing import Optional, Dict, Any
from datetime import datetime

import httpx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class WeatherService:
    """Service for fetching weather data from external APIs."""
    
    BASE_URL_OPENWEATHER = "https://api.openweathermap.org/data/2.5"
    
    def __init__(self):
        """Initialize weather service."""
        self.api_key = settings.OPENWEATHER_API_KEY
        self.timeout = httpx.Timeout(10.0)
    
    async def get_current_weather(
        self,
        latitude: float,
        longitude: float
    ) -> Optional[Dict[str, Any]]:
        """
        Get current weather for location.
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            
        Returns:
            Weather data dict or None if unavailable
        """
        if not self.api_key:
            logger.warning("openweather_api_key_not_configured")
            return self._get_mock_weather_data()
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.BASE_URL_OPENWEATHER}/weather",
                    params={
                        "lat": latitude,
                        "lon": longitude,
                        "appid": self.api_key,
                        "units": "metric"
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                logger.info(
                    "weather_data_fetched",
                    latitude=latitude,
                    longitude=longitude,
                    temp=data.get("main", {}).get("temp")
                )
                
                return self._normalize_weather_data(data)
                
        except httpx.HTTPError as e:
            logger.error("weather_fetch_failed", error=str(e))
            return self._get_mock_weather_data()
    
    async def get_forecast(
        self,
        latitude: float,
        longitude: float,
        days: int = 5
    ) -> Optional[Dict[str, Any]]:
        """
        Get weather forecast for location.
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            days: Number of days (max 5 for free tier)
            
        Returns:
            Forecast data dict or None if unavailable
        """
        if not self.api_key:
            logger.warning("openweather_api_key_not_configured")
            return None
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.BASE_URL_OPENWEATHER}/forecast",
                    params={
                        "lat": latitude,
                        "lon": longitude,
                        "appid": self.api_key,
                        "units": "metric",
                        "cnt": days * 8  # 3-hour intervals
                    }
                )
                response.raise_for_status()
                return response.json()
                
        except httpx.HTTPError as e:
            logger.error("forecast_fetch_failed", error=str(e))
            return None
    
    def _normalize_weather_data(self, raw_data: dict) -> Dict[str, Any]:
        """Normalize OpenWeather API response to our format."""
        return {
            "temperature": raw_data.get("main", {}).get("temp"),
            "feels_like": raw_data.get("main", {}).get("feels_like"),
            "humidity": raw_data.get("main", {}).get("humidity"),
            "pressure": raw_data.get("main", {}).get("pressure"),
            "wind_speed": raw_data.get("wind", {}).get("speed"),
            "rainfall_1h": raw_data.get("rain", {}).get("1h", 0),
            "rainfall_3h": raw_data.get("rain", {}).get("3h", 0),
            "description": raw_data.get("weather", [{}])[0].get("description"),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _get_mock_weather_data(self) -> Dict[str, Any]:
        """Return mock weather data for testing without API key."""
        return {
            "temperature": 28.5,
            "feels_like": 32.0,
            "humidity": 75,
            "pressure": 1010,
            "wind_speed": 5.2,
            "rainfall_1h": 0,
            "rainfall_3h": 0,
            "description": "partly cloudy",
            "timestamp": datetime.utcnow().isoformat(),
            "_mock": True
        }


# Singleton instance
weather_service = WeatherService()


__all__ = ["WeatherService", "weather_service"]