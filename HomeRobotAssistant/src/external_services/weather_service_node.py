#!/usr/bin/env python3
"""
Weather Service Node
Provides weather information via OpenWeatherMap API.
Caches weather data locally for performance.
"""

import rospy
from std_msgs.msg import String
import requests
import json
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class WeatherService:
    def __init__(self, api_key=None, latitude=40.7128, longitude=-74.0060):
        """
        Initialize weather service
        Default location: New York City
        """
        rospy.init_node('weather_service', anonymous=False)

        # Get API key from ROS param or default (requires free OpenWeatherMap account)
        self.api_key = api_key or rospy.get_param(
            '/robot/weather_api_key',
            'YOUR_OPENWEATHERMAP_API_KEY'
        )

        self.latitude = latitude
        self.longitude = longitude

        # Cache weather data
        self.cached_weather = None
        self.cache_time = None
        self.cache_duration = 30 * 60  # 30 minutes in seconds

        self.base_url = "https://api.openweathermap.org/data/2.5/weather"

        # Subscribe to weather requests
        rospy.Subscriber('robot/weather_request', String, self.on_weather_request)

        # Publish weather responses
        self.weather_pub = rospy.Publisher(
            'robot/voice_response',
            String,
            queue_size=10
        )

        rospy.loginfo("Weather Service initialized")

    def _is_cache_valid(self):
        """Check if cached weather data is still valid"""
        if not self.cached_weather or not self.cache_time:
            return False

        elapsed = (datetime.now() - self.cache_time).total_seconds()
        return elapsed < self.cache_duration

    def _fetch_weather_api(self):
        """Fetch weather data from OpenWeatherMap API"""
        try:
            params = {
                'lat': self.latitude,
                'lon': self.longitude,
                'appid': self.api_key,
                'units': 'metric'  # Use Celsius
            }

            response = requests.get(self.base_url, params=params, timeout=5)
            response.raise_for_status()

            data = response.json()
            self.cached_weather = data
            self.cache_time = datetime.now()

            rospy.loginfo(f"Weather data fetched for ({self.latitude}, {self.longitude})")
            return data

        except requests.exceptions.RequestException as e:
            rospy.logerr(f"Error fetching weather: {e}")
            return None
        except Exception as e:
            rospy.logerr(f"Unexpected error: {e}")
            return None

    def get_weather(self):
        """Get current weather (from cache or API)"""
        # Use cache if valid
        if self._is_cache_valid() and self.cached_weather:
            return self.cached_weather

        # Fetch fresh data
        return self._fetch_weather_api()

    def format_weather_response(self, weather_data):
        """Format weather data into a readable response"""
        if not weather_data:
            return "Sorry, I couldn't fetch the weather information."

        try:
            city = weather_data.get('name', 'Unknown location')
            main = weather_data.get('main', {})
            weather = weather_data.get('weather', [{}])[0]

            temp = main.get('temp', 'N/A')
            feels_like = main.get('feels_like', 'N/A')
            humidity = main.get('humidity', 'N/A')
            description = weather.get('description', 'Unknown')

            response = f"Weather in {city}: {description.title()}, "
            response += f"{temp}°C (feels like {feels_like}°C), "
            response += f"humidity {humidity}%"

            return response

        except Exception as e:
            rospy.logerr(f"Error formatting weather response: {e}")
            return "Error formatting weather information"

    def on_weather_request(self, msg):
        """Callback for weather requests"""
        try:
            rospy.loginfo("Weather request received")

            # Fetch weather
            weather_data = self.get_weather()

            # Format response
            response = self.format_weather_response(weather_data)

            # Publish response
            self.weather_pub.publish(String(data=response))

        except Exception as e:
            rospy.logerr(f"Error handling weather request: {e}")
            self.weather_pub.publish(
                String(data="Error retrieving weather information")
            )

def main():
    # Initialize with default NYC location
    # In production, get location from robot's GPS or user preferences
    service = WeatherService(
        latitude=40.7128,  # NYC latitude
        longitude=-74.0060  # NYC longitude
    )

    rospy.loginfo("Weather Service running")
    rospy.spin()

if __name__ == '__main__':
    main()
