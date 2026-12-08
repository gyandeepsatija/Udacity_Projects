# Deployment Checklist - Home Robot Assistant

Use this checklist to track your setup and deployment progress.

## Pre-Installation

- [ ] ROS installed (Noetic or later)
- [ ] Python 3.7+ installed
- [ ] Git installed for version control
- [ ] Microphone available and tested
- [ ] Internet connection available
- [ ] Catkin workspace created (`~/catkin_ws`)

## Installation (Week 1)

### 1. Project Setup
- [ ] Clone/copy HomeRobotAssistant to `~/catkin_ws/src/`
- [ ] Navigate to project directory
- [ ] Read README.md completely
- [ ] Read QUICKSTART.md
- [ ] Understand architecture (IMPLEMENTATION_SUMMARY.md)

### 2. Dependencies
- [ ] Install Python packages: `pip install -r requirements.txt`
- [ ] Verify installations: `pip list | grep -E "rospy|requests|pyttsx3|SpeechRecognition|Flask"`
- [ ] Make all Python files executable: `chmod +x src/**/*.py`
- [ ] Test imports in Python: `python3 -c "import rospy, requests, pyttsx3, speech_recognition, flask"`

### 3. Build & Setup
- [ ] Navigate to catkin workspace: `cd ~/catkin_ws`
- [ ] Build package: `catkin_make`
- [ ] Source setup script: `source devel/setup.bash`
- [ ] Verify ROS installation: `rosnode list` (should connect to core later)

### 4. Configuration
- [ ] Create API accounts:
  - [ ] OpenWeatherMap (free tier)
  - [ ] Google Cloud Console (Maps & Transit)
  - [ ] Document your API keys securely
- [ ] Get API keys:
  - [ ] Weather API key
  - [ ] Google Maps API key
  - [ ] Transit API key (if using different provider)
- [ ] Update `config/robot_config.yaml` with API keys
- [ ] Set your home location (latitude, longitude)
- [ ] Define object locations in home (bedroom, kitchen, etc.)

### 5. Testing Phase 1: Coordinator Node
- [ ] Run tests: `python3 tests/test_coordinator.py`
- [ ] Verify 13+ test cases pass
- [ ] Check response generation is correct
- [ ] Verify intent extraction works for various inputs
- [ ] Review conversation history functionality

### 6. Testing Phase 2: Individual Services
- [ ] Test weather service: `python3 src/external_services/weather_service_node.py`
- [ ] Test transit service: `python3 src/external_services/transit_service_node.py`
- [ ] Test trip planning: `python3 src/external_services/trip_planning_service_node.py`
- [ ] Test notes database: Create/read notes manually
- [ ] Test reminders: Set and verify reminder triggers

### 7. Testing Phase 3: Voice Interface
- [ ] Test microphone: `python3 -c "import speech_recognition; m = speech_recognition.Microphone(); print('Mic OK')"`
- [ ] Test TTS: `python3 -c "import pyttsx3; engine = pyttsx3.init(); engine.say('Hello'); engine.runAndWait()"`
- [ ] Run voice interface: `python3 src/interface/voice_interface_node.py`
- [ ] Say test phrase: "What's the weather?"
- [ ] Verify response is spoken

### 8. Testing Phase 4: Web Dashboard (Optional)
- [ ] Run web server: `python3 src/interface/web_server.py`
- [ ] Open browser: `http://localhost:5000`
- [ ] Test status endpoint: Verify robot status displays
- [ ] Test command input: Send a test command
- [ ] Check response history updates
- [ ] Test command suggestions load

## Integration Testing (Week 2)

### 1. Full System Launch
- [ ] Start roscore: `roscore`
- [ ] In new terminal, launch system: `roslaunch home_robot_assistant home_robot_assistant.launch`
- [ ] Verify all nodes start without errors
- [ ] Check: `rosnode list` shows all nodes running
- [ ] Check: `rostopic list` shows all topics

### 2. Voice Command Testing
Test each command category (wait 3-5 seconds between commands):

**Weather Commands:**
- [ ] "What's the weather?"
- [ ] "Is it raining today?"
- [ ] "Temperature in my area?"

**Object Fetching:**
- [ ] "Bring me the charger"
- [ ] "Get the water bottle"
- [ ] "Fetch my phone"

**Transit Commands:**
- [ ] "When's the next train?"
- [ ] "Show me bus times"
- [ ] "Next departure to downtown?"

**Trip Planning:**
- [ ] "Plan a trip to the park"
- [ ] "Route to the airport"
- [ ] "How to get to downtown?"

**Notes:**
- [ ] "Save a note: Remember to buy milk"
- [ ] "Show my notes"
- [ ] "Find notes about shopping"

**Reminders:**
- [ ] "Remind me in 30 minutes to drink water"
- [ ] "Set reminder for 3 PM"
- [ ] "Show my reminders"

**System:**
- [ ] "Help"
- [ ] "What can you do?"

### 3. Error Recovery Testing
- [ ] Stop a service node, verify system continues
- [ ] Disconnect internet, verify cached responses work
- [ ] Say something gibberish, verify error handling
- [ ] Provide no input, verify timeout handling
- [ ] Manually delete notes.db, verify it recreates

## Performance Testing (Week 3)

### 1. Response Time
- [ ] Coordinator intent parsing: <100ms
- [ ] Voice recognition: <10 seconds
- [ ] API responses: Check if cached or fresh
- [ ] Web dashboard load: <2 seconds
- [ ] Database queries: <100ms

### 2. Stability Testing
- [ ] Run for 30 minutes continuously
- [ ] Monitor CPU usage: Should be <30% idle
- [ ] Monitor memory: Should be stable (no leaks)
- [ ] Check logs for warnings: Resolve any issues
- [ ] Verify no services crash

### 3. Reliability Testing
- [ ] API rate limits: Check if any exceeded
- [ ] Database integrity: Verify notes persist
- [ ] Reminders work correctly: Test time-based triggers
- [ ] Voice interface accuracy: >95% for clear speech
- [ ] Web dashboard responsiveness: All features work

## Optional Enhancements (Week 4+)

### Web Dashboard Customization
- [ ] Add custom CSS styling
- [ ] Add robot status visualization
- [ ] Add notes widget
- [ ] Add reminders widget
- [ ] Add command history

### Voice Interface Improvements
- [ ] Adjust speech recognition sensitivity
- [ ] Change TTS voice (different voices available)
- [ ] Add voice command feedback sounds
- [ ] Implement voice authentication
- [ ] Add emotion detection

### Service Extensions
- [ ] Add calendar integration
- [ ] Add email notifications
- [ ] Add news briefing service
- [ ] Add shopping list integration
- [ ] Add music control

### Hardware Preparation
- [ ] Document robot specifications
- [ ] Prepare TurtleBot hardware (if available)
- [ ] Test navigation in simulation (Gazebo)
- [ ] Map your home in SLAM
- [ ] Test object picking mechanism

## Documentation

- [ ] Document your API keys securely
- [ ] Document custom configurations made
- [ ] Document any service modifications
- [ ] Record test results and timings
- [ ] Keep a changelog of improvements

## Security Setup

- [ ] Store API keys securely (not in git)
- [ ] Consider .gitignore for config/robot_config.yaml
- [ ] Review SECURITY.md for best practices
- [ ] Test with firewalls enabled
- [ ] Limit web dashboard access (if exposed)

## Production Checklist

Before deploying to real hardware:

- [ ] All tests pass
- [ ] System runs 24+ hours without issues
- [ ] All voice commands understood accurately
- [ ] Database backed up (notes and reminders)
- [ ] API keys rotated for security
- [ ] Logs configured for monitoring
- [ ] Error handling tested thoroughly
- [ ] Performance meets requirements
- [ ] Documentation complete and accurate

## Real Hardware Deployment (When Hardware Available)

- [ ] Hardware specifications verified
- [ ] Robot OS flashed/configured
- [ ] ROS environment set up on robot
- [ ] WiFi/network connectivity tested
- [ ] SLAM mapping performed
- [ ] Navigation tests completed
- [ ] Object detection tested
- [ ] Safety limits configured
- [ ] Collision avoidance verified
- [ ] Battery management tested
- [ ] Emergency stop verified
- [ ] Full integration testing completed

## Monitoring & Maintenance

After deployment, regularly:

- [ ] Check logs weekly
- [ ] Monitor API usage and costs
- [ ] Test critical commands weekly
- [ ] Verify database backups
- [ ] Update dependencies monthly
- [ ] Review performance metrics
- [ ] Test error recovery procedures
- [ ] Update documentation as needed

## Success Criteria

Your home robot assistant is ready when:

- ✅ All tests pass (test_coordinator.py)
- ✅ Voice commands recognized accurately (>90%)
- ✅ System runs 24+ hours without crashes
- ✅ All major voice commands working
- ✅ Notes persist across restarts
- ✅ Reminders trigger at correct times
- ✅ Web dashboard displays current status
- ✅ API services responding correctly
- ✅ No critical errors in logs
- ✅ Response times acceptable (<3s for most commands)

## Troubleshooting Reference

### Common Issues & Solutions

**Speech Recognition Not Working**
- [ ] Check microphone: `python3 -c "import speech_recognition as sr; m = sr.Microphone()"`
- [ ] Adjust sensitivity in config
- [ ] Check internet connection
- [ ] Review logs for errors

**API Failures**
- [ ] Verify API keys in config
- [ ] Check rate limits
- [ ] Test API directly in browser
- [ ] Check internet connectivity

**ROS Connection Issues**
- [ ] Ensure roscore is running
- [ ] Source setup.bash in all terminals
- [ ] Check ROS_MASTER_URI
- [ ] Review /etc/hosts for localhost

**Database Errors**
- [ ] Check ~/.homebot/ directory exists
- [ ] Verify SQLite3 installed
- [ ] Check file permissions
- [ ] Review database logs

**Web Dashboard Not Loading**
- [ ] Check Flask is running
- [ ] Verify port 5000 not in use
- [ ] Check firewall settings
- [ ] Review browser console for errors

## Support Resources

- README.md - Full documentation
- QUICKSTART.md - Quick setup guide
- IMPLEMENTATION_SUMMARY.md - Technical overview
- config/robot_config.yaml - Configuration reference
- tests/test_coordinator.py - Example usage

---

## Progress Tracker

```
Week 1: Installation & Configuration
  [ ] Pre-installation checks
  [ ] Dependencies installed
  [ ] Configuration complete
  [ ] Testing Phase 1-4 complete

Week 2: Integration Testing
  [ ] Full system launch working
  [ ] All voice commands tested
  [ ] Error recovery verified

Week 3: Performance Testing
  [ ] Response times acceptable
  [ ] Stability verified
  [ ] Reliability confirmed

Week 4+: Enhancements
  [ ] Optional features added
  [ ] Hardware preparation (if applicable)
  [ ] Production ready
```

---

**Good luck with your home robot assistant! 🤖**

Mark items as you complete them. Expected timeline: 3-4 weeks from start to production-ready system.
