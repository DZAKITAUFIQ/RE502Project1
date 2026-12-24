import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory('robot_lapangan')
    rviz_cfg = os.path.join(pkg, 'rviz', 'lapangan.rviz')
    sim = {'use_sim_time': True}

    markers = Node(package='robot_lapangan', executable='field_markers', parameters=[sim])
    rviz = Node(package='rviz2', executable='rviz2', arguments=['-d', rviz_cfg],
                parameters=[sim], output='screen')
    return LaunchDescription([markers, rviz])
