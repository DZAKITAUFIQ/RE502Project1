import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg = get_package_share_directory('robot_lapangan')
    gz_share = get_package_share_directory('ros_gz_sim')
    xacro_file = os.path.join(pkg, 'urdf', 'robot.urdf.xacro')
    world = os.path.join(pkg, 'worlds', 'lapangan.sdf')
    sim = {'use_sim_time': True}

    gz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gz_share, 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': f'-r {world}'}.items())

    rsp = Node(package='robot_state_publisher', executable='robot_state_publisher',
               parameters=[{'robot_description': ParameterValue(
                   Command(['xacro ', xacro_file]), value_type=str), **sim}])

    spawn = Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-world', 'lapangan', '-topic', 'robot_description',
                            '-name', 'robot', '-x', '0.55', '-y', '-0.33',
                            '-z', '0.0', '-Y', '1.5708'])

    bridge = Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
                  parameters=[sim],
                  arguments=[
                      '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                      '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
                      '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                      '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
                      '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU',
                      '/overhead_camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
                      '/led_blue/cmd_pos@std_msgs/msg/Float64]gz.msgs.Double',
                      '/led_green/cmd_pos@std_msgs/msg/Float64]gz.msgs.Double',
                  ])

    return LaunchDescription([gz, rsp, spawn, bridge])
