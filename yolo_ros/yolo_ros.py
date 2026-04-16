import os
import numpy as np

import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from geometry_msgs.msg import Point
from vision_msgs.msg import Detection2DArray, Detection2D, ObjectHypothesisWithPose

from ultralytics import YOLO

from sobits_interfaces.msg import KeyPointArray, KeyPoint

from rclpy.qos import qos_profile_sensor_data

class YoloRos(Node):

    def __init__(self):
        super().__init__('yolo_ros')

        self.setup_parameters()

        self.keypoint_names = [
            'nose', 'left_eye', 'right_eye', 'left_ear', 'right_ear',
            'left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow',
            'left_wrist', 'right_wrist', 'left_hip', 'right_hip',
            'left_knee', 'right_knee', 'left_ankle', 'right_ankle'
        ]

        self.object_weights = os.path.join(self.weights_path, self.obj_weights_name)
        self.person_weights = os.path.join(self.weights_path, self.psn_weights_name)

        self.object_model = YOLO(self.object_weights)
        self.person_model = YOLO(self.person_weights)

        self.img_sub = self.create_subscription(Image, self.img_in_topic, self.image_callback, qos_profile_sensor_data)

        self.object_img_pub = self.create_publisher(Image, self.object_image_topic, 10)
        self.person_img_pub = self.create_publisher(Image, self.person_image_topic, 10)
        self.bbox_pub = self.create_publisher(Detection2DArray, self.detections_topic, 10)
        self.keypoint_pub = self.create_publisher(KeyPointArray, self.keypoints_topic, 10)

        self.get_logger().info("YoloRos Node is ready.")

    def setup_parameters(self):
        self.weights_path = self.declare_parameter('weights_path', rclpy.Parameter.Type.STRING).value
        self.obj_weights_name = self.declare_parameter('object_weights', rclpy.Parameter.Type.STRING).value
        self.psn_weights_name = self.declare_parameter('person_weights', rclpy.Parameter.Type.STRING).value

        self.img_in_topic = self.declare_parameter('img_in_topic', rclpy.Parameter.Type.STRING).value
        self.detections_topic = self.declare_parameter('detections_topic', '/yolo_ros/detections').value
        self.keypoints_topic = self.declare_parameter('keypoints_topic', '/yolo_ros/keypoints').value
        self.object_image_topic = self.declare_parameter('object_image_topic', '/yolo_ros/object_image_out').value
        self.person_image_topic = self.declare_parameter('person_image_topic', '/yolo_ros/person_image_out').value

        self.conf = self.declare_parameter('conf', rclpy.Parameter.Type.DOUBLE).value
        self.iou = self.declare_parameter('iou', rclpy.Parameter.Type.DOUBLE).value

        self.display_params = self.declare_parameter('display_params', rclpy.Parameter.Type.BOOL).value

        if self.display_params:
            self.get_logger().info("================ Parameters ================")
            self.get_logger().info(f"  weights_path: {self.weights_path}")
            self.get_logger().info(f"  object_weights: {self.obj_weights_name}")
            self.get_logger().info(f"  person_weights: {self.psn_weights_name}")
            self.get_logger().info(f"  img_in_topic: {self.img_in_topic}")
            self.get_logger().info(f"  detections_topic: {self.detections_topic}")
            self.get_logger().info(f"  keypoints_topic: {self.keypoints_topic}")
            self.get_logger().info(f"  object_image_topic: {self.object_image_topic}")
            self.get_logger().info(f"  person_image_topic: {self.person_image_topic}")
            self.get_logger().info(f"  conf: {self.conf}")
            self.get_logger().info(f"  iou: {self.iou}")
            self.get_logger().info(f"  display_params: {self.display_params}")
            self.get_logger().info("============================================")

    def imgmsg_to_numpy(self, msg):
        if msg.encoding not in ['bgr8', 'rgb8']:
            return None

        img = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, -1)

        if msg.encoding == 'rgb8':
            return img[:, :, ::-1].copy()
        else:
            return img

    def numpy_to_imgmsg(self, img, header, encoding='bgr8'):
        msg = Image(header=header, height=img.shape[0], width=img.shape[1], encoding=encoding)
        msg.is_bigendian = 0
        msg.step = img.shape[1] * img.shape[2]
        msg.data = img.tobytes()
        return msg

    def image_callback(self, msg):
        cv_image = self.imgmsg_to_numpy(msg)
        if cv_image is None:
            return

        obj_res = self.object_model(cv_image, conf=self.conf, iou=self.iou, verbose=False)
        self.publish_detections(obj_res, msg.header)
        self.publish_annotated(obj_res, self.object_img_pub, msg.header)

        pose_res = self.person_model(cv_image, conf=self.conf, iou=self.iou, verbose=False)
        self.publish_keypoints(pose_res, msg.header)
        self.publish_annotated(pose_res, self.person_img_pub, msg.header)

    def publish_annotated(self, results, pub, header):
        if results and len(results) > 0:
            pub.publish(self.numpy_to_imgmsg(results[0].plot(), header))

    def publish_detections(self, results, header):
        msg = Detection2DArray(header=header)

        for r in results:
            if not r.boxes:
                continue

            for *xyxy, conf, cls in r.boxes.data:
                det = Detection2D(header=header)
                hyp = ObjectHypothesisWithPose()

                hyp.hypothesis.class_id = str(self.object_model.names[int(cls)])
                hyp.hypothesis.score = float(conf)
                det.results.append(hyp)

                det.bbox.center.position.x = float((xyxy[0] + xyxy[2]) / 2.0)
                det.bbox.center.position.y = float((xyxy[1] + xyxy[3]) / 2.0)
                det.bbox.size_x = float(xyxy[2] - xyxy[0])
                det.bbox.size_y = float(xyxy[3] - xyxy[1])

                msg.detections.append(det)

        self.bbox_pub.publish(msg)

    def publish_keypoints(self, results, header):
        msg = KeyPointArray(header=header)

        if not (results and results[0].keypoints and results[0].keypoints.xy.nelement() > 0):
            self.keypoint_pub.publish(msg)
            return

        for xy, conf in zip(results[0].keypoints.xy, results[0].keypoints.conf):
            kp = KeyPoint(score=float(conf.mean()))

            for i, (p_xy, p_conf) in enumerate(zip(xy, conf)):
                if i < len(self.keypoint_names):
                    kp.key_points.append(Point(x=float(p_xy[0]), y=float(p_xy[1]), z=0.0))
                    kp.key_names.append(self.keypoint_names[i])

            msg.key_points_array.append(kp)

        self.keypoint_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = YoloRos()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()