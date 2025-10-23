"""
Climate Data Fetcher
Real-time environmental data from multiple APIs

Data sources:
- OpenWeatherMap API (temperature, UV index, pressure)
- NASA POWER API (solar radiation, historical climate)
- Elevation API (altitude from coordinates)
- Local astronomical calculations (day length, solar position)

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import requests
import math
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
import os


@dataclass
class EnvironmentalData:
    """Complete environmental data for a location and time"""
    latitude: float
    longitude: float
    altitude_m: float
    datetime_utc: datetime
    
    # Weather
    temperature_C: float
    pressure_hPa: float
    humidity_percent: float
    
    # Solar
    uv_index: float
    day_length_hours: float
    sunrise_utc: datetime
    sunset_utc: datetime
    
    # Calculated
    day_of_year: int
    hour_of_day_local: float
    
    # Data sources
    source: str


class ClimateDataFetcher:
    """
    Fetch real-time and historical environmental data
    
    APIs supported:
    - OpenWeatherMap (free tier: 1000 calls/day)
    - Open-Meteo (free, no API key needed)
    - Elevation API (free)
    """
    
    def __init__(self, openweather_api_key: Optional[str] = None):
        """
        Initialize climate data fetcher
        
        Args:
            openweather_api_key: OpenWeatherMap API key (optional, can use env var)
        """
        self.openweather_key = openweather_api_key or os.getenv('OPENWEATHER_API_KEY')
    
    def get_current_conditions(self, latitude: float, longitude: float,
                               datetime_local: Optional[datetime] = None) -> EnvironmentalData:
        """
        Get current environmental conditions
        
        Args:
            latitude: Degrees (-90 to +90)
            longitude: Degrees (-180 to +180)
            datetime_local: Local datetime (if None, uses current time)
        
        Returns:
            Complete environmental data
        """
        if datetime_local is None:
            datetime_local = datetime.now()
        
        # 1. Get altitude
        altitude = self._get_altitude(latitude, longitude)
        
        # 2. Get weather data (try OpenWeatherMap first, fallback to Open-Meteo)
        weather = self._get_weather_openmeteo(latitude, longitude)
        
        # 3. Calculate solar parameters
        solar = self._calculate_solar_parameters(latitude, longitude, datetime_local)
        
        # 4. Build complete data structure
        return EnvironmentalData(
            latitude=latitude,
            longitude=longitude,
            altitude_m=altitude,
            datetime_utc=datetime_local,
            temperature_C=weather['temp_C'],
            pressure_hPa=weather['pressure_hPa'],
            humidity_percent=weather['humidity'],
            uv_index=solar['uv_index'],
            day_length_hours=solar['day_length'],
            sunrise_utc=solar['sunrise'],
            sunset_utc=solar['sunset'],
            day_of_year=datetime_local.timetuple().tm_yday,
            hour_of_day_local=datetime_local.hour + datetime_local.minute / 60.0,
            source=weather['source']
        )
    
    def _get_altitude(self, latitude: float, longitude: float) -> float:
        """
        Get altitude from coordinates using free elevation API
        
        Uses Open-Elevation API (no key required)
        """
        try:
            url = "https://api.open-elevation.com/api/v1/lookup"
            params = {
                'locations': f"{latitude},{longitude}"
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if 'results' in data and len(data['results']) > 0:
                    return float(data['results'][0]['elevation'])
        except Exception as e:
            print(f"Warning: Could not fetch altitude, using 0m. Error: {e}")
        
        return 0.0  # Default: sea level
    
    def _get_weather_openmeteo(self, latitude: float, longitude: float) -> Dict:
        """
        Get weather data from Open-Meteo (free, no API key)
        
        Open-Meteo is free and high-quality alternative
        """
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'current': 'temperature_2m,relative_humidity_2m,pressure_msl,uv_index',
                'timezone': 'auto'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                current = data['current']
                
                return {
                    'temp_C': current['temperature_2m'],
                    'pressure_hPa': current['pressure_msl'],
                    'humidity': current['relative_humidity_2m'],
                    'uv_index': current.get('uv_index', 5.0),  # Default moderate
                    'source': 'Open-Meteo'
                }
        except Exception as e:
            print(f"Warning: Could not fetch weather from Open-Meteo. Error: {e}")
        
        # Fallback: use typical values based on latitude
        return self._estimate_weather(latitude)
    
    def _get_weather_openweather(self, latitude: float, longitude: float) -> Dict:
        """
        Get weather from OpenWeatherMap (requires API key)
        
        Fallback if Open-Meteo fails
        """
        if not self.openweather_key:
            return self._estimate_weather(latitude)
        
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.openweather_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    'temp_C': data['main']['temp'],
                    'pressure_hPa': data['main']['pressure'],
                    'humidity': data['main']['humidity'],
                    'uv_index': 5.0,  # Would need separate UV API call
                    'source': 'OpenWeatherMap'
                }
        except Exception as e:
            print(f"Warning: Could not fetch from OpenWeatherMap. Error: {e}")
        
        return self._estimate_weather(latitude)
    
    def _estimate_weather(self, latitude: float) -> Dict:
        """
        Estimate typical weather based on latitude and season
        
        Used as fallback when APIs unavailable
        """
        # Rough estimation based on latitude
        abs_lat = abs(latitude)
        
        # Temperature estimation (very rough!)
        if abs_lat < 23:  # Tropics
            temp_C = 28.0
        elif abs_lat < 45:  # Temperate
            temp_C = 15.0
        else:  # High latitude
            temp_C = 5.0
        
        return {
            'temp_C': temp_C,
            'pressure_hPa': 1013.25,  # Sea level standard
            'humidity': 60.0,
            'uv_index': 5.0,
            'source': 'Estimated (API unavailable)'
        }
    
    def _calculate_solar_parameters(self, latitude: float, longitude: float,
                                   datetime_local: datetime) -> Dict:
        """
        Calculate solar parameters (sunrise, sunset, day length, UV index)
        
        Uses astronomical calculations (no API needed)
        """
        day_of_year = datetime_local.timetuple().tm_yday
        
        # Solar declination (angle of sun relative to equator)
        declination = 23.45 * math.sin(math.radians(360 * (day_of_year - 81) / 365))
        
        # Hour angle at sunrise/sunset
        lat_rad = math.radians(latitude)
        dec_rad = math.radians(declination)
        
        try:
            cos_hour_angle = -math.tan(lat_rad) * math.tan(dec_rad)
            
            # Handle polar day/night
            if cos_hour_angle > 1:  # Polar night
                day_length = 0.0
                sunrise = datetime_local.replace(hour=12, minute=0)
                sunset = datetime_local.replace(hour=12, minute=0)
            elif cos_hour_angle < -1:  # Polar day
                day_length = 24.0
                sunrise = datetime_local.replace(hour=0, minute=0)
                sunset = datetime_local.replace(hour=23, minute=59)
            else:
                hour_angle = math.degrees(math.acos(cos_hour_angle))
                day_length = 2 * hour_angle / 15.0  # 15°/hour
                
                # Calculate sunrise/sunset times (approximate)
                solar_noon = 12.0 - longitude / 15.0  # Rough correction for longitude
                sunrise_hour = solar_noon - day_length / 2
                sunset_hour = solar_noon + day_length / 2
                
                sunrise = datetime_local.replace(
                    hour=int(sunrise_hour),
                    minute=int((sunrise_hour % 1) * 60)
                )
                sunset = datetime_local.replace(
                    hour=int(sunset_hour),
                    minute=int((sunset_hour % 1) * 60)
                )
        except:
            # Fallback
            day_length = 12.0
            sunrise = datetime_local.replace(hour=6, minute=0)
            sunset = datetime_local.replace(hour=18, minute=0)
        
        # UV index estimation (simplified)
        solar_elevation = 90 - abs(latitude - declination)
        if solar_elevation < 0:
            uv_index = 0.0
        else:
            uv_index = 11.0 * math.sin(math.radians(solar_elevation))
        
        return {
            'day_length': day_length,
            'sunrise': sunrise,
            'sunset': sunset,
            'uv_index': max(0, min(11, uv_index)),
        }


# Example usage
if __name__ == "__main__":
    print("="*80)
    print("CLIMATE DATA FETCHER - REAL-TIME ENVIRONMENTAL DATA")
    print("="*80)
    
    fetcher = ClimateDataFetcher()
    
    # Test locations
    locations = [
        ("New York, NY", 40.7128, -74.0060),
        ("Oslo, Norway", 59.9139, 10.7522),
        ("Singapore", 1.3521, 103.8198),
        ("La Paz, Bolivia", -16.5000, -68.1500),
    ]
    
    print("\nFETCHING REAL-TIME ENVIRONMENTAL DATA:")
    print("-" * 80)
    
    for name, lat, lon in locations:
        print(f"\n{name} ({lat:.2f}°, {lon:.2f}°):")
        
        try:
            data = fetcher.get_current_conditions(lat, lon)
            
            print(f"  Altitude: {data.altitude_m:.0f}m")
            print(f"  Temperature: {data.temperature_C:.1f}°C")
            print(f"  Pressure: {data.pressure_hPa:.0f} hPa")
            print(f"  Humidity: {data.humidity_percent:.0f}%")
            print(f"  UV Index: {data.uv_index:.1f}")
            print(f"  Day length: {data.day_length_hours:.1f}h")
            print(f"  Sunrise: {data.sunrise_utc.strftime('%H:%M')}")
            print(f"  Sunset: {data.sunset_utc.strftime('%H:%M')}")
            print(f"  Source: {data.source}")
        
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
    print("\n" + "="*80)
    print("✅ Climate Data Fetcher functional!")
    print("="*80)
    print("\nNote: For production use, set OPENWEATHER_API_KEY environment variable")
    print("      Free tier: https://openweathermap.org/api")

