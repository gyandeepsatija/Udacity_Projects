#!/usr/bin/env python3
"""
Web Dashboard Server
Flask-based web interface for controlling the home robot assistant.
Provides GUI for commands, status monitoring, and data management.
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import rospy
from std_msgs.msg import String
from datetime import datetime
import threading
import json
import logging
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

class WebDashboard:
    def __init__(self, port=5000):
        self.port = port
        self.command_pub = None
        self.status = {
            'robot_state': 'idle',
            'location': 'home',
            'battery': 85,
            'last_update': datetime.now().isoformat()
        }
        self.responses = []
        self.max_responses = 20

        # Initialize ROS if not already done
        if not rospy.core.is_initialized():
            rospy.init_node('web_dashboard', anonymous=False)

        # Create publisher for commands
        self.command_pub = rospy.Publisher(
            'robot/voice_command',
            String,
            queue_size=10
        )

        # Subscribe to status updates
        rospy.Subscriber('robot/status', String, self.on_status_update)
        rospy.Subscriber('robot/voice_response', String, self.on_response)

        logger.info(f"Web Dashboard initialized on port {port}")

    def on_status_update(self, msg):
        """Handle status updates from robot"""
        try:
            self.status = json.loads(msg.data)
            self.status['last_update'] = datetime.now().isoformat()
        except:
            self.status['last_update'] = datetime.now().isoformat()

    def on_response(self, msg):
        """Handle responses from coordinator"""
        self.responses.append({
            'timestamp': datetime.now().isoformat(),
            'response': msg.data
        })
        if len(self.responses) > self.max_responses:
            self.responses.pop(0)

    def send_command(self, command):
        """Send command to coordinator"""
        self.command_pub.publish(String(data=command))
        logger.info(f"Command sent: {command}")

# Initialize dashboard
dashboard = None

@app.route('/')
def index():
    """Serve main dashboard page"""
    return render_template('index.html')

@app.route('/static/<path:path>')
def send_static(path):
    """Serve static files"""
    return send_from_directory('static', path)

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current robot status"""
    return jsonify(dashboard.status)

@app.route('/api/command', methods=['POST'])
def send_command():
    """Send command to robot"""
    try:
        data = request.json
        command = data.get('command', '')

        if not command:
            return jsonify({'error': 'No command provided'}), 400

        dashboard.send_command(command)
        return jsonify({'success': True, 'command': command})

    except Exception as e:
        logger.error(f"Error sending command: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/responses', methods=['GET'])
def get_responses():
    """Get response history"""
    return jsonify({
        'responses': dashboard.responses,
        'count': len(dashboard.responses)
    })

@app.route('/api/commands/suggestions', methods=['GET'])
def get_command_suggestions():
    """Get suggested commands"""
    suggestions = [
        "What's the weather?",
        "Bring me the charger",
        "When's the next train?",
        "Plan a trip to the park",
        "Save a note: I need to remember this",
        "Remind me to drink water in 30 minutes",
        "Show my notes",
        "Help"
    ]
    return jsonify({'suggestions': suggestions})

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

def run_dashboard(port=5000):
    """Run the Flask web server"""
    global dashboard
    dashboard = WebDashboard(port)

    logger.info(f"Starting web dashboard on port {port}")
    logger.info(f"Access dashboard at http://localhost:{port}")

    app.run(host='0.0.0.0', port=port, debug=False)

if __name__ == '__main__':
    run_dashboard(port=5000)
