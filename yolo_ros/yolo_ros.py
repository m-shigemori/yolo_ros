import os
import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory
from sensor_msgs.msg import Image
from ultralytics import YOLO
from masa_interfaces.msg import ObjectDetectionArray, ObjectDetection, BoundingBox2D, KeyPoint2D, Point2D, Mask
from .utils import imgmsg_to_numpy, numpy_to_imgmsg

class YoloRos(Node):
    def __init__(self):
        super().__init__('yolo_ros')

        self.setup_parameters()

        weights_path = os.path.join(get_package_share_directory('yolo_ros'), 'config', 'weights')

        if self.use_object: self.object_model = YOLO(os.path.join(weights_path, self.obj_weights_name))
        if self.use_person: self.person_model = YOLO(os.path.join(weights_path, self.psn_weights_name))
        if self.use_mask: self.mask_model = YOLO(os.path.join(weights_path, self.mask_weights_name))

        self.setup_interfaces()

    def setup_parameters(self):
        self.declare_parameter('camera_topic', rclpy.Parameter.Type.STRING)
        self.declare_parameter('display_params', rclpy.Parameter.Type.BOOL)

        self.declare_parameter('use_object', rclpy.Parameter.Type.BOOL)
        self.declare_parameter('use_person', rclpy.Parameter.Type.BOOL)
        self.declare_parameter('use_mask', rclpy.Parameter.Type.BOOL)

        self.declare_parameter('object_weights', rclpy.Parameter.Type.STRING)
        self.declare_parameter('person_weights', rclpy.Parameter.Type.STRING)
        self.declare_parameter('mask_weights', rclpy.Parameter.Type.STRING)

        self.declare_parameter('conf', rclpy.Parameter.Type.DOUBLE)
        self.declare_parameter('iou', rclpy.Parameter.Type.DOUBLE)

        self.camera_topic = self.get_parameter('camera_topic').get_parameter_value().string_value
        self.display_params = self.get_parameter('display_params').get_parameter_value().bool_value

        self.use_object = self.get_parameter('use_object').get_parameter_value().bool_value
        self.use_person = self.get_parameter('use_person').get_parameter_value().bool_value
        self.use_mask = self.get_parameter('use_mask').get_parameter_value().bool_value

        self.obj_weights_name = self.get_parameter('object_weights').get_parameter_value().string_value
        self.psn_weights_name = self.get_parameter('person_weights').get_parameter_value().string_value
        self.mask_weights_name = self.get_parameter('mask_weights').get_parameter_value().string_value

        self.conf = self.get_parameter('conf').get_parameter_value().double_value
        self.iou = self.get_parameter('iou').get_parameter_value().double_value

        if self.display_params:
            self.get_logger().info(f"camera_topic: {self.camera_topic}")
            self.get_logger().info(f"use_object: {self.use_object}, use_person: {self.use_person}, use_mask: {self.use_mask}")
            self.get_logger().info(f"object_weights: {self.obj_weights_name}, person_weights: {self.psn_weights_name}, mask_weights: {self.mask_weights_name}")
            self.get_logger().info(f"conf: {self.conf}, iou: {self.iou}")

    def setup_interfaces(self):
        self.img_sub = self.create_subscription(Image, self.camera_topic, self.image_callback, 10)

        if self.use_object:
            self.object_img_pub = self.create_publisher(Image, '/yolo_ros/object_image_out', 10)
            self.obj_pub = self.create_publisher(ObjectDetectionArray, '/yolo_ros/objects', 10)

        if self.use_person:
            self.person_img_pub = self.create_publisher(Image, '/yolo_ros/person_image_out', 10)
            self.psn_pub = self.create_publisher(ObjectDetectionArray, '/yolo_ros/persons', 10)

        if self.use_mask:
            self.mask_img_pub = self.create_publisher(Image, '/yolo_ros/mask_image_out', 10)
            self.mask_pub = self.create_publisher(ObjectDetectionArray, '/yolo_ros/masks', 10)

    def image_callback(self, msg):
        cv_image = imgmsg_to_numpy(msg)
        if cv_image is None: return

        if self.use_object:
            res = self.object_model(cv_image, conf=self.conf, iou=self.iou, verbose=False)
            self.publish_detect(res, msg.header)

        if self.use_person:
            res = self.person_model(cv_image, conf=self.conf, iou=self.iou, verbose=False)
            self.publish_pose(res, msg.header)

        if self.use_mask:
            res = self.mask_model(cv_image, conf=self.conf, iou=self.iou, verbose=False)
            self.publish_seg(res, msg.header)

    def _create_base_obj(self, res, box):
        obj = ObjectDetection()
        obj.class_name = str(res.names[int(box.cls[0])])
        obj.score = float(box.conf[0])
        xywh = box.xywh[0]
        obj.bbox = BoundingBox2D(center=Point2D(x=float(xywh[0]), y=float(xywh[1])), width=float(xywh[2]), height=float(xywh[3]))
        return obj

    def publish_detect(self, results, header):
        msg = ObjectDetectionArray(header=header)
        if not results:
            self.obj_pub.publish(msg)
            return

        res = results[0]
        self.object_img_pub.publish(numpy_to_imgmsg(res.plot(), header))

        if res.boxes:
            for box in res.boxes:
                msg.objects.append(self._create_base_obj(res, box))
        self.obj_pub.publish(msg)

    def publish_pose(self, results, header):
        msg = ObjectDetectionArray(header=header)
        if not results:
            self.psn_pub.publish(msg)
            return

        res = results[0]
        self.person_img_pub.publish(numpy_to_imgmsg(res.plot(), header))

        if res.boxes:
            for i, box in enumerate(res.boxes):
                obj = self._create_base_obj(res, box)
                if res.keypoints:
                    for pt, conf in zip(res.keypoints[i].xy[0], res.keypoints[i].conf[0]):
                        obj.keypoints.append(KeyPoint2D(point=Point2D(x=float(pt[0]), y=float(pt[1])), score=float(conf)))
                msg.objects.append(obj)
        self.psn_pub.publish(msg)

    def publish_seg(self, results, header):
        msg = ObjectDetectionArray(header=header)
        if not results:
            self.mask_pub.publish(msg)
            return

        res = results[0]
        self.mask_img_pub.publish(numpy_to_imgmsg(res.plot(), header))

        if res.boxes:
            for i, box in enumerate(res.boxes):
                obj = self._create_base_obj(res, box)
                if res.masks:
                    m = Mask()
                    for pt in res.masks[i].xy[0]:
                        m.contour.append(Point2D(x=float(pt[0]), y=float(pt[1])))
                    obj.mask = m
                msg.objects.append(obj)
        self.mask_pub.publish(msg)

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