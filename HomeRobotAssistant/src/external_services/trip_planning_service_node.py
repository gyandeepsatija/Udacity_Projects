#!/usr/bin/env python3
"""
Trip Planning Service Node
Provides route planning and trip recommendations.
Integrates with Google Maps API for directions.
"""

import rospy
from std_msgs.msg import String
import requests
import json
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class TripPlanningService:
    def __init__(self, api_key=None):
        """Initialize trip planning service"""
        rospy.init_node('trip_planning_service', anonymous=False)

        self.api_key = api_key or rospy.get_param(
            '/robot/maps_api_key',
            'YOUR_GOOGLE_MAPS_API_KEY'
        )

        # Supported transit modes
        self.modes = ['driving', 'walking', 'bicycling', 'transit']

        # Subscribe to trip planning requests
        rospy.Subscriber('robot/trip_request', String, self.on_trip_request)

        # Publish trip responses
        self.trip_pub = rospy.Publisher(
            'robot/voice_response',
            String,
            queue_size=10
        )

        rospy.loginfo("Trip Planning Service initialized")

    def plan_trip(self, destination, mode='driving'):
        """
        Plan a trip to destination using specified mode.
        Returns route information, duration, and distance.
        """
        try:
            # In production: make actual API call to Google Maps Directions API
            # This is a mock implementation for demonstration
            return self._generate_mock_trip(destination, mode)

        except Exception as e:
            rospy.logerr(f"Error planning trip: {e}")
            return None

    def _generate_mock_trip(self, destination, mode='driving'):
        """
        Generate mock trip data for demonstration.
        Replace with actual Google Maps API calls in production.
        """
        # Mock travel times based on mode
        travel_times = {
            'driving': 30,
            'walking': 45,
            'bicycling': 20,
            'transit': 35
        }

        distance_km = 8.5
        duration_min = travel_times.get(mode, 30)
        arrival_time = (datetime.now() + timedelta(minutes=duration_min)).strftime('%H:%M')

        return {
            'destination': destination,
            'mode': mode,
            'distance': f"{distance_km} km",
            'duration': f"{duration_min} min",
            'departure_time': datetime.now().strftime('%H:%M'),
            'arrival_time': arrival_time,
            'route': [
                'Start heading north on Main Street',
                'Turn right on 5th Avenue',
                'Continue for 3 km',
                'Turn left on Park Street',
                'Destination on the right'
            ],
            'stops': [
                {'name': 'Gas Station', 'distance': '2 km'},
                {'name': 'Coffee Shop', 'distance': '5 km'}
            ],
            'weather_advisory': 'Clear skies, good travel conditions'
        }

    def get_trip_recommendations(self, destination, preferences=None):
        """Get personalized trip recommendations based on preferences"""
        if not preferences:
            preferences = {}

        recommendations = {
            'best_mode': preferences.get('preferred_mode', 'driving'),
            'alternatives': [
                {'mode': 'driving', 'duration': '30 min', 'cost': 'fuel'},
                {'mode': 'transit', 'duration': '35 min', 'cost': '$5'},
                {'mode': 'cycling', 'duration': '45 min', 'cost': 'free'}
            ],
            'tips': [
                'Traffic is light at this time',
                'Consider taking transit to avoid parking hassles',
                'Weather is good for outdoor activities'
            ]
        }
        return recommendations

    def format_trip_response(self, trip_data):
        """Format trip plan into a readable response"""
        if not trip_data:
            return "Sorry, I couldn't plan the trip."

        try:
            destination = trip_data.get('destination', 'destination')
            mode = trip_data.get('mode', 'driving')
            distance = trip_data.get('distance', 'unknown distance')
            duration = trip_data.get('duration', 'unknown duration')
            departure = trip_data.get('departure_time', 'now')
            arrival = trip_data.get('arrival_time', 'unknown')
            weather = trip_data.get('weather_advisory', '')

            response = f"Trip to {destination} ({mode}):\n"
            response += f"Distance: {distance}, Duration: {duration}\n"
            response += f"Departing at {departure}, arriving at {arrival}\n"

            if weather:
                response += f"Weather: {weather}\n"

            # Add first few route steps
            route = trip_data.get('route', [])
            if route:
                response += "Route overview:\n"
                for step in route[:3]:
                    response += f"- {step}\n"

            # Add stops if any
            stops = trip_data.get('stops', [])
            if stops:
                response += "Nearby stops:\n"
                for stop in stops[:2]:
                    response += f"- {stop['name']} ({stop['distance']})\n"

            return response

        except Exception as e:
            rospy.logerr(f"Error formatting trip response: {e}")
            return "Error formatting trip information"

    def on_trip_request(self, msg):
        """Callback for trip planning requests"""
        try:
            data = json.loads(msg.data)
            destination = data.get('destination', 'unknown')
            mode = data.get('mode', 'driving')

            rospy.loginfo(f"Trip request to {destination} ({mode})")

            # Plan trip
            trip_data = self.plan_trip(destination, mode)

            # Check for recommendations
            if trip_data:
                recommendations = self.get_trip_recommendations(destination)
                trip_data['recommendations'] = recommendations

            # Format response
            response = self.format_trip_response(trip_data)

            # Publish response
            self.trip_pub.publish(String(data=response))

        except json.JSONDecodeError:
            rospy.logwarn("Invalid JSON in trip request")
            self.trip_pub.publish(String(data="Invalid trip request format"))
        except Exception as e:
            rospy.logerr(f"Error handling trip request: {e}")
            self.trip_pub.publish(String(data="Error planning trip"))

def main():
    service = TripPlanningService()
    rospy.loginfo("Trip Planning Service running")
    rospy.spin()

if __name__ == '__main__':
    main()
