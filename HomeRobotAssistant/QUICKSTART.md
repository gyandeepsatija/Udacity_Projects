# Quick Start Guide - Home Robot Assistant

Get your home robot running in 5 minutes!

## Prerequisites
- ROS installed (tested with Noetic)
- Python 3.7+
- Active internet connection (for APIs)
- Microphone for voice input

## 1. Setup (2 minutes)

```bash
# Install dependencies
pip install -r requirements.txt

# Make scripts executable
chmod +x src/**/*.py

# Build ROS package
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 2. Configure API Keys (1 minute)

Edit `config/robot_config.yaml` and add free API keys:

```yaml
api_keys:
  weather:
    key: "sk-xxx..."  # From openweathermap.org
  maps:
    key: "AIza..."    # From google cloud console
```

**Getting API Keys:**
- Weather: https://openweathermap.org/api (free tier available)
- Maps: https://console.cloud.google.com (Google Cloud)

## 3. Start the System (1 minute)

In terminal 1:
```bash
roscore
```

In terminal 2:
```bash
cd ~/catkin_ws
source devel/setup.bash
roslaunch home_robot_assistant home_robot_assistant.launch
```

## 4. Start Talking! (1 minute)

Say one of these commands:

- **"What's the weather?"** → Get current weather
- **"Bring me the charger"** → Robot fetches item
- **"When's the next train?"** → Check transit
- **"Plan a trip to the park"** → Get route
- **"Save a note: Remember groceries"** → Create note
- **"Remind me in 30 minutes"** → Set reminder
- **"Help"** → Get help

## Common Voice Commands

### Weather
```
"What's the weather?"
"Is it going to rain?"
"Temperature in my area?"
"Weather forecast?"
```

### Object Fetching
```
"Bring me the charger"
"Get the water bottle"
"Fetch my phone"
"Get the remote"
```

### Transit & Travel
```
"When's the next train?"
"Show bus times"
"Next departure downtown?"
"Plan a trip to downtown"
"Route to the airport"
"How long to get there?"
```

### Notes & Reminders
```
"Save a note: Remember to buy milk"
"Show my notes"
"Remind me in 30 minutes to drink water"
"Set reminder at 3 PM"
"Show my reminders"
```

### System
```
"Help"
"What can you do?"
"Status"
"Stop"
```

## Web Dashboard (Optional)

Run in a new terminal:
```bash
python3 src/interface/web_server.py
```

Then open: `http://localhost:5000`

## Troubleshooting

### "Could not understand audio"
- Speak clearly and loudly
- Check microphone is working
- Reduce background noise

### "API Error"
- Verify internet connection
- Check API keys in config/robot_config.yaml
- Ensure API accounts are active

### Roscore Error
- Make sure `roscore` is running in another terminal
- Source setup.bash: `source ~/catkin_ws/devel/setup.bash`

### No response
- Check all nodes are running: `rosnode list`
- Look for errors in terminal output
- Try a different command

## Test Commands (Without Microphone)

Run the test script:
```bash
python3 tests/test_coordinator.py
```

This tests intent recognition without needing a microphone.

## File Structure

```
src/
├── coordinator_node.py          # Brain (intent + routing)
├── interface/
│   ├── voice_interface_node.py  # Listening & speaking
│   └── web_server.py            # Web dashboard
├── external_services/
│   ├── weather_service_node.py  # Weather info
│   ├── transit_service_node.py  # Bus/train times
│   └── trip_planning_service_node.py  # Routes
└── notes_service/
    ├── notes_database.py        # Note storage
    └── notes_reminder_node.py   # Reminders
```

## Next Steps

1. **Customize Location**: Edit robot location in config/robot_config.yaml
2. **Add Object Locations**: Define where items are in your home
3. **Adjust Voice Speed**: Change `voice_rate` in config (150 is default)
4. **Test Components**: Run individual service nodes to debug

## Example Workflow

```
1. "What's the weather?"
   → System fetches from API, speaks response

2. "Bring me the water bottle"
   → Robot navigates to kitchen, grabs bottle, returns

3. "Set reminder in 30 minutes"
   → System saves to database, watches time

4. (30 minutes later)
   → "REMINDER: Drink water!" (spoken automatically)

5. "Show my notes"
   → Lists all saved notes from database

6. "Plan a trip to the park"
   → Fetches Google Maps directions
```

## Performance Tips

- First command may take longer (API caching)
- Keep microphone ~1 meter away
- Speak in conversational tone
- Use "help" to see all commands

## Advanced Configuration

See `config/robot_config.yaml` for:
- Robot speed and behavior
- Cache durations
- Voice language and rate
- Database location
- Logging settings

## Support

For issues:
1. Check the terminal output for errors
2. Ensure all APIs are working (test in browser)
3. Verify microphone is enabled
4. Check config file has correct API keys

---

**Happy home automation! 🤖**

For full documentation, see README.md
