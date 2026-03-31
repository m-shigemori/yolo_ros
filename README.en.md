# yolo_ros

[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![License][license-shield]][license-url]

[JA](README.md) | [EN](README.en.md)

A ROS2 package for rapid deployment of real-time object detection and pose estimation using YOLO models (v11 recommended).

## Features

- **High-speed Object Detection**: High-precision object detection using YOLOv11.
- **Pose Estimation**: Support for person keypoint detection.
- **Parameter Visualization**: Logs all active parameters (weights, thresholds, topic names, etc.) during startup.
- **Flexible Configuration**: Detailed customization through YAML files.

## Requirements

- OS: Linux (Ubuntu 22.04 / 24.04 recommended)
- ROS2 (Humble / Jazzy recommended)
- Python 3.10+
- Ultralytics

## Installation

Run the following command at the root of the repository:

```bash
cd yolo_ros
bash install.sh
```

This script will automatically install the necessary Python libraries.

## Usage

### Launch the Node
```bash
ros2 launch yolo_ros yolo_ros.launch.py
```

## Parameter Configuration

The following items can be configured in `config/yolo_ros.yaml`.

| Parameter Name | Description | Default Value |
| :--- | :--- | :--- |
| `object_weights` | Weight file for object detection | `yolo11n.pt` |
| `person_weights` | Weight file for pose estimation | `yolo11n-pose.pt` |
| `conf` | Confidence threshold | `0.5` |
| `iou` | IoU threshold | `0.5` |
| `img_in_topic` | Input image topic | `/camera/camera/color/image_raw` |
| `bbox_out_topic` | Output topic for detection results | `/yolo_ros/detections` |
| `keypoint_out_topic` | Output topic for keypoints | `/yolo_ros/keypoints` |

## License

[BSD 3-Clause License](LICENSE)

[contributors-shield]: https://img.shields.io/github/contributors/m-shigemori/yolo_ros?style=for-the-badge
[contributors-url]: https://github.com/m-shigemori/yolo_ros/graphs/contributors
[forks-shield]: https://img.shields.io/github/forks/m-shigemori/yolo_ros?style=for-the-badge
[forks-url]: https://github.com/m-shigemori/yolo_ros/network/members
[stars-shield]: https://img.shields.io/github/stars/m-shigemori/yolo_ros?style=for-the-badge
[stars-url]: https://github.com/m-shigemori/yolo_ros/stargazers
[issues-shield]: https://img.shields.io/github/issues/m-shigemori/yolo_ros?style=for-the-badge
[issues-url]: https://github.com/m-shigemori/yolo_ros/issues
[license-shield]: https://img.shields.io/github/license/m-shigemori/yolo_ros?style=for-the-badge
[license-url]: https://github.com/m-shigemori/yolo_ros/blob/main/LICENSE
