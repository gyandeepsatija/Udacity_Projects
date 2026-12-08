FROM ros:noetic-ros-core

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV ROS_DISTRO=noetic

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-rospy \
    python3-catkin-pkg \
    python3-catkin-tools \
    build-essential \
    git \
    wget \
    curl \
    vim \
    tmux \
    alsa-utils \
    pulseaudio \
    && rm -rf /var/lib/apt/lists/*

# Create catkin workspace
RUN mkdir -p /home/robot/catkin_ws/src
WORKDIR /home/robot/catkin_ws

# Initialize catkin workspace
RUN /bin/bash -c "source /opt/ros/noetic/setup.bash && catkin_make"

# Copy the HomeRobotAssistant project
COPY . /home/robot/catkin_ws/src/home_robot_assistant

# Install Python dependencies
RUN pip install --no-cache-dir \
    requests>=2.28.0 \
    pyttsx3>=2.90 \
    SpeechRecognition>=3.10.0 \
    Flask>=2.3.0 \
    python-dateutil>=2.8.2 \
    pytz>=2023.3

# Build the catkin workspace
RUN /bin/bash -c "source /opt/ros/noetic/setup.bash && cd /home/robot/catkin_ws && catkin_make"

# Create .homebot directory for database
RUN mkdir -p /home/robot/.homebot/logs

# Setup entrypoint
RUN echo '#!/bin/bash\n\
set -e\n\
source /opt/ros/noetic/setup.bash\n\
source /home/robot/catkin_ws/devel/setup.bash\n\
exec "$@"' > /entrypoint.sh && chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]

# Default command
CMD ["bash"]
