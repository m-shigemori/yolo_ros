from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.actions import DeclareLaunchArgument
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    pkg_share_dir = get_package_share_directory('yolo_ros')

    yolo_config = LaunchConfiguration('yolo_config', default=PathJoinSubstitution([pkg_share_dir, 'config', 'yolo_ros.yaml']))
    weights_dir = LaunchConfiguration('weights_dir', default=PathJoinSubstitution([pkg_share_dir, 'weights']))

    config_arg = DeclareLaunchArgument('yolo_config', default_value=yolo_config)
    weights_arg = DeclareLaunchArgument('weights_dir', default_value=weights_dir)

    yolo_detector_node = Node(
        package='yolo_ros',
        executable='yolo_detector',
        name='yolo_detector',
        output='screen',
        parameters=[
            yolo_config,
            {'weights_path': weights_dir},
        ],
    )

    return LaunchDescription([
        config_arg,
        weights_arg,
        yolo_detector_node
    ])
