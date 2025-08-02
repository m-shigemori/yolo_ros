import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from ultralytics import YOLO
from masa_interface.msg import KeyPoint2D, KeyPoint2DArray, Point2D, BoundingBox2D, BoundingBox2DArray
from masa_interface.srv import YoloCommand

class YoloDetector(Node):
    def __init__(self):
        super().__init__('yolo_detector')

        self.declare_parameter('default_model', 'yolo11n.pt')
        self.declare_parameter('default_mode', 'detect')
        self.declare_parameter('conf', 0.5)
        self.declare_parameter('iou', 0.5)
        self.declare_parameter('img_in_topic', '/camera/rgb/image_raw')
        self.declare_parameter('img_out_topic', '/yolo/image_out')
        self.declare_parameter('bbox_out_topic', '/yolo/detections')
        self.declare_parameter('keypoint_out_topic', '/yolo/keypoints')

        self.conf_threshold = self.get_parameter('conf').get_parameter_value().double_value
        self.iou_threshold = self.get_parameter('iou').get_parameter_value().double_value
        self.img_in_topic = self.get_parameter('img_in_topic').get_parameter_value().string_value
        self.img_out_topic = self.get_parameter('img_out_topic').get_parameter_value().string_value
        self.bbox_out_topic = self.get_parameter('bbox_out_topic').get_parameter_value().string_value
        self.keypoint_out_topic = self.get_parameter('keypoint_out_topic').get_parameter_value().string_value

        self.bridge = CvBridge()
        self.model = None
        self.current_mode = None
        self.subscription = None
        self.image_publisher = self.create_publisher(Image, self.img_out_topic, 10)
        self.bbox_publisher = self.create_publisher(BoundingBox2DArray, self.bbox_out_topic, 10)
        self.keypoint_publisher = self.create_publisher(KeyPoint2DArray, self.keypoint_out_topic, 10)

        self.srv = self.create_service(YoloCommand, 'yolo_command', self.command_callback)

        default_model = self.get_parameter('default_model').get_parameter_value().string_value
        default_mode = self.get_parameter('default_mode').get_parameter_value().string_value
        self.load_model(default_model, default_mode)
        self.start_inference()

    def command_callback(self, request, response):
        success = False
        if request.command == "change_model":
            success = self.load_model(request.model_path, request.mode)
        elif request.command == "run":
            success = self.start_inference()
        elif request.command == "stop":
            success = self.stop_inference()

        response.success = success
        return response

    def load_model(self, model_path, mode):
        self.get_logger().info(f'Attempting to load model: {model_path} with mode: {mode}')
        try:
            self.model = YOLO(model_path)
            self.current_mode = mode
            self.get_logger().info('YOLO model loaded successfully.')
            return True
        except Exception as e:
            self.get_logger().error(f'Failed to load YOLO model: {e}')
            self.model = None
            self.current_mode = None
            return False

    def start_inference(self):
        if self.model is None:
            self.get_logger().warn('No model loaded. Cannot start inference.')
            return False
        if self.subscription is None:
            self.subscription = self.create_subscription(Image, self.img_in_topic, self.image_callback, 10)
            self.get_logger().info('YOLO inference started.')
        return True

    def stop_inference(self):
        if self.subscription is not None:
            self.destroy_subscription(self.subscription)
            self.subscription = None
            self.get_logger().info('YOLO inference stopped.')
        return True

    def image_callback(self, msg):
        if self.model is None:
            return

        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Failed to convert image: {e}')
            return

        results = self.model(cv_image, conf=self.conf_threshold, iou=self.iou_threshold, verbose=False)

        if self.current_mode == 'pose':
            self.publish_keypoints(results)
        else:
            self.publish_detections(results)

        try:
            if results and len(results) > 0:
                annotated_frame = results[0].plot()
                image_msg = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
                self.image_publisher.publish(image_msg)
        except Exception as e:
            self.get_logger().error(f'Failed to convert or publish annotated image: {e}')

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
        self.keypoint_publisher.publish(keypoint_array_msg)

    def publish_detections(self, results):
        bbox_array_msg = BoundingBox2DArray()
        for r in results:
            if r.boxes is not None:
                for *xyxy, conf, cls in r.boxes.data:
                    x1, y1, x2, y2 = map(int, xyxy)
                    label = self.model.names[int(cls)]

                    bbox = BoundingBox2D()
                    bbox.name = label
                    bbox.conf = float(conf)
                    bbox.x_min = x1
                    bbox.y_min = y1
                    bbox.x_max = x2
                    bbox.y_max = y2

                    bbox_array_msg.bounding_box_2d_array.append(bbox)
        self.bbox_publisher.publish(bbox_array_msg)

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