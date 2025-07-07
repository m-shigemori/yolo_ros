import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    mode_arg = DeclareLaunchArgument(
        'mode',
        default_value='object',
        description='YOLO mode: object, person or yoloe.'
    )
    yolo_model_arg = DeclareLaunchArgument(
        'yolo_model',
        default_value='yolo11n.pt',
        # default_value='yolo11n-pose.pt',
        # default_value='yoloe-11s-seg.pt',
        description='YOLO model filename.'
    )
    conf_arg = DeclareLaunchArgument(
        'conf',
        default_value='0.5',
        description='Confidence threshold.'
    )
    iou_arg = DeclareLaunchArgument(
        'iou',
        default_value='0.5',
        description='IoU threshold.'
    )
    img_in_topic_arg = DeclareLaunchArgument(
        'img_in_topic',
        default_value='/camera/rgb/image_raw',
        description='Input image topic.'
    )
    img_out_topic_arg = DeclareLaunchArgument(
        'img_out_topic',
        default_value='/yolo/image_out',
        description='Output image topic.'
    )
    bbox_out_topic_arg = DeclareLaunchArgument(
        'bbox_out_topic',
        default_value='/yolo/detections',
        description='Output bbox topic.'
    )
    keypoint_out_topic_arg = DeclareLaunchArgument(
        'keypoint_out_topic',
        default_value='/yolo/keypoints',
        description='Output keypoint topic.'
    )
    labels_file_arg = DeclareLaunchArgument(
        'labels_file',
        default_value='object_labels.yaml',
        description='YAML file containing class labels.'
    )
    use_3d_arg = DeclareLaunchArgument(
        'use_3d',
        default_value='false',
        description='Whether to activate 3D detection.'
    )
    fast_shot_arg = DeclareLaunchArgument(
        'fast_shot',
        default_value='false',
        description='Fast shot flag for 3D detection.'
    )

    return LaunchDescription([
        mode_arg,
        yolo_model_arg,
        conf_arg,
        iou_arg,
        img_in_topic_arg,
        img_out_topic_arg,
        bbox_out_topic_arg,
        keypoint_out_topic_arg,
        labels_file_arg,
        use_3d_arg,
        fast_shot_arg,
        OpaqueFunction(function=launch_setup)
    ])


def launch_setup(context, *args, **kwargs):
    mode = LaunchConfiguration('mode').perform(context)
    yolo_model = LaunchConfiguration('yolo_model').perform(context)
    conf = LaunchConfiguration('conf').perform(context)
    iou = LaunchConfiguration('iou').perform(context)
    img_in_topic = LaunchConfiguration('img_in_topic').perform(context)
    img_out_topic = LaunchConfiguration('img_out_topic').perform(context)
    bbox_out_topic = LaunchConfiguration('bbox_out_topic').perform(context)
    keypoint_out_topic = LaunchConfiguration('keypoint_out_topic').perform(context)
    labels_file = LaunchConfiguration('labels_file').perform(context)
    use_3d = LaunchConfiguration('use_3d').perform(context)
    fast_shot = LaunchConfiguration('fast_shot').perform(context)

    pkg_share_dir = get_package_share_directory('yolo_ros')
    weights_path = os.path.join(pkg_share_dir, 'weights', yolo_model)
    labels_file_path = os.path.join(pkg_share_dir, 'config', labels_file)

    nodes = []

    common_parameters = [
        {'yolo_model': weights_path},
        {'conf': float(conf)},
        {'iou': float(iou)},
        {'img_in_topic': img_in_topic},
        {'img_out_topic': img_out_topic},
    ]

    if mode == 'object':
        node_name = 'object_detector'
        executable_name = 'object_detector'
        parameters = common_parameters + [
            {'bbox_out_topic': bbox_out_topic},
        ]
    elif mode == 'person':
        node_name = 'pose_estimator'
        executable_name = 'pose_estimator'
        parameters = common_parameters + [
            {'keypoint_out_topic': keypoint_out_topic},
        ]
    elif mode == 'yoloe':
        node_name = 'yoloe_detector'
        executable_name = 'yoloe_detector'
        parameters = common_parameters + [
            {'bbox_out_topic': bbox_out_topic},
            {'labels_file': labels_file_path},
        ]
    else:
        raise ValueError(f"Unknown YOLO mode: {mode}")

    nodes.append(
        Node(
            package='yolo_ros',
            executable=executable_name,
            name=node_name,
            output='screen',
            parameters=parameters
        )
    )

    if use_3d.lower() == 'true':
        bbox_to_3d_launch = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('image_to_position'),
                    'launch',
                    'bbox_to_depth.launch.py'
                )
            ),
            launch_arguments={
                'fast_shot': fast_shot,
            }.items(),
            condition=IfCondition(True)
        )
        nodes.append(bbox_to_3d_launch)

    return nodes