#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Get package directories
    follower_share = get_package_share_directory('follower')
    gazebo_ros_share = get_package_share_directory('gazebo_ros')

    # Use the working line follower world
    world = os.path.join(follower_share, 'worlds', 'new_track.world')

    # Set environment variables
    set_models = SetEnvironmentVariable(
        'GAZEBO_MODEL_PATH',
        f"{os.path.join(follower_share, 'models')}:$GAZEBO_MODEL_PATH"
    )

    # Launch Gazebo with the working world
    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_share, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world}.items(),
    )

    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_share, 'launch', 'gzclient.launch.py')
        ),
    )

    # Spawn mobile base using the working custom_turtlebot model
    spawn_mobile_base = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        output='screen',
        arguments=['-entity', 'mobile_base',
                   '-model', 'custom_turtlebot',
                   '-x', '1.0', '-y', '0.0', '-z', '0.1']
    )

    # Spawn robotic arm using a simple box for now
    spawn_arm = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        output='screen',
        arguments=['-entity', 'simple_arm',
                   '-model', 'box',
                   '-x', '0.0', '-y', '0.0', '-z', '0.5']
    )

    # Add delays to ensure proper spawning
    delayed_spawn_base = TimerAction(period=3.0, actions=[spawn_mobile_base])
    delayed_spawn_arm = TimerAction(period=5.0, actions=[spawn_arm])

    return LaunchDescription([
        set_models,
        gzserver,
        gzclient,
        delayed_spawn_base,
        delayed_spawn_arm,
    ])
