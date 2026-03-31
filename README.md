# yolo_ros

[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![License][license-shield]][license-url]

[JA](README.md) | [EN](README.en.md)

ROS2 環境において YOLO モデル（v11推奨）を使用したリアルタイム物体検出および姿勢推定を迅速に導入するためのパッケージです。

## 特徴

- **高速な物体検出**: YOLOv11 を利用した高精度な物体検出。
- **姿勢推定 (Pose Estimation)**: 人物のキーポイント検出に対応。
- **パラメータの可視化**: 起動時に使用される全てのパラメータ（重み、閾値、トピック名等）をログ出力します。
- **柔軟な設定**: YAML ファイルによる詳細なカスタマイズが可能です。

## 必要条件

- OS: Linux (Ubuntu 22.04 / 24.04 推奨)
- ROS2 (Humble / Jazzy 推奨)
- Python 3.10+
- Ultralytics

## インストール

リポジトリのルートで以下のコマンドを実行してください。

```bash
cd yolo_ros
bash install.sh
```

このスクリプトは、必要な Python ライブラリのインストールを自動的に行います。

## 使用方法

### ノードの起動
```bash
ros2 launch yolo_ros yolo_ros.launch.py
```

## パラメータ設定

`config/yolo_ros.yaml` で以下の項目を設定可能です。

| パラメータ名 | 説明 | デフォルト値 |
| :--- | :--- | :--- |
| `object_weights` | 物体検出用の重みファイル | `yolo11n.pt` |
| `person_weights` | 姿勢推定用の重みファイル | `yolo11n-pose.pt` |
| `conf` | 信頼度の閾値 | `0.5` |
| `iou` | IoUの閾値 | `0.5` |
| `img_in_topic` | 入力画像トピック | `/camera/camera/color/image_raw` |
| `bbox_out_topic` | 検出結果の出力トピック | `/yolo_ros/detections` |
| `keypoint_out_topic` | キーポイントの出力トピック | `/yolo_ros/keypoints` |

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
