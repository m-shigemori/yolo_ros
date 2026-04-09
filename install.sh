#!/bin/bash

echo "╔══╣ Setup: YOLO ROS (STARTING) ╠══╗"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PARENT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PARENT_DIR"

if [ ! -d "sobits_interfaces" ]; then
    git clone https://github.com/TeamSOBITS/sobits_interfaces.git
fi

if [ -f "sobits_interfaces/install.sh" ]; then
    (cd sobits_interfaces && bash install.sh)
fi

pip3 install ultralytics
echo "export YOLO_VERBOSE=False" >> ~/.bashrc

echo "╚══╣ Setup: YOLO ROS (FINISHED) ╠══╝"
