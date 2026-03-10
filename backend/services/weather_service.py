"""
Weather Service - Integrates OpenWeather API with Agricultural Insights
Provides real-time weather data and farming recommendations
"""

import requests
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from collections import defaultdict
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# API Configuration - Load from environment variables
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"

# Thresholds for agricultural insights (tuned for India)
TEMP_HIGH = 30.0          # °C
TEMP_VERY_HIGH = 35.0     # °C
HUMIDITY_FUNGAL = 70      # %
WIND_SPRAY_LIMIT = 5.0    # m/s
RAIN_THRESHOLD_MM = 2.0   # mm
RAIN_PROB_THRESHOLD = 40  # %


class WeatherService:
	"""Provides weather data and agricultural insights"""
	
	def __init__(self):
		self.api_key = OPENWEATHER_API_KEY
		self.base_url = OPENWEATHER_BASE_URL
		logger.info("WeatherService initialized")
	
	def get_forecast(self, lat: float, lon: float, crop: Optional[str] = None) -> Dict[str, Any]:
		"""
		Get 5-day weather forecast and agricultural insights
		
		Args:
			lat: Latitude
			lon: Longitude
			crop: Optional crop name for crop-specific insights
			
		Returns:
			Dict with weather data and advisory flags
		"""
		try:
			# Fetch 5-day forecast from OpenWeather
			url = f"{self.base_url}/forecast?lat={lat}&lon={lon}&appid={self.api_key}&units=metric"
			response = requests.get(url, timeout=10)
			response.raise_for_status()
			data = response.json()
			
			# Process forecast data
			slots = []
			for item in data.get('list', []):
				slots.append({
					'dt_txt': item['dt_txt'],
					'temp': item['main']['temp'],
					'humidity': item['main']['humidity'],
					'wind_speed': item['wind']['speed'],
					'rain': item.get('rain', {}).get('3h', 0.0),
					'pop': int(item.get('pop', 0) * 100),  # Convert to percentage
					'icon': item['weather'][0]['icon'],
					'description': item['weather'][0]['main'],
				})
			
			# Aggregate into daily forecast
			aggregated = self._aggregate_forecast(slots)
			
			# Generate advisory flags
			flags = self._generate_insight_flags(aggregated, crop)
			
			return {
				'status': 'success',
				'location': data.get('city', {}),
				'forecast': aggregated,
				'flags': flags,
				'timestamp': datetime.now().isoformat(),
			}
			
		except requests.exceptions.RequestException as e:
			logger.error(f"Weather API error: {e}")
			return {
				'status': 'error',
				'message': f"Failed to fetch weather: {str(e)}",
				'timestamp': datetime.now().isoformat(),
			}
	
	def get_current_weather(self, lat: float, lon: float) -> Dict[str, Any]:
		"""Get current weather"""
		try:
			url = f"{self.base_url}/weather?lat={lat}&lon={lon}&appid={self.api_key}&units=metric"
			response = requests.get(url, timeout=10)
			response.raise_for_status()
			data = response.json()
			
			return {
				'status': 'success',
				'temp': data['main']['temp'],
				'humidity': data['main']['humidity'],
				'wind_speed': data['wind']['speed'],
				'description': data['weather'][0]['main'],
				'icon': data['weather'][0]['icon'],
				'timestamp': datetime.now().isoformat(),
			}
		except requests.exceptions.RequestException as e:
			logger.error(f"Current weather API error: {e}")
			return {'status': 'error', 'message': str(e)}
	
	def _aggregate_forecast(self, slots: List[Dict]) -> Dict[str, Any]:
		"""Aggregate 3-hourly slots into daily metrics"""
		daily: Dict[str, List[Dict]] = defaultdict(list)
		
		for s in slots:
			date = s["dt_txt"].split(" ")[0]
			daily[date].append(s)
		
		days = []
		for date, items in sorted(daily.items()):
			temps = [i["temp"] for i in items]
			humids = [i["humidity"] for i in items]
			winds = [i["wind_speed"] for i in items]
			rains = [i.get("rain", 0.0) for i in items]
			pops = [i.get("pop", 0) for i in items]
			mid = items[len(items) // 2]
			
			days.append({
				"date": date,
				"temp_min": round(min(temps), 1),
				"temp_max": round(max(temps), 1),
				"temp_avg": round(sum(temps) / len(temps), 1),
				"humidity_avg": round(sum(humids) / len(humids)),
				"humidity_max": round(max(humids)),
				"rain_total_mm": round(sum(rains), 2),
				"pop_max": max(pops),
				"wind_avg": round(sum(winds) / len(winds), 1),
				"wind_max": round(max(winds), 1),
				"icon": mid["icon"],
				"description": mid["description"],
			})
		
		all_temps = [d["temp_avg"] for d in days]
		all_humids = [d["humidity_avg"] for d in days]
		all_winds = [d["wind_avg"] for d in days]
		rainy_days = sum(1 for d in days if d["rain_total_mm"] >= RAIN_THRESHOLD_MM or d["pop_max"] >= RAIN_PROB_THRESHOLD)
		
		return {
			"days": days,
			"overall": {
				"rainy_days": rainy_days,
				"dry_days": len(days) - rainy_days,
				"temp_min": min(d["temp_min"] for d in days) if days else 0,
				"temp_max": max(d["temp_max"] for d in days) if days else 0,
				"temp_avg": round(sum(all_temps) / len(all_temps), 1) if all_temps else 0,
				"humidity_avg": round(sum(all_humids) / len(all_humids)) if all_humids else 0,
				"rain_total_mm": round(sum(d["rain_total_mm"] for d in days), 2),
				"pop_max": max(d["pop_max"] for d in days) if days else 0,
				"wind_avg": round(sum(all_winds) / len(all_winds), 1) if all_winds else 0,
				"wind_max": max(d["wind_max"] for d in days) if days else 0,
			},
		}
	
	def _generate_insight_flags(self, aggregated: Dict, crop: Optional[str] = None) -> List[Dict]:
		"""Generate agricultural advisory flags"""
		ov = aggregated["overall"]
		days = aggregated["days"]
		flags = []
		
		# Rain / spray window
		if ov["rainy_days"] == 0:
			flags.append({
				"level": "info",
				"icon": "☀️",
				"message": f"No rain expected for {len(days)} days",
				"action": "Safe window for spraying",
				"tag": "no_rain",
			})
		else:
			next_rain = next((d for d in days if d["rain_total_mm"] >= RAIN_THRESHOLD_MM or d["pop_max"] >= RAIN_PROB_THRESHOLD), None)
			if next_rain:
				flags.append({
					"level": "warning",
					"icon": "🌧️",
					"message": f"Rain expected on {next_rain['date']}",
					"action": "Avoid spraying before rain",
					"tag": "rain_expected",
				})
			if ov["dry_days"] >= 3:
				flags.append({
					"level": "info",
					"icon": "🌞",
					"message": f"{ov['dry_days']} dry days available",
					"action": "Good spray window",
					"tag": "spray_window",
				})
		
		# Temperature warnings
		if ov["temp_max"] >= TEMP_VERY_HIGH:
			flags.append({
				"level": "alert",
				"icon": "🔥",
				"message": f"Very high temp: {ov['temp_max']}°C",
				"action": "Irrigate early morning & evening",
				"tag": "heat_stress",
			})
		elif ov["temp_max"] >= TEMP_HIGH:
			flags.append({
				"level": "warning",
				"icon": "🌡️",
				"message": f"High temp: {ov['temp_max']}°C",
				"action": "Increase irrigation",
				"tag": "high_temp",
			})
		
		# Humidity & fungal disease
		if ov["humidity_avg"] >= HUMIDITY_FUNGAL:
			flags.append({
				"level": "warning",
				"icon": "🍄",
				"message": f"High humidity: {ov['humidity_avg']}%",
				"action": "Scout for fungal diseases",
				"tag": "high_humidity",
			})
		
		# Wind warnings
		if ov["wind_max"] >= WIND_SPRAY_LIMIT:
			flags.append({
				"level": "warning",
				"icon": "💨",
				"message": f"Wind too high: {ov['wind_max']} m/s",
				"action": "Avoid spraying",
				"tag": "high_wind",
			})
		
		return flags


# Global instance
weather_service = WeatherService()
