#!/usr/bin/env python3
"""
Setup file for Home Robot Assistant package
Enables catkin to properly install Python modules
"""

from setuptools import setup, find_packages

setup(
    name='home_robot_assistant',
    version='0.1.0',
    description='Home Robot Assistant - A complete autonomous home robot system',
    author='Your Name',
    author_email='your_email@example.com',
    url='https://github.com/yourusername/home-robot-assistant',
    packages=find_packages(),
    install_requires=[
        'rospy',
        'requests>=2.28.0',
        'pyttsx3>=2.90',
        'SpeechRecognition>=3.10.0',
        'Flask>=2.3.0',
        'python-dateutil>=2.8.2',
        'pytz>=2023.3',
    ],
    python_requires='>=3.7',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
    keywords='robotics home assistant ROS',
    project_urls={
        'Bug Reports': 'https://github.com/yourusername/home-robot-assistant/issues',
        'Source': 'https://github.com/yourusername/home-robot-assistant',
    },
)
