#!/usr/bin/env python3
"""
Voice Interface Node
Handles speech recognition (input) and text-to-speech (output).
Bridges user voice commands to the coordinator node.
"""

import rospy
import threading
import speech_recognition as sr
import pyttsx3
from std_msgs.msg import String
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceInterface:
    def __init__(self):
        rospy.init_node('voice_interface', anonymous=False)

        # Initialize TTS engine
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)  # Speech rate

        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 4000

        # Create publisher for commands
        self.command_pub = rospy.Publisher(
            'robot/voice_command',
            String,
            queue_size=10
        )

        # Subscribe to responses
        rospy.Subscriber(
            'robot/voice_response',
            String,
            self.on_response
        )

        self.is_listening = True
        self.microphone = sr.Microphone()

        rospy.loginfo("Voice Interface initialized")

    def speak(self, text):
        """Convert text to speech"""
        try:
            rospy.loginfo(f"Speaking: {text}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            rospy.logerr(f"TTS Error: {e}")

    def listen(self):
        """Listen for voice commands"""
        with self.microphone as source:
            try:
                rospy.loginfo("Listening for command...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.recognizer.listen(source, timeout=10)

                # Try to recognize speech using Google Speech Recognition
                command = self.recognizer.recognize_google(audio)
                rospy.loginfo(f"Recognized: {command}")
                return command
            except sr.UnknownValueError:
                rospy.logwarn("Could not understand audio")
                self.speak("Sorry, I didn't catch that. Could you repeat?")
                return None
            except sr.RequestError as e:
                rospy.logerr(f"Speech Recognition Error: {e}")
                self.speak("There was an error with the speech recognition service")
                return None
            except sr.Timeout:
                rospy.logwarn("Listening timeout")
                return None
            except Exception as e:
                rospy.logerr(f"Unexpected error during listening: {e}")
                return None

    def listen_loop(self):
        """Continuous listening loop"""
        self.speak("Ready to help. What do you need?")

        while self.is_listening and not rospy.is_shutdown():
            try:
                command = self.listen()
                if command:
                    # Publish command to coordinator
                    self.command_pub.publish(String(data=command))

            except Exception as e:
                rospy.logerr(f"Error in listen loop: {e}")
                rospy.sleep(1)

    def on_response(self, msg):
        """Callback for responses from coordinator"""
        response = msg.data
        self.speak(response)

    def start(self):
        """Start the voice interface in a background thread"""
        listen_thread = threading.Thread(target=self.listen_loop, daemon=True)
        listen_thread.start()
        rospy.spin()

    def stop(self):
        """Stop the voice interface"""
        self.is_listening = False
        self.tts_engine.stop()

def main():
    voice_interface = VoiceInterface()
    rospy.loginfo("Voice Interface started. Say 'stop' or Ctrl+C to quit.")

    try:
        voice_interface.start()
    except KeyboardInterrupt:
        rospy.loginfo("Shutting down voice interface...")
        voice_interface.stop()

if __name__ == '__main__':
    main()
