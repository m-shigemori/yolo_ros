#!/bin/bash

echo "Installing ultralytics..."
pip3 install ultralytics

pip3 install numpy==1.24.2

echo "Installing vision_msgs..."
sudo apt install ros-$ROS_DISTRO-vision-msgs

git clone https://github.com/TeamSOBITS/sobits_msgs.git

echo "Installation complete."
