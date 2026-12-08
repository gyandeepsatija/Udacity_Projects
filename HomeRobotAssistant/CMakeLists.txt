cmake_minimum_required(VERSION 3.0.2)
project(home_robot_assistant)

find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  message_generation
)

catkin_python_setup()

catkin_package(
)

# Mark Python files as executables
catkin_install_python(PROGRAMS
  src/coordinator_node.py
  src/interface/voice_interface_node.py
  src/interface/web_server.py
  src/external_services/weather_service_node.py
  src/external_services/transit_service_node.py
  src/external_services/trip_planning_service_node.py
  src/notes_service/notes_reminder_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

# Copy launch files
install(DIRECTORY launch/
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}/launch
)

# Copy config files
install(DIRECTORY config/
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}/config
)
