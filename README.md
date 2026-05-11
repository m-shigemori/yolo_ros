# yolo_ros

[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![License][license-shield]][license-url]

[JA](README.md) | [EN](README.en.md)

YOLO (Ultralytics) を使用して、ROS 2 上でリアルタイムの物体検出、姿勢推定、およびセグメンテーションを行うパッケージです。カスタムメッセージ `masa_interfaces` を使用して、検出結果を出力します。

## 必要条件

- OS: Ubuntu (22.04 / 24.04推奨)
- ROS 2: Humble / Jazzy
- Python 3.10+
- 依存パッケージ: `sensor_msgs`, `geometry_msgs`, `vision_msgs`, `masa_interfaces`

## インストール

```bash
cd ~/colcon_ws/src
git clone https://github.com/m-shigemori/yolo_ros.git
cd yolo_ros
bash install.sh
cd ~/colcon_ws
colcon build --packages-select yolo_ros masa_interfaces
source install/setup.bash
```

## 使用方法

### ノードの起動

```bash
ros2 launch yolo_ros yolo_ros.launch.py
```

## パラメータ設定

| パラメータ名 | 説明 | デフォルト値 |
|---|---|---|
| camera_topic | 入力画像トピック | /camera/camera/color/image_raw |
| display_params | 起動時にパラメータを表示するか | true |
| use_object | 物体検出を使用するか | true |
| use_person | 姿勢推定を使用するか | true |
| use_mask | セグメンテーションを使用するか | true |
| object_weights | 物体検出用の重みファイル | yolo26n.pt |
| person_weights | 姿勢推定用の重みファイル | yolo26n-pose.pt |
| mask_weights | セグメンテーション用の重みファイル | yolo26n-seg.pt |
| conf | 信頼度の閾値 | 0.5 |
| iou | IoUの閾値 | 0.5 |

## ライセンス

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
