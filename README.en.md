# yolo_ros

[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![License][license-shield]][license-url]

[JA](README.md) | [EN](README.en.md)

A ROS 2 package for real-time object detection, pose estimation, and segmentation using YOLO (Ultralytics). It outputs detection results using the custom message package `masa_interfaces`.

| Object Detection | Pose Estimation | Segmentation |
| :---: | :---: | :---: |
| ![Detection](docs/yolo-detect.jpg) | ![Pose](docs/yolo-pose.jpg) | ![Segmentation](docs/yolo-seg.jpg) |

## Requirements

- OS: Ubuntu (22.04 / 24.04 recommended)
- ROS 2: Humble / Jazzy

## Installation

```bash
cd ~/colcon_ws/src
git clone https://github.com/m-shigemori/yolo_ros.git
cd yolo_ros
bash install.sh
cd ~/colcon_ws
colcon build --packages-select yolo_ros masa_interfaces
source install/setup.bash
```

## Usage

### Launching the Node

```bash
ros2 launch yolo_ros yolo_ros.launch.py
```

## Parameter Configuration

| Parameter Name | Description | Default Value |
|---|---|---|
| camera_topic | Input image topic | /camera/camera/color/image_raw |
| display_params | Whether to display parameters on startup | true |
| use_object | Whether to use object detection | true |
| use_person | Whether to use pose estimation | true |
| use_mask | Whether to use segmentation | true |
| object_weights | Weight file for object detection | yolo26n.pt |
| person_weights | Weight file for pose estimation | yolo26n-pose.pt |
| mask_weights | Weight file for segmentation | yolo26n-seg.pt |
| conf | Confidence threshold | 0.5 |
| iou | IoU threshold | 0.5 |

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
