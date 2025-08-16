#!/bin/bash

echo "Installing ultralytics..."
pip3 install ultralytics
pip3 install numpy==1.24.2

echo "Installation complete."

echo "export YOLO_VERBOSE=False" >> ~/.bashrc