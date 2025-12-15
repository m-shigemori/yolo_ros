import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from ultralytics import YOLO
from masa_interface.msg import KeyPoint2D, KeyPoint2DArray, Point2D, BoundingBox2D, BoundingBox2DArray

class YoloDetector(Node):
    def __init__(self):
        super().__init__('yolo_detector')

        self.declare_parameter('object_weights', 'yolo11n.pt')
        self.declare_parameter('person_weights', 'yolo11n-pose.pt')

        self.declare_parameter('conf', 0.5)
        self.declare_parameter('iou', 0.5)

        self.declare_parameter('img_in_topic', '/camera/rgb/image_raw')
        self.declare_parameter('object_img_out_topic', '/yolo/object_image_out')
        self.declare_parameter('person_img_out_topic', '/yolo/person_image_out')

        self.declare_parameter('bbox_out_topic', '/yolo/detections')
        self.declare_parameter('keypoint_out_topic', '/yolo/keypoints')

        self.object_weights = self.get_parameter('object_weights').get_parameter_value().string_value
        self.person_weights = self.get_parameter('person_weights').get_parameter_value().string_value

        self.conf = self.get_parameter('conf').get_parameter_value().double_value
        self.iou = self.get_parameter('iou').get_parameter_value().double_value

        self.img_in_topic = self.get_parameter('img_in_topic').get_parameter_value().string_value
        self.object_img_out_topic = self.get_parameter('object_img_out_topic').get_parameter_value().string_value
        self.person_img_out_topic = self.get_parameter('person_img_out_topic').get_parameter_value().string_value

        self.bbox_out_topic = self.get_parameter('bbox_out_topic').get_parameter_value().string_value
        self.keypoint_out_topic = self.get_parameter('keypoint_out_topic').get_parameter_value().string_value

        self.img_sub = self.create_subscription(Image, self.img_in_topic, self.image_callback, 10)

        self.object_img_pub = self.create_publisher(Image, self.object_img_out_topic, 10)
        self.person_img_pub = self.create_publisher(Image, self.person_img_out_topic, 10)

        self.bbox_pub = self.create_publisher(BoundingBox2DArray, self.bbox_out_topic, 10)
        self.keypoint_pub = self.create_publisher(KeyPoint2DArray, self.keypoint_out_topic, 10)

        self.object_model = YOLO(self.object_weights)
        self.person_model = YOLO(self.person_weights)
        self.bridge = CvBridge()

    def _publish_annotated_image(self, results, publisher, model_name):
        try:
            if results and len(results) > 0:
                annotated_frame = results[0].plot()
                image_msg = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
                publisher.publish(image_msg)
        except Exception as e:
            self.get_logger().error(f'Failed to convert or publish {model_name} annotated image: {e}')

    def image_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        object_results = self.object_model(cv_image, conf=self.conf, iou=self.iou, classes=[39], verbose=False)
        self.publish_detections(object_results)
        self._publish_annotated_image(object_results, self.object_img_pub, "object")

        person_results = self.person_model(cv_image, conf=self.conf, iou=self.iou, verbose=False)
        self.publish_keypoints(person_results)
        self._publish_annotated_image(person_results, self.person_img_pub, "keypoint")

    def publish_keypoints(self, results):
        keypoint_names = [
            'nose', 'left_eye', 'right_eye', 'left_ear', 'right_ear',
            'left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow',
            'left_wrist', 'right_wrist', 'left_hip', 'right_hip',
            'left_knee', 'right_knee', 'left_ankle', 'right_ankle'
        ]
        keypoint_array_msg = KeyPoint2DArray()
        if len(results) > 0 and results[0].keypoints and results[0].keypoints.xy.nelement() > 0:
            for person_id, (keypoints_xy, keypoints_conf) in enumerate(zip(results[0].keypoints.xy, results[0].keypoints.conf)):
                keypoint_msg = KeyPoint2D()
                keypoint_msg.person_id = person_id
                for i, (point_xy, point_conf) in enumerate(zip(keypoints_xy, keypoints_conf)):
                    if i < len(keypoint_names):
                        p = Point2D()
                        p.name = keypoint_names[i]
                        p.x = int(point_xy[0])
                        p.y = int(point_xy[1])
                        p.conf = float(point_conf)
                        keypoint_msg.point_2d.append(p)
                keypoint_array_msg.key_point_2d_array.append(keypoint_msg)
        self.keypoint_pub.publish(keypoint_array_msg)

    def publish_detections(self, results):
        bbox_array_msg = BoundingBox2DArray()
        for r in results:
            if r.boxes is not None:
                for *xyxy, conf, cls in r.boxes.data:
                    x1, y1, x2, y2 = map(int, xyxy)
                    label = self.object_model.names[int(cls)]

                    bbox = BoundingBox2D()
                    bbox.name = label
                    bbox.conf = float(conf)
                    bbox.x_min = x1
                    bbox.y_min = y1
                    bbox.x_max = x2
                    bbox.y_max = y2

                    bbox_array_msg.bounding_box_2d_array.append(bbox)
        self.bbox_pub.publish(bbox_array_msg)

def main(args=None):
    rclpy.init(args=args)
    yolo_detector = YoloDetector()
    try:
        rclpy.spin(yolo_detector)
    except KeyboardInterrupt:
        pass
    finally:
        yolo_detector.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()