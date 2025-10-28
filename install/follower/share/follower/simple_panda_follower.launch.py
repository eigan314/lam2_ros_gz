#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Packages share dirs
    follower_share = get_package_share_directory('follower')
    gazebo_ros_share = get_package_share_directory('gazebo_ros')

    # World from follower package
    world = os.path.join(follower_share, 'worlds', 'new_track.world')

    set_tb3 = SetEnvironmentVariable('TURTLEBOT3_MODEL', 'waffle')
    # Ensure Gazebo can resolve follower models (Track2, custom_turtlebot)
    model_path = f"{os.path.join(follower_share, 'models')}:$GAZEBO_MODEL_PATH"
    set_models = SetEnvironmentVariable('GAZEBO_MODEL_PATH', model_path)

    # Bring up Gazebo server/client with the follower world
    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_ros_share, 'launch', 'gzserver.launch.py')),
        launch_arguments={'world': world}.items(),
    )
    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_ros_share, 'launch', 'gzclient.launch.py')),
    )

    # Start the follower node (custom turtlebot is spawned via the world include)
    follower_node = Node(
        package='follower', executable='follower_node', name='follower', output='screen'
    )

    return LaunchDescription([
        set_tb3,
        set_models,
        gzserver,
        gzclient,
        follower_node,
    ])
