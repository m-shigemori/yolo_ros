from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.actions import DeclareLaunchArgument
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    pkg_share_dir = get_package_share_directory('yolo_ros')

    return LaunchDescription([
        DeclareLaunchArgument('yolo_model', default_value='yolo11n-pose.pt'),
        DeclareLaunchArgument('default_mode', default_value='pose'),

        DeclareLaunchArgument('conf', default_value='0.5'),
        DeclareLaunchArgument('iou', default_value='0.5'),

        DeclareLaunchArgument('img_in_topic', default_value='/camera/rgb/image_raw'),

        DeclareLaunchArgument('img_out_topic', default_value='/yolo/image_out'),
        DeclareLaunchArgument('bbox_out_topic', default_value='/yolo/detections'),
        DeclareLaunchArgument('keypoint_out_topic', default_value='/yolo/keypoints'),

        Node(
            package='yolo_ros',
            executable='yolo_detector',
            name='yolo_detector',
            output='screen',
            parameters=[{
                'default_model': PathJoinSubstitution([
                    pkg_share_dir, 'weights', LaunchConfiguration('yolo_model')
                ]),
                'default_mode': LaunchConfiguration('default_mode'),
                'conf': LaunchConfiguration('conf'),                
                'iou': LaunchConfiguration('iou'),
                'img_in_topic': LaunchConfiguration('img_in_topic'),
                'img_out_topic': LaunchConfiguration('img_out_topic'),
                'bbox_out_topic': LaunchConfiguration('bbox_out_topic'),
                'keypoint_out_topic': LaunchConfiguration('keypoint_out_topic'),
            }]
        )
    ])
