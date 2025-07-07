import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from ultralytics import YOLO
from sobits_interfaces.msg import KeyPoint, KeyPointArray
from vision_msgs.msg import Point2D

class PoseEstimator(Node):
    def __init__(self):
        super().__init__('pose_estimator')

        self.declare_parameter('yolo_model', 'yolo11n-pose.pt')
        self.declare_parameter('conf', 0.5)
        self.declare_parameter('iou', 0.5)
        self.declare_parameter('img_in_topic', '/camera/rgb/image_raw')
        self.declare_parameter('img_out_topic', '/yolo/image_out')
        self.declare_parameter('keypoint_out_topic', '/yolo/keypoints')

        self.yolo_model_path = self.get_parameter('yolo_model').get_parameter_value().string_value
        self.conf_threshold = self.get_parameter('conf').get_parameter_value().double_value
        self.iou_threshold = self.get_parameter('iou').get_parameter_value().double_value
        self.img_in_topic = self.get_parameter('img_in_topic').get_parameter_value().string_value
        self.img_out_topic = self.get_parameter('img_out_topic').get_parameter_value().string_value
        self.keypoint_out_topic = self.get_parameter('keypoint_out_topic').get_parameter_value().string_value

        self.get_logger().info(f'Loading YOLO model: {self.yolo_model_path}')
        try:
            self.model = YOLO(self.yolo_model_path)
            self.get_logger().info('YOLO pose model loaded successfully.')
        except Exception as e:
            self.get_logger().error(f'Failed to load YOLO model: {e}')
            raise

        self.bridge = CvBridge()

        self.subscription = self.create_subscription(Image, self.img_in_topic, self.image_callback, 10)
        self.image_publisher = self.create_publisher(Image, self.img_out_topic, 10)
        self.keypoint_publisher = self.create_publisher(KeyPointArray, self.keypoint_out_topic, 10)

        self.get_logger().info(f'Subscribing to {self.img_in_topic}')
        self.get_logger().info(f'Publishing keypoints to {self.keypoint_out_topic}')
        self.get_logger().info(f'Publishing visualized images to {self.img_out_topic}')

    def image_callback(self, msg):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Failed to convert image: {e}')
            return

        results = self.model(cv_image, conf=self.conf_threshold, iou=self.iou_threshold, verbose=False)

        keypoint_array_msg = KeyPointArray()
        keypoint_array_msg.header = msg.header

        for person_id, r in enumerate(results):
            for pose in r.keypoints:
                keypoint_msg = KeyPoint()
                keypoint_msg.id = person_id

                for x, y, conf in pose.data[0].tolist():
                    point = Point2D()
                    point.x = float(x)
                    point.y = float(y)
                    keypoint_msg.keypoints.append(point)

                keypoint_array_msg.key_points_array.append(keypoint_msg)

        self.keypoint_publisher.publish(keypoint_array_msg)

        try:
            annotated_frame = results[0].plot()
            image_msg = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
            image_msg.header = msg.header
            self.image_publisher.publish(image_msg)
        except Exception as e:
            self.get_logger().error(f'Failed to convert or publish annotated image: {e}')


def main(args=None):
    rclpy.init(args=args)
    pose_estimator = PoseEstimator()
    
    try:
        rclpy.spin(pose_estimator)
    except KeyboardInterrupt:
        pass
    finally:
        pose_estimator.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
