#!/usr/bin/env python3
"""
Transit Service Node
Provides public transit information (bus, train schedules).
Integrates with public transit APIs (OpenTripPlanner, GTFS, etc).
"""

import rospy
from std_msgs.msg import String
import requests
import json
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class TransitService:
    def __init__(self, api_key=None):
        """
        Initialize transit service
        Can integrate with Google Maps, OpenTripPlanner, or regional transit APIs
        """
        rospy.init_node('transit_service', anonymous=False)

        self.api_key = api_key or rospy.get_param(
            '/robot/transit_api_key',
            'YOUR_TRANSIT_API_KEY'
        )

        # Service providers configuration
        self.service_type = rospy.get_param(
            '/robot/transit_service',
            'google_maps'
        )

        # Cache transit data
        self.cached_transit = {}
        self.cache_time = {}

        # Subscribe to transit requests
        rospy.Subscriber('robot/transit_request', String, self.on_transit_request)

        # Publish transit responses
        self.transit_pub = rospy.Publisher(
            'robot/voice_response',
            String,
            queue_size=10
        )

        rospy.loginfo(f"Transit Service initialized (using {self.service_type})")

    def get_next_transit(self, origin, destination):
        """Get next transit option between two locations"""
        try:
            if self.service_type == 'google_maps':
                return self._get_google_transit(origin, destination)
            else:
                return self._get_mock_transit(origin, destination)

        except Exception as e:
            rospy.logerr(f"Error getting transit info: {e}")
            return None

    def _get_google_transit(self, origin, destination):
        """
        Fetch transit info from Google Maps API
        Requires Google Maps API key with Routes API enabled
        """
        try:
            # This is a simplified example
            # Real implementation would use Google Transit API
            params = {
                'origin': origin,
                'destination': destination,
                'mode': 'transit',
                'key': self.api_key
            }

            # Example response structure
            return {
                'origin': origin,
                'destination': destination,
                'departures': [
                    {
                        'time': '14:30',
                        'duration': '25 min',
                        'route': 'Train A (Downtown Express)',
                        'arrival': '14:55'
                    },
                    {
                        'time': '14:45',
                        'duration': '35 min',
                        'route': 'Bus 42 + Train B',
                        'arrival': '15:20'
                    }
                ]
            }

        except Exception as e:
            rospy.logerr(f"Error with Google Transit API: {e}")
            return None

    def _get_mock_transit(self, origin, destination):
        """
        Return mock transit data (for testing without real API)
        Replace with actual API calls when API keys are configured
        """
        current_time = datetime.now()
        next_departure = current_time + timedelta(minutes=10)
        arrival_time = next_departure + timedelta(minutes=25)

        return {
            'origin': origin,
            'destination': destination,
            'departures': [
                {
                    'time': next_departure.strftime('%H:%M'),
                    'duration': '25 min',
                    'route': 'Train Express',
                    'arrival': arrival_time.strftime('%H:%M')
                },
                {
                    'time': (next_departure + timedelta(minutes=15)).strftime('%H:%M'),
                    'duration': '35 min',
                    'route': 'Bus 42',
                    'arrival': (arrival_time + timedelta(minutes=10)).strftime('%H:%M')
                },
                {
                    'time': (next_departure + timedelta(minutes=30)).strftime('%H:%M'),
                    'duration': '20 min',
                    'route': 'Train Local',
                    'arrival': (arrival_time - timedelta(minutes=5)).strftime('%H:%M')
                }
            ]
        }

    def format_transit_response(self, transit_data):
        """Format transit data into a readable response"""
        if not transit_data:
            return "Sorry, I couldn't fetch transit information."

        try:
            origin = transit_data.get('origin', 'your location')
            destination = transit_data.get('destination', 'destination')
            departures = transit_data.get('departures', [])

            if not departures:
                return f"No transit options found from {origin} to {destination}."

            response = f"Next departures from {origin} to {destination}:\n"

            for i, departure in enumerate(departures[:3], 1):  # Show top 3 options
                time = departure.get('time', 'N/A')
                route = departure.get('route', 'Unknown route')
                duration = departure.get('duration', 'N/A')
                arrival = departure.get('arrival', 'N/A')

                response += f"{i}. {time} - {route} ({duration}), arrives {arrival}\n"

            return response

        except Exception as e:
            rospy.logerr(f"Error formatting transit response: {e}")
            return "Error formatting transit information"

    def on_transit_request(self, msg):
        """Callback for transit requests"""
        try:
            data = json.loads(msg.data)
            origin = data.get('origin', 'current location')
            destination = data.get('destination', 'unknown')

            rospy.loginfo(f"Transit request: {origin} -> {destination}")

            # Fetch transit info
            transit_data = self.get_next_transit(origin, destination)

            # Format response
            response = self.format_transit_response(transit_data)

            # Publish response
            self.transit_pub.publish(String(data=response))

        except json.JSONDecodeError:
            rospy.logwarn("Invalid JSON in transit request")
            self.transit_pub.publish(
                String(data="Invalid transit request format")
            )
        except Exception as e:
            rospy.logerr(f"Error handling transit request: {e}")
            self.transit_pub.publish(
                String(data="Error retrieving transit information")
            )

def main():
    service = TransitService()
    rospy.loginfo("Transit Service running")
    rospy.spin()

if __name__ == '__main__':
    main()
