# Home Robot Assistant

A complete home robot assistant system built with ROS that combines physical robotics with intelligent services. The robot can fetch objects, provide weather updates, show transit information, help plan trips, and manage notes and reminders.

## Features

### Core Capabilities
- **Object Fetching**: Navigate home and retrieve common items (charger, water, etc.)
- **Weather Information**: Get real-time weather updates for your location
- **Transit Info**: Check next train/bus schedules and times
- **Trip Planning**: Get routes, duration, and travel recommendations
- **Notes Management**: Save, search, and retrieve timestamped notes
- **Smart Reminders**: Set reminders with automatic notifications

### User Interfaces
- **Voice Interface**: Natural speech commands with text-to-speech responses
- **Web Dashboard**: Browser-based control panel with real-time status monitoring

### Architecture
- **Modular Design**: Independent service nodes that communicate via ROS
- **Scalable**: Easy to add new services or extend existing ones
- **Offline Capable**: Local SQLite database for notes and reminders
- **Caching**: Smart caching of API responses to reduce external calls

## Project Structure

```
HomeRobotAssistant/
├── src/
│   ├── coordinator_node.py          # Central brain - intent parsing & routing
│   ├── external_services/
│   │   ├── weather_service_node.py  # OpenWeatherMap integration
│   │   ├── transit_service_node.py  # Public transit information
│   │   └── trip_planning_service_node.py  # Google Maps integration
│   ├── notes_service/
│   │   ├── notes_database.py        # SQLite database layer
│   │   └── notes_reminder_node.py   # Notes & reminders service
│   └── interface/
│       ├── voice_interface_node.py  # Speech recognition & TTS
│       └── web_server.py            # Flask web dashboard
├── config/
│   └── robot_config.yaml            # Configuration file
├── launch/
│   └── home_robot_assistant.launch  # ROS launch file
├── requirements.txt                 # Python dependencies
└── README.md
```

## Installation

### Prerequisites
- ROS (Robot Operating System) - Noetic or later
- Python 3.7+
- TurtleBot simulator (for testing without hardware)

### Setup Steps

1. **Clone/Copy the project**
```bash
cd ~/catkin_ws/src
cp -r /path/to/HomeRobotAssistant .
cd ~/catkin_ws
```

2. **Install Python dependencies**
```bash
pip install -r HomeRobotAssistant/requirements.txt
```

3. **Make scripts executable**
```bash
chmod +x HomeRobotAssistant/src/*.py
chmod +x HomeRobotAssistant/src/**/*.py
```

4. **Build catkin workspace**
```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

5. **Configure API Keys**

Edit `config/robot_config.yaml` and add your API keys:

```yaml
api_keys:
  weather:
    key: "YOUR_OPENWEATHERMAP_API_KEY"
  maps:
    key: "YOUR_GOOGLE_MAPS_API_KEY"
  transit:
    key: "YOUR_TRANSIT_API_KEY"
```

Get free API keys:
- **OpenWeatherMap**: https://openweathermap.org/api
- **Google Maps**: https://developers.google.com/maps
- **Transit APIs**: https://transit.land (OpenTripPlanner) or Google Transit API

## Usage

### Basic Setup (Voice Interface)

1. **Start ROS Core**
```bash
roscore
```

2. **Launch the entire system**
```bash
roslaunch home_robot_assistant home_robot_assistant.launch
```

This will start:
- Coordinator node (central brain)
- Voice interface (speech recognition & TTS)
- Weather service
- Transit service
- Trip planning service
- Notes & reminders service

3. **Speak commands**

The robot will respond to natural language commands:

**Fetch Objects:**
- "Bring me the charger"
- "Get the water bottle"
- "Fetch my phone"

**Weather:**
- "What's the weather?"
- "Is it going to rain?"
- "Current temperature?"

**Transit:**
- "When's the next train?"
- "Show me bus schedules"
- "Next departure to downtown"

**Trip Planning:**
- "Plan a trip to the park"
- "Route to the airport"
- "How to get to the mall?"

**Notes:**
- "Save a note: Remember to buy groceries"
- "Show my notes"
- "Find notes about shopping"

**Reminders:**
- "Remind me to drink water in 30 minutes"
- "Set reminder: Call mom at 3 PM"
- "Show my reminders"

**Help:**
- "Help" or "What can you do?"

### Web Dashboard

1. **Start web server** (optional, add to launch file or run separately)
```bash
python3 src/interface/web_server.py
```

2. **Access dashboard**
```
http://localhost:5000
```

Features:
- Command input
- Robot status monitoring
- Response history
- Notes management
- Reminder tracking

## Configuration

### robot_config.yaml

Main configuration file with settings for:
- API keys (weather, maps, transit)
- Robot location and home map
- Predefined object locations
- Voice settings (language, speech rate)
- Web dashboard settings
- Database configuration
- Caching durations

### Location Setup

Add your home location and object positions in the config:

```yaml
location:
  object_locations:
    bedroom:
      x: 2.5
      y: 3.2
      objects: ["charger", "phone"]
```

## Development

### Adding a New Service

1. Create a new node file in `src/external_services/`
2. Implement ROS subscribers/publishers
3. Add service to launch file
4. Update coordinator intent handling

Example:
```python
rospy.Subscriber('robot/your_request', String, self.on_request)
self.response_pub = rospy.Publisher('robot/voice_response', String, queue_size=10)
```

### Running Tests

Test individual nodes:
```bash
python3 src/coordinator_node.py  # Demo mode with test inputs
```

Test voice interface:
```bash
python3 src/interface/voice_interface_node.py
```

Test notes service:
```bash
python3 src/notes_service/notes_reminder_node.py
```

### Simulation

Use Gazebo with TurtleBot for testing navigation:
```bash
roslaunch turtlebot_gazebo turtlebot_world.launch
```

Then run your assistant services on top.

## Troubleshooting

### Speech Recognition Not Working
- Check microphone permissions
- Ensure internet connection (Google Speech API needs it)
- Adjust `energy_threshold` in voice_interface_node.py

### API Failures
- Verify API keys are correct
- Check rate limits on your API accounts
- Look at cached data fallback

### Database Issues
- Check `~/.homebot/` directory exists
- Verify SQLite3 is installed
- Check file permissions

### ROS Node Errors
- Ensure `roscore` is running
- Source setup.bash: `source ~/catkin_ws/devel/setup.bash`
- Check node names don't have conflicts

## Performance Optimization

- **Caching**: API responses cached for 30 min (weather) / 15 min (transit)
- **Threading**: Voice interface runs in background thread
- **Database**: SQLite for local persistence, no network required
- **Async**: ROS pubsub for non-blocking communication

## Future Enhancements

- [ ] Computer vision for object recognition
- [ ] Natural language understanding (NLU) with ML
- [ ] Multi-language support
- [ ] Learning user preferences
- [ ] Integration with smart home (lights, temperature)
- [ ] Mobile app for remote control
- [ ] Voice authentication/security
- [ ] Emotion detection
- [ ] Multi-room mapping

## Security Considerations

- API keys stored in config file (not in code)
- Local database doesn't require internet
- Optional HTTPS for web dashboard
- Optional authentication for web interface
- Speech data not logged to files

## Contributing

To extend the system:
1. Add new service nodes in `src/`
2. Update `coordinator_node.py` for intent handling
3. Add configuration to `robot_config.yaml`
4. Test with mock data first
5. Update launch file if needed

## License

This project is based on Udacity Robotics Nanodegree projects.

## Support

For issues or questions:
1. Check ROS logs: `rosnode list`, `rostopic echo`
2. Verify configuration in `robot_config.yaml`
3. Test individual services independently
4. Check API connectivity and rate limits

## Technology Stack

- **Core**: ROS (Robot Operating System)
- **Language**: Python 3, C++
- **Database**: SQLite
- **Web**: Flask
- **Speech**: Google Speech Recognition, pyttsx3
- **APIs**: OpenWeatherMap, Google Maps, Transit APIs
- **Simulation**: Gazebo, TurtleBot

---

**Ready to build your home robot assistant!** Start with the installation steps and voice interface to see it in action.
