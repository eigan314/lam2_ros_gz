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
    mobile_manipulator_share = get_package_share_directory('mobile_manipulator')
    mobile_base_share = get_package_share_directory('mobile_base')
    robotic_arm_share = get_package_share_directory('robotic_arm')
    gazebo_ros_share = get_package_share_directory('gazebo_ros')
    follower_share = get_package_share_directory('follower')

    # Use the line follower world
    world = os.path.join(follower_share, 'worlds', 'new_track.world')

    # Ensure Gazebo can resolve all models used by the composite and world
    model_paths = [
        os.path.join(mobile_manipulator_share, 'models'),
        os.path.join(robotic_arm_share, 'models'),
        os.path.join(follower_share, 'models'),
    ]
    existing = os.environ.get('GAZEBO_MODEL_PATH', '')
    if existing:
        model_paths.append(existing)
    set_models = SetEnvironmentVariable('GAZEBO_MODEL_PATH', os.pathsep.join(model_paths))
    
    # Set additional environment variables for stability
    set_physics = SetEnvironmentVariable('GAZEBO_PHYSICS_ENGINE', 'ode')
    set_verbose = SetEnvironmentVariable('GAZEBO_VERBOSE', 'false')

    # Launch Gazebo server using the standard launch file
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

    # Resolve path to composite SDF and pre-check existence
    mobile_manipulator_sdf = os.path.join(
        mobile_manipulator_share, 'models', 'mobile_manipulator', 'model.sdf'
    )

    spawn_mobile_manipulator = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        output='screen',
        arguments=[
            '-file', mobile_manipulator_sdf,
            '-entity', 'mobile_manipulator',
            '-x', '0.0', '-y', '0.0', '-z', '0.1',
        ],
    )

    # Add delay to ensure proper spawning
    delayed_spawn = TimerAction(period=5.0, actions=[spawn_mobile_manipulator])

    # If SDF missing, just skip spawn
    if not os.path.exists(mobile_manipulator_sdf):
        return LaunchDescription([
            set_models,
            gzserver,
            gzclient,
        ])

    return LaunchDescription([
        set_models,
        set_physics,
        set_verbose,
        gzserver,
        gzclient,
        delayed_spawn,
    ])
