#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    world_arg = DeclareLaunchArgument(
        'world', default_value='new_track.world',
        description='World file name installed in follower share directory')

    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time', default_value='true',
        description='Use simulation (Gazebo) clock if true')

    pkg_follower = get_package_share_directory('follower')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    pkg_tb3_gazebo = get_package_share_directory('turtlebot3_gazebo')

    world = LaunchConfiguration('world')
    world_path = [pkg_follower, '/', world]

    # Ensure Gazebo can find our custom models and TB3 model selection is set
    set_turtlebot_model = SetEnvironmentVariable('TURTLEBOT3_MODEL', 'waffle')
    
    # Add our models to existing GAZEBO_MODEL_PATH
    existing_model_path = os.environ.get('GAZEBO_MODEL_PATH', '')
    custom_models = os.path.join(pkg_follower, 'models')
    if existing_model_path:
        full_model_path = f"{existing_model_path}:{custom_models}"
    else:
        full_model_path = custom_models
    
    set_gazebo_models = SetEnvironmentVariable('GAZEBO_MODEL_PATH', full_model_path)

    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world_path}.items(),
    )

    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        )
    )

    robot_state_pub = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_tb3_gazebo, 'launch', 'robot_state_publisher.launch.py')
        ),
        launch_arguments={'use_sim_time': LaunchConfiguration('use_sim_time')}.items(),
    )

    follower_node = Node(
        package='follower',
        executable='follower_node',
        name='follower',
        output='screen'
    )

    return LaunchDescription([
        world_arg,
        use_sim_time_arg,
        set_turtlebot_model,
        set_gazebo_models,
        gzserver,
        gzclient,
        robot_state_pub,
        follower_node,
    ])

