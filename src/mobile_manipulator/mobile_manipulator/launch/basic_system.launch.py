#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Get package directories
    gazebo_ros_share = get_package_share_directory('gazebo_ros')
    follower_share = get_package_share_directory('follower')
    mobile_base_share = get_package_share_directory('mobile_base')
    robotic_arm_share = get_package_share_directory('robotic_arm')

    # World (reuse follower world)
    world = os.path.join(follower_share, 'worlds', 'new_track.world')

    # Ensure Gazebo can resolve all models (cross-platform pathsep)
    model_paths = [
        os.path.join(follower_share, 'models'),
        os.path.join(mobile_base_share, 'models'),
        os.path.join(robotic_arm_share, 'models'),
    ]
    existing = os.environ.get('GAZEBO_MODEL_PATH', '')
    if existing:
        model_paths.append(existing)
    set_models = SetEnvironmentVariable('GAZEBO_MODEL_PATH', os.pathsep.join(model_paths))

    # Launch Gazebo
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
        launch_arguments={'verbose': 'true'}.items(),
    )

    # Spawn mobile base
    mobile_base_sdf = os.path.join(mobile_base_share, 'models', 'mobile_base', 'model.sdf')
    spawn_mobile_base = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        output='screen',
        arguments=[
            '-file', mobile_base_sdf,
            '-entity', 'mobile_base',
            '-x', '0.0', '-y', '0.0', '-z', '0.1',
        ],
    )

    # Spawn robotic arm
    simple_arm_sdf = os.path.join(robotic_arm_share, 'models', 'simple_arm', 'model.sdf')
    spawn_arm = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        output='screen',
        arguments=[
            '-file', simple_arm_sdf,
            '-entity', 'simple_arm',
            '-x', '0.2', '-y', '0.0', '-z', '0.15',
        ],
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
