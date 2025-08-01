## yolo\_ros

`yolo_ros` は、ROS2 Humble 上でYOLOモデルを使用した画像処理機能を提供するパッケージです。

## 概要

このパッケージは、以下の主要な機能を提供します。

  - **物体検出**: 画像内の物体を検出し、バウンディングボックスとクラス情報を出力します。
  - **姿勢推定**: 画像内の人物のキーポイントを検出し、姿勢情報を出力します。

## セットアップ

### 1\. 依存関係のインストール

以下のコマンドを実行して、必要な依存関係をインストールします。

```bash
cd yolo_ros
bash install.sh
```

### 2\. モデルのダウンロード

使用するYOLOモデルの重みファイル (`.pt`) を `weights/` ディレクトリに配置してください。

## 使い方

`yolo_detector.launch.py` を使用して、YOLO検出ノードを起動します。このノードはサービスを介してモードを動的に切り替えることができます。

| 物体検出 | 姿勢推定|
|:---:|:---:|
| ![](docs/yolo11n.jpg) | ![](docs/yolo11n-pose.jpg) |

### 1\. ノードの起動

```bash
ros2 launch yolo_ros yolo_detector.launch.py
```

### 2\. サービスによるモードの変更

`yolo_detector`ノードは`yolo_command`というサービスを提供し、これを利用して推論モードやモデルを動的に変更できます。

  - **物体検出モードへの切り替え**:

    ```bash
    ros2 service call /yolo_command masa_interface/srv/YoloCommand "command: 'change_model'
    model_path: 'yolo11n.pt'
    mode: 'detect'"
    ```

  - **姿勢推定モードへの切り替え**:

    ```bash
    ros2 service call /yolo_command masa_interface/srv/YoloCommand "command: 'change_model'
    model_path: 'yolo11n-pose.pt'
    mode: 'pose'"
    ```

  - **推論の停止**:

    ```bash
    ros2 service call /yolo_command masa_interface/srv/YoloCommand "command: 'stop'"
    ```

  - **推論の再開**:

    ```bash
    ros2 service call /yolo_command masa_interface/srv/YoloCommand "command: 'run'"
    ```

## 共通の起動引数

`yolo_detector.launch.py`は、以下の引数でノードの初期設定をカスタマイズできます。

| 引数 | 説明 | デフォルト値 |
| :---------------- | :------------------------- | :----------- |
| `yolo_model` | 使用するYOLOモデルファイル | `yolo11n.pt`|
| `conf` | 信頼度の閾値 | `0.5` |
| `iou` | IoUの閾値 | `0.5` |
| `img_in_topic` | 入力画像トピック | `/camera/rgb/image_raw` |
| `img_out_topic` | 可視化された出力画像トピック | `/yolo/image_out` |
| `bbox_out_topic` | 出力検出結果トピック | `/yolo/detections` |
| `keypoint_out_topic`| 出力キーポイントトピック | `/yolo/keypoints` |