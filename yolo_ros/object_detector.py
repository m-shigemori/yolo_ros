import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from ultralytics import YOLO
from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose

class ObjectDetector(Node):
    def __init__(self):
        super().__init__('object_detector')

        self.declare_parameter('yolo_model', 'yolo11n.pt')
        self.declare_parameter('conf', 0.5)
        self.declare_parameter('iou', 0.5)
        self.declare_parameter('img_in_topic', '/camera/rgb/image_raw')
        self.declare_parameter('bbox_out_topic', '/yolo/detections')
        self.declare_parameter('img_out_topic', '/yolo/image_out')

        self.yolo_model_path = self.get_parameter('yolo_model').get_parameter_value().string_value
        self.conf_threshold = self.get_parameter('conf').get_parameter_value().double_value
        self.iou_threshold = self.get_parameter('iou').get_parameter_value().double_value
        self.img_in_topic = self.get_parameter('img_in_topic').get_parameter_value().string_value
        self.bbox_out_topic = self.get_parameter('bbox_out_topic').get_parameter_value().string_value
        self.img_out_topic = self.get_parameter('img_out_topic').get_parameter_value().string_value

        self.get_logger().info(f'Loading YOLO model: {self.yolo_model_path}')
        try:
            self.model = YOLO(self.yolo_model_path)
            self.get_logger().info('YOLO model loaded successfully.')
        except Exception as e:
            self.get_logger().error(f'Failed to load YOLO model: {e}')
            raise

        self.bridge = CvBridge()

        self.subscription = self.create_subscription(Image, self.img_in_topic, self.image_callback, 10)
        self.image_publisher = self.create_publisher(Image, self.img_out_topic, 10)
        self.bbox_publisher = self.create_publisher(Detection2DArray, self.bbox_out_topic, 10)

        self.get_logger().info(f'Subscribing to {self.img_in_topic}')
        self.get_logger().info(f'Publishing detections to {self.bbox_out_topic}')
        self.get_logger().info(f'Publishing visualized images to {self.img_out_topic}')

    def image_callback(self, msg):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Failed to convert image: {e}')
            return

        results = self.model(cv_image, conf=self.conf_threshold, iou=self.iou_threshold, verbose=False)

        detections_array_msg = Detection2DArray()
        detections_array_msg.header = msg.header

        for r in results:
            for *xyxy, conf, cls in r.boxes.data:
                x1, y1, x2, y2 = map(int, xyxy)
                label = self.model.names[int(cls)]

                detection = Detection2D()
                detection.header = msg.header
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

        try:
            annotated_frame = results[0].plot()
            image_message = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
            image_message.header = msg.header
            self.image_publisher.publish(image_message)
        except Exception as e:
            self.get_logger().error(f'Failed to convert or publish annotated image: {e}')


def main(args=None):
    rclpy.init(args=args)
    object_detector = ObjectDetector()
    
    try:
        rclpy.spin(object_detector)
    except KeyboardInterrupt:
        pass
    finally:
        object_detector.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
