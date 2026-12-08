#!/usr/bin/env python3
"""
Home Robot Assistant Coordinator Node
Central orchestration node that manages all robot services and user interactions.
Handles intent recognition, service routing, and response generation.
"""

import rospy
import json
import re
from datetime import datetime, timedelta
from enum import Enum

class Intent(Enum):
    FETCH_OBJECT = "fetch_object"
    CHECK_WEATHER = "check_weather"
    GET_TRANSIT = "get_transit"
    PLAN_TRIP = "plan_trip"
    SAVE_NOTE = "save_note"
    GET_NOTES = "get_notes"
    SET_REMINDER = "set_reminder"
    GET_REMINDERS = "get_reminders"
    HELP = "help"
    UNKNOWN = "unknown"

class RobotAssistantCoordinator:
    def __init__(self):
        rospy.init_node('assistant_coordinator', anonymous=False)

        self.service_proxies = {}
        self.conversation_history = []
        self.max_history = 10

        # Initialize service proxies (will be populated when services become available)
        self._init_service_proxies()

        rospy.loginfo("Robot Assistant Coordinator initialized")

    def _init_service_proxies(self):
        """Initialize ROS service proxies for all backend services"""
        # These will be created once the respective service nodes are running
        # Graceful handling if services aren't available yet
        services_to_wait = [
            'robot/get_weather',
            'robot/get_next_train',
            'robot/plan_trip',
            'robot/save_note',
            'robot/list_notes',
            'robot/set_reminder',
            'robot/get_reminders',
            'robot/fetch_object'
        ]

        rospy.loginfo("Waiting for services to become available...")
        for service_name in services_to_wait:
            try:
                rospy.wait_for_service(service_name, timeout=5.0)
                rospy.loginfo(f"Service {service_name} is available")
            except rospy.ROSException:
                rospy.logwarn(f"Service {service_name} not available yet")

    def parse_intent(self, user_input):
        """
        Parse user input and determine the intent.
        Uses pattern matching and keyword detection.
        """
        user_input_lower = user_input.lower()

        # Fetch object patterns
        fetch_patterns = [
            r'bring.*?(charger|water|phone|remote|keys)',
            r'fetch.*?(charger|water|phone|remote|keys)',
            r'get.*?(charger|water|phone|remote|keys)',
        ]

        # Weather patterns
        weather_patterns = [
            r'what.*?weather',
            r'how.*?weather',
            r'is it.*?rainy',
            r'temperature',
        ]

        # Transit patterns
        transit_patterns = [
            r'next.*?train',
            r'next.*?bus',
            r'when.*?train',
            r'transit',
            r'public transport',
        ]

        # Trip planning patterns
        trip_patterns = [
            r'plan.*?trip',
            r'plan.*?travel',
            r'route.*?to',
            r'directions.*?to',
        ]

        # Notes patterns
        note_patterns = [
            r'save.*?note',
            r'make.*?note',
            r'remember.*?that',
            r'note.*?that',
        ]

        # Reminder patterns
        reminder_patterns = [
            r'remind.*?me',
            r'set.*?reminder',
            r'alarm',
        ]

        # Get notes patterns
        get_notes_patterns = [
            r'show.*?notes',
            r'list.*?notes',
            r'my.*?notes',
        ]

        # Get reminders patterns
        get_reminders_patterns = [
            r'show.*?reminders',
            r'list.*?reminders',
            r'upcoming.*?reminders',
        ]

        # Help patterns
        help_patterns = [
            r'help',
            r'what can you do',
            r'commands',
        ]

        # Check patterns in order of specificity
        if any(re.search(pattern, user_input_lower) for pattern in fetch_patterns):
            return Intent.FETCH_OBJECT, self._extract_object_name(user_input)
        elif any(re.search(pattern, user_input_lower) for pattern in get_reminders_patterns):
            return Intent.GET_REMINDERS, None
        elif any(re.search(pattern, user_input_lower) for pattern in reminder_patterns):
            return Intent.SET_REMINDER, self._extract_reminder_info(user_input)
        elif any(re.search(pattern, user_input_lower) for pattern in get_notes_patterns):
            return Intent.GET_NOTES, None
        elif any(re.search(pattern, user_input_lower) for pattern in note_patterns):
            return Intent.SAVE_NOTE, self._extract_note_content(user_input)
        elif any(re.search(pattern, user_input_lower) for pattern in weather_patterns):
            return Intent.CHECK_WEATHER, None
        elif any(re.search(pattern, user_input_lower) for pattern in transit_patterns):
            return Intent.GET_TRANSIT, self._extract_location(user_input)
        elif any(re.search(pattern, user_input_lower) for pattern in trip_patterns):
            return Intent.PLAN_TRIP, self._extract_destination(user_input)
        elif any(re.search(pattern, user_input_lower) for pattern in help_patterns):
            return Intent.HELP, None
        else:
            return Intent.UNKNOWN, user_input

    def _extract_object_name(self, text):
        """Extract object name from user input"""
        match = re.search(r'(charger|water|phone|remote|keys)', text.lower())
        return match.group(1) if match else "unknown"

    def _extract_location(self, text):
        """Extract location/destination from user input"""
        # Simple extraction - can be enhanced with NER
        words = text.split()
        if len(words) > 3:
            return ' '.join(words[-3:])
        return text

    def _extract_destination(self, text):
        """Extract trip destination from user input"""
        match = re.search(r'to\s+(.+?)(?:\s+by\s+|\s+in\s+|$)', text.lower())
        return match.group(1) if match else "unknown"

    def _extract_note_content(self, text):
        """Extract note content from user input"""
        # Remove the command part and keep the note content
        note = re.sub(r'(save|make|remember|note).*?(note|that)', '', text, flags=re.IGNORECASE)
        return note.strip() or text

    def _extract_reminder_info(self, text):
        """Extract reminder time and content from user input"""
        # Simple extraction - matches patterns like "in 30 minutes", "in 2 hours"
        match = re.search(r'in\s+(\d+)\s+(minutes|hours|days)', text.lower())
        if match:
            amount, unit = int(match.group(1)), match.group(2)
            reminder_time = self._calculate_reminder_time(amount, unit)
            content = re.sub(r'remind.*?me\s+to\s+', '', text, flags=re.IGNORECASE)
            content = re.sub(r'in\s+\d+\s+(minutes|hours|days)', '', content)
            return {
                'time': reminder_time,
                'content': content.strip()
            }
        return {'time': None, 'content': text}

    def _calculate_reminder_time(self, amount, unit):
        """Calculate reminder datetime"""
        now = datetime.now()
        if unit == 'minutes':
            return now + timedelta(minutes=amount)
        elif unit == 'hours':
            return now + timedelta(hours=amount)
        elif unit == 'days':
            return now + timedelta(days=amount)
        return now

    def handle_intent(self, intent, data):
        """Route intent to appropriate service handler"""
        handlers = {
            Intent.FETCH_OBJECT: self._handle_fetch_object,
            Intent.CHECK_WEATHER: self._handle_weather,
            Intent.GET_TRANSIT: self._handle_transit,
            Intent.PLAN_TRIP: self._handle_trip,
            Intent.SAVE_NOTE: self._handle_save_note,
            Intent.GET_NOTES: self._handle_get_notes,
            Intent.SET_REMINDER: self._handle_set_reminder,
            Intent.GET_REMINDERS: self._handle_get_reminders,
            Intent.HELP: self._handle_help,
            Intent.UNKNOWN: self._handle_unknown,
        }

        handler = handlers.get(intent, self._handle_unknown)
        return handler(data)

    def _handle_fetch_object(self, object_name):
        """Handle fetch object request"""
        return f"I'll bring you the {object_name}. Moving to location..."

    def _handle_weather(self, data):
        """Handle weather query"""
        return "Getting weather information for you..."

    def _handle_transit(self, location):
        """Handle transit query"""
        return f"Checking next trains to {location}..."

    def _handle_trip(self, destination):
        """Handle trip planning"""
        return f"Planning trip to {destination}..."

    def _handle_save_note(self, content):
        """Handle note saving"""
        return f"Saving note: {content}"

    def _handle_get_notes(self, data):
        """Handle getting notes"""
        return "Retrieving your notes..."

    def _handle_set_reminder(self, reminder_info):
        """Handle reminder setting"""
        if reminder_info.get('time'):
            return f"Setting reminder to {reminder_info['content']} for {reminder_info['time']}"
        return f"Setting reminder: {reminder_info.get('content', 'unknown')}"

    def _handle_get_reminders(self, data):
        """Handle getting reminders"""
        return "Fetching your active reminders..."

    def _handle_help(self, data):
        """Provide help information"""
        help_text = """
        I can help you with:
        - Fetch objects: 'Bring me the charger', 'Get the water'
        - Weather: 'What's the weather?', 'Is it raining?'
        - Transit: 'When's the next train?', 'Show me bus times'
        - Trip planning: 'Plan a trip to the park', 'Route to downtown'
        - Notes: 'Save a note', 'Show my notes'
        - Reminders: 'Remind me to drink water in 30 minutes', 'Show reminders'
        """
        return help_text

    def _handle_unknown(self, data):
        """Handle unknown intent"""
        return "I didn't understand that. Say 'help' for available commands."

    def process_input(self, user_input):
        """Main processing function for user input"""
        rospy.loginfo(f"Processing: {user_input}")

        # Add to conversation history
        self.conversation_history.append({
            'timestamp': datetime.now(),
            'input': user_input,
            'role': 'user'
        })
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)

        # Parse intent
        intent, data = self.parse_intent(user_input)
        rospy.loginfo(f"Detected intent: {intent.value}")

        # Handle intent
        response = self.handle_intent(intent, data)

        # Add response to history
        self.conversation_history.append({
            'timestamp': datetime.now(),
            'response': response,
            'role': 'assistant'
        })

        return response

    def get_conversation_history(self):
        """Return conversation history"""
        return self.conversation_history

def main():
    coordinator = RobotAssistantCoordinator()

    # Example usage
    test_inputs = [
        "What's the weather?",
        "Bring me the charger",
        "When's the next train to downtown?",
        "Plan a trip to the park",
        "Save a note: Remember to buy groceries",
        "Remind me to drink water in 30 minutes",
        "Show my notes",
        "Help"
    ]

    rospy.loginfo("=== Robot Assistant Coordinator Demo ===")
    for test_input in test_inputs:
        response = coordinator.process_input(test_input)
        rospy.loginfo(f"Response: {response}")
        print(f"\nUser: {test_input}")
        print(f"Robot: {response}")

    rospy.spin()

if __name__ == '__main__':
    main()
