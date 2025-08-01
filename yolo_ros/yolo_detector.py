import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from ultralytics import YOLO
from masa_interface.msg import KeyPoint, KeyPointArray
from masa_interface.srv import YoloCommand
from vision_msgs.msg import Point2D, Detection2D, Detection2DArray, ObjectHypothesisWithPose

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
        self.bbox_publisher = self.create_publisher(Detection2DArray, self.bbox_out_topic, 10)
        self.keypoint_publisher = self.create_publisher(KeyPointArray, self.keypoint_out_topic, 10)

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
        keypoint_array_msg = KeyPointArray()
        if len(results) > 0 and results[0].keypoints and results[0].keypoints.xy.nelement() > 0:
            for person_id, keypoints in enumerate(results[0].keypoints.xy):
                keypoint_msg = KeyPoint()
                keypoint_msg.person_id = person_id
                for point in keypoints:
                    p = Point2D()
                    p.x = float(point[0])
                    p.y = float(point[1])
                    keypoint_msg.position.append(p)
                keypoint_array_msg.key_points_array.append(keypoint_msg)
        self.keypoint_publisher.publish(keypoint_array_msg)

    def publish_detections(self, results):
        detections_array_msg = Detection2DArray()
        for r in results:
            if r.boxes is not None:
                for *xyxy, conf, cls in r.boxes.data:
                    x1, y1, x2, y2 = map(int, xyxy)
                    label = self.model.names[int(cls)]
                    detection = Detection2D()
                    detection.bbox.center.position.x = float((x1 + x2) / 2)
                    detection.bbox.center.position.y = float((y1 + y2) / 2)
                    detection.bbox.size_x = float(x2 - x1)
                    detection.bbox.size_y = float(y2 - y1)
                    hypothesis = ObjectHypothesisWithPose()
                    hypothesis.hypothesis.class_id = label
                    hypothesis.hypothesis.score = float(conf)
                    detection.results.append(hypothesis)
                    detections_array_msg.detections.append(detection)
        self.bbox_publisher.publish(detections_array_msg)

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