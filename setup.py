from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'yolo_ros'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.py'))),
        (os.path.join('share', package_name, 'config'), glob(os.path.join('config', '*.yaml'))),
        (os.path.join('share', package_name, 'weights'), glob(os.path.join('weights', '*.pt'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sobits',
    maintainer_email='yasumasashige790@gmail.com',
    description='ROS2 package for YOLO-based object detection, pose estimation, and instance segmentation.',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'object_detector = yolo_ros.object_detector:main',
            'pose_estimator = yolo_ros.pose_estimator:main',
            'yoloe_detector = yolo_ros.yoloe_detector:main',
        ],
    },
)