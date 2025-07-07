# yolo\_ros

`yolo_ros` は、ROS2 Humble 上でYOLOモデルを使用した画像処理機能を提供するパッケージです。

## 概要

このパッケージは、以下の主要な機能を提供します。

  - **物体検出**: 画像内の物体を検出し、バウンディングボックスとクラス情報を出力します
  - **姿勢推定**: 画像内の人物のキーポイントを検出し、姿勢情報を出力します
  - **オープン語彙検出**: YOLOEモデルを使用して画像内の物体を検出し、バウンディングボックス、セグメンテーションマスク、およびカスタムラベルに基づく検出を行います

## セットアップ

### 1\. 依存関係のインストール

以下のコマンドを実行して、必要な依存関係をインストールします。

```bash
cd yolo_ros
bash install.sh
```

### 2\. モデルのダウンロード

使用するYOLOモデルの重みファイル (`.pt`) を `weights/` ディレクトリに配置してください。

例：
  - `yolo11n.pt` (物体検出用)
  - `yolo11n-pose.pt` (姿勢推定用)
  - `yoloe-11s-seg.pt` (オープン語彙検出)

## 使い方

`yolo_switcher.launch.py` を使用して、各モードを起動します。

| 物体検出 | 姿勢推定 | オープン語彙検出 |
|:---:|:---:|:---:|
| ![](docs/yolo11n.jpg) | ![](docs/yolo11n-pose.jpg) | ![](docs/yoloe-11s-seg.jpg) |

### 1\. 物体検出モードの実行

```bash
ros2 launch yolo_ros yolo_switcher.launch.py mode:=object yolo_model:=yolo11n.pt
```

### 2\. 姿勢推定モードの実行

```bash
ros2 launch yolo_ros yolo_switcher.launch.py mode:=person yolo_model:=yolo11n-pose.pt
```

### 3\. オープン語彙検出とセグメンテーションモードの実行

```bash
ros2 launch yolo_ros yolo_switcher.launch.py mode:=yoloe yolo_model:=yoloe-11s-seg.pt
```

### 共通の起動引数

| 引数 | 説明 | デフォルト値 |
| :---------------- | :--------------------------------------------------------- | :----------- |
| `conf` | 信頼度の閾値 | `0.5` |
| `iou` | IoUの閾値 | `0.5` |
| `use_3d` | 3D検出を有効にするか | `false` |
| `fast_shot` | 3D検出の高速化を有効にするか | `false` |

## カスタムラベルの設定 (オープン語彙検出)

`config/object_labels.yaml` ファイルを編集することで、オープン語彙検出とセグメンテーションモードで使用するカスタムクラスラベルを定義できます。

```yaml
labels:
  - apple
  - canned_juice
  - cubic_clock
  - filled_plastic_bottle
  - matryoshka
  - soysauce
  - spray_bottle
  - toy_penguin
  - tumbler
  - white_cup
  - empty_ketchup
  - empty_plastic_bottle
  - nursing_bottle
```

## 今後の修正
  - トピック名の調整
  - 複数のカメラでのテスト
  - image_to_positionの依存関係
  - sobits_interfaces.msg.KeyPointの変更
    ```msg
    int32 id
    vision_msgs/Point2D[] keypoints
    ```