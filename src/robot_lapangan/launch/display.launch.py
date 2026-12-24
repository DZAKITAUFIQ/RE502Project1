import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg = get_package_share_directory('robot_lapangan')
    xacro_file = os.path.join(pkg, 'urdf', 'robot.urdf.xacro')
    rviz_cfg = os.path.join(pkg, 'rviz', 'robot_only.rviz')

    rsp = Node(package='robot_state_publisher', executable='robot_state_publisher',
               parameters=[{'robot_description': ParameterValue(
                   Command(['xacro ', xacro_file]), value_type=str)}])
    jsp = Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui')
    rviz = Node(package='rviz2', executable='rviz2', arguments=['-d', rviz_cfg],
                output='screen')
    return LaunchDescription([rsp, jsp, rviz])
