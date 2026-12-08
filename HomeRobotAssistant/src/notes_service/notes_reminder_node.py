#!/usr/bin/env python3
"""
Notes and Reminders Service Node
Provides ROS services for managing notes and reminders.
Handles persistence via SQLite database.
"""

import rospy
from std_msgs.msg import String, Bool
import json
from datetime import datetime
import threading
import time
from notes_database import NotesDatabase
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class NotesReminderService:
    def __init__(self):
        rospy.init_node('notes_reminder_service', anonymous=False)

        self.db = NotesDatabase()
        self.response_pub = rospy.Publisher(
            'robot/voice_response',
            String,
            queue_size=10
        )

        # Subscribe to commands
        rospy.Subscriber('robot/notes_command', String, self.on_command)

        # Start reminder checker thread
        self.reminder_thread = threading.Thread(
            target=self._reminder_checker_loop,
            daemon=True
        )
        self.reminder_thread.start()

        rospy.loginfo("Notes and Reminders Service initialized")

    def on_command(self, msg):
        """Handle incoming note/reminder commands"""
        try:
            data = json.loads(msg.data)
            command_type = data.get('type')
            content = data.get('content')

            if command_type == 'save_note':
                self._handle_save_note(content)
            elif command_type == 'get_notes':
                self._handle_get_notes()
            elif command_type == 'search_notes':
                self._handle_search_notes(content)
            elif command_type == 'set_reminder':
                reminder_time = data.get('reminder_time')
                self._handle_set_reminder(content, reminder_time)
            elif command_type == 'get_reminders':
                self._handle_get_reminders()
            else:
                rospy.logwarn(f"Unknown command type: {command_type}")

        except Exception as e:
            rospy.logerr(f"Error processing command: {e}")
            self._send_response(f"Error: {str(e)}")

    def _handle_save_note(self, content):
        """Save a note to database"""
        try:
            note = self.db.save_note(content)
            response = f"Note saved: {content}"
            rospy.loginfo(response)
            self._send_response(response)
        except Exception as e:
            rospy.logerr(f"Error saving note: {e}")
            self._send_response(f"Failed to save note: {str(e)}")

    def _handle_get_notes(self):
        """Retrieve all notes"""
        try:
            notes = self.db.get_notes(limit=10)
            if not notes:
                self._send_response("You have no notes yet.")
                return

            response = "Here are your recent notes:\n"
            for note in notes:
                response += f"- {note['content']}\n"

            rospy.loginfo(f"Retrieved {len(notes)} notes")
            self._send_response(response)
        except Exception as e:
            rospy.logerr(f"Error retrieving notes: {e}")
            self._send_response(f"Failed to retrieve notes: {str(e)}")

    def _handle_search_notes(self, query):
        """Search notes by content"""
        try:
            notes = self.db.search_notes(query)
            if not notes:
                self._send_response(f"No notes found matching '{query}'")
                return

            response = f"Found {len(notes)} notes matching '{query}':\n"
            for note in notes:
                response += f"- {note['content']}\n"

            rospy.loginfo(f"Found {len(notes)} matching notes")
            self._send_response(response)
        except Exception as e:
            rospy.logerr(f"Error searching notes: {e}")
            self._send_response(f"Failed to search notes: {str(e)}")

    def _handle_set_reminder(self, content, reminder_time_str):
        """Set a reminder"""
        try:
            # Parse reminder time
            if isinstance(reminder_time_str, str):
                reminder_time = datetime.fromisoformat(reminder_time_str)
            else:
                reminder_time = reminder_time_str

            reminder = self.db.save_reminder(content, reminder_time)
            response = f"Reminder set: {content} at {reminder_time_str}"
            rospy.loginfo(response)
            self._send_response(response)
        except Exception as e:
            rospy.logerr(f"Error setting reminder: {e}")
            self._send_response(f"Failed to set reminder: {str(e)}")

    def _handle_get_reminders(self):
        """Get active reminders"""
        try:
            reminders = self.db.get_active_reminders()
            if not reminders:
                self._send_response("You have no active reminders.")
                return

            response = "Here are your active reminders:\n"
            for reminder in reminders:
                response += f"- {reminder['content']} at {reminder['reminder_time']}\n"

            rospy.loginfo(f"Retrieved {len(reminders)} active reminders")
            self._send_response(response)
        except Exception as e:
            rospy.logerr(f"Error retrieving reminders: {e}")
            self._send_response(f"Failed to retrieve reminders: {str(e)}")

    def _reminder_checker_loop(self):
        """Background loop to check for due reminders"""
        rospy.loginfo("Reminder checker started")

        while not rospy.is_shutdown():
            try:
                # Check for due reminders every 10 seconds
                due_reminders = self.db.get_due_reminders()

                for reminder in due_reminders:
                    response = f"Reminder: {reminder['content']}"
                    self._send_response(response)
                    rospy.loginfo(f"Reminder triggered: {reminder['content']}")

                    # Mark as completed
                    self.db.mark_reminder_done(reminder['id'])

                time.sleep(10)

            except Exception as e:
                rospy.logerr(f"Error in reminder checker: {e}")
                time.sleep(10)

    def _send_response(self, response):
        """Publish response"""
        try:
            self.response_pub.publish(String(data=response))
        except Exception as e:
            rospy.logerr(f"Error sending response: {e}")

def main():
    service = NotesReminderService()
    rospy.loginfo("Notes and Reminders Service running")
    rospy.spin()

if __name__ == '__main__':
    main()
