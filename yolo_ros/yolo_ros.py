import os

import numpy as np
import rclpy
from geometry_msgs.msg import Point
from rclpy.node import Node
from sensor_msgs.msg import Image
from ultralytics import YOLO
from vision_msgs.msg import Detection2DArray, Detection2D, ObjectHypothesisWithPose

from sobits_interfaces.msg import KeyPointArray, KeyPoint

class YoloRos(Node):
    def __init__(self):
        super().__init__('yolo_ros')

        self.declare_parameter('img_in_topic', '')
        self.declare_parameter('object_img_out_topic', '')
        self.declare_parameter('person_img_out_topic', '')
        self.declare_parameter('bbox_out_topic', '')
        self.declare_parameter('keypoint_out_topic', '')

        self.declare_parameter('weights_path', '')
        self.declare_parameter('object_weights', '')
        self.declare_parameter('person_weights', '')
        self.declare_parameter('conf', 0.0)
        self.declare_parameter('iou', 0.0)

        self.declare_parameter('keypoint_names', [""])

        self.declare_parameter('display_params', True)

        self.img_in_topic = self.get_parameter('img_in_topic').value
        self.object_img_out_topic = self.get_parameter('object_img_out_topic').value
        self.person_img_out_topic = self.get_parameter('person_img_out_topic').value
        self.bbox_out_topic = self.get_parameter('bbox_out_topic').value
        self.keypoint_out_topic = self.get_parameter('keypoint_out_topic').value

        weights_path = self.get_parameter('weights_path').value
        obj_weights_name = self.get_parameter('object_weights').value
        psn_weights_name = self.get_parameter('person_weights').value
        self.conf = self.get_parameter('conf').value
        self.iou = self.get_parameter('iou').value

        self.keypoint_names = self.get_parameter('keypoint_names').value

        display_params = self.get_parameter('display_params').value

        if display_params:
            self.get_logger().info('--- YoloRos Parameters ---')
            self.get_logger().info(f'img_in_topic: {self.img_in_topic}')
            self.get_logger().info(f'object_img_out_topic: {self.object_img_out_topic}')
            self.get_logger().info(f'person_img_out_topic: {self.person_img_out_topic}')
            self.get_logger().info(f'bbox_out_topic: {self.bbox_out_topic}')
            self.get_logger().info(f'keypoint_out_topic: {self.keypoint_out_topic}')
            self.get_logger().info(f'weights_path: {weights_path}')
            self.get_logger().info(f'object_weights: {obj_weights_name}')
            self.get_logger().info(f'person_weights: {psn_weights_name}')
            self.get_logger().info(f'conf: {self.conf}')
            self.get_logger().info(f'iou: {self.iou}')
            self.get_logger().info(f'display_params: {display_params}')
            self.get_logger().info('-------------------------------')

        self.get_logger().info("YoloRos Node is ready.")

        if not (weights_path and obj_weights_name and psn_weights_name and self.img_in_topic and
                self.object_img_out_topic and self.person_img_out_topic and self.bbox_out_topic and self.keypoint_out_topic):
            self.get_logger().error('Required parameters are empty.')
            return

        self.object_weights = os.path.join(weights_path, obj_weights_name)
        self.person_weights = os.path.join(weights_path, psn_weights_name)
        self.object_model = YOLO(self.object_weights)
        self.person_model = YOLO(self.person_weights)

        self.img_sub = self.create_subscription(Image, self.img_in_topic, self.image_callback, 10)
        self.object_img_pub = self.create_publisher(Image, self.object_img_out_topic, 10)
        self.person_img_pub = self.create_publisher(Image, self.person_img_out_topic, 10)
        self.bbox_pub = self.create_publisher(Detection2DArray, self.bbox_out_topic, 10)
        self.keypoint_pub = self.create_publisher(KeyPointArray, self.keypoint_out_topic, 10)

    def imgmsg_to_numpy(self, msg):
        if msg.encoding not in ['bgr8', 'rgb8']:
            self.get_logger().error(f"Unsupported encoding: {msg.encoding}")
            return None
        img = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, -1)
        return img[:, :, ::-1].copy() if msg.encoding == 'rgb8' else img

    def numpy_to_imgmsg(self, img, header, encoding='bgr8'):
        msg = Image(header=header, height=img.shape[0], width=img.shape[1], encoding=encoding)
        msg.is_bigendian = 0
        msg.step = img.shape[1] * img.shape[2]
        msg.data = img.tobytes()
        return msg

    def image_callback(self, msg):
        cv_image = self.imgmsg_to_numpy(msg)
        if cv_image is None: return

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
            if not r.boxes: continue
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
        if rclpy.ok(): rclpy.shutdown()

if __name__ == '__main__':
    main()
