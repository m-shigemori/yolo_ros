#!/bin/bash

echo "Installing ultralytics..."
pip3 install ultralytics

echo "Installation complete."

echo "export YOLO_VERBOSE=False" >> ~/.bashrc