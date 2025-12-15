from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.actions import DeclareLaunchArgument
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    pkg_share_dir = get_package_share_directory('yolo_ros')

    object_weights_arg = DeclareLaunchArgument('object_weights', default_value=PathJoinSubstitution([pkg_share_dir, 'weights', 'yolo12n.pt']))
    person_weights_arg = DeclareLaunchArgument('person_weights', default_value=PathJoinSubstitution([pkg_share_dir, 'weights', 'yolo12n-pose.pt']))
    conf_arg = DeclareLaunchArgument('conf', default_value='0.5')
    iou_arg = DeclareLaunchArgument('iou', default_value='0.5')
    img_in_topic_arg = DeclareLaunchArgument('img_in_topic', default_value='/sobit_mini/head_camera_base/color/image_raw')
    object_img_out_topic_arg = DeclareLaunchArgument('object_img_out_topic', default_value='/yolo/object_image_out')
    person_img_out_topic_arg = DeclareLaunchArgument('person_img_out_topic', default_value='/yolo/person_image_out')
    bbox_out_topic_arg = DeclareLaunchArgument('bbox_out_topic', default_value='/yolo/detections')
    keypoint_out_topic_arg = DeclareLaunchArgument('keypoint_out_topic', default_value='/yolo/keypoints')

    yolo_detector_node = Node(
        package='yolo_ros',
        executable='yolo_detector',
        name='yolo_detector',
        output='screen',
        parameters=[
            {'object_weights': LaunchConfiguration('object_weights')},
            {'person_weights': LaunchConfiguration('person_weights')},
            {'conf': LaunchConfiguration('conf')},
            {'iou': LaunchConfiguration('iou')},
            {'img_in_topic': LaunchConfiguration('img_in_topic')},
            {'object_img_out_topic': LaunchConfiguration('object_img_out_topic')},
            {'person_img_out_topic': LaunchConfiguration('person_img_out_topic')},
            {'bbox_out_topic': LaunchConfiguration('bbox_out_topic')},
            {'keypoint_out_topic': LaunchConfiguration('keypoint_out_topic')}
        ]
    )

    return LaunchDescription([
        object_weights_arg,
        person_weights_arg,
        conf_arg,
        iou_arg,
        img_in_topic_arg,
        object_img_out_topic_arg,
        person_img_out_topic_arg,
        bbox_out_topic_arg,
        keypoint_out_topic_arg,
        yolo_detector_node
    ])