#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Packages share dirs
    follower_share = get_package_share_directory('follower')
    franka_share = get_package_share_directory('franka_description')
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

    # Spawn Panda arm (Franka Emika) - using direct URDF file
    urdf_file = os.path.join(franka_share, 'robots', 'panda_r2.urdf')
    
    # Robot state publisher for Panda
    panda_state_pub = Node(
        package='robot_state_publisher', 
        executable='robot_state_publisher', 
        name='panda_state_publisher',
        output='screen',
        parameters=[{'robot_description': open(urdf_file, 'r').read(), 'use_sim_time': True}],
    )
    
    # Spawn Panda in Gazebo (with delay to ensure Gazebo is ready)
    spawn_panda = Node(
        package='gazebo_ros', 
        executable='spawn_entity.py', 
        output='screen',
        arguments=['-file', urdf_file, '-entity', 'panda', '-x', '0.0', '-y', '0.0', '-z', '0.0']
    )

    # Start the follower node (custom turtlebot is spawned via the world include)
    follower_node = Node(
        package='follower', executable='follower_node', name='follower', output='screen'
    )

    # Add longer delay to ensure Gazebo is fully ready before spawning Panda
    delayed_spawn = TimerAction(period=10.0, actions=[spawn_panda])
    delayed_follower = TimerAction(period=12.0, actions=[follower_node])

    return LaunchDescription([
        set_tb3,
        set_models,
        gzserver,
        gzclient,
        panda_state_pub,
        delayed_spawn,
        delayed_follower,
    ])