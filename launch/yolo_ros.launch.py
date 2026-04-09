from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node

def generate_launch_description():
    pkg_share_dir = get_package_share_directory('yolo_ros')

    yolo_config = LaunchConfiguration('yolo_config', default=PathJoinSubstitution([pkg_share_dir, 'config', 'yolo_ros.yaml']))
    weights_dir = LaunchConfiguration('weights_dir', default=PathJoinSubstitution([pkg_share_dir, 'weights']))

    config_arg = DeclareLaunchArgument('yolo_config', default_value=yolo_config)
    weights_arg = DeclareLaunchArgument('weights_dir', default_value=weights_dir)

    yolo_ros_node = Node(
        package='yolo_ros',
        executable='yolo_ros',
        name='yolo_ros',
        output='screen',
        parameters=[
            yolo_config,
            {'weights_path': weights_dir},
        ],
    )

    return LaunchDescription([
        config_arg,
        weights_arg,
        yolo_ros_node
    ])
