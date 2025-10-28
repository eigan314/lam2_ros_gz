# Mobile Manipulator System

A modular ROS2 package for mobile base + robotic arm systems that can be integrated with existing worlds and applications.

## Repository Structure

```
mobile_manipulator/
├── mobile_base/                 # Mobile base package
│   ├── launch/
│   ├── models/
│   ├── config/
│   └── package.xml
├── robotic_arm/                 # Robotic arm package
│   ├── launch/
│   ├── models/
│   ├── config/
│   └── package.xml
├── mobile_manipulator/          # Integration package
│   ├── launch/
│   ├── config/
│   └── package.xml
├── worlds/                      # Shared world files
├── docs/                        # Documentation
└── examples/                    # Example configurations
```

## Features

- **Modular Design**: Separate packages for mobile base and robotic arm
- **Easy Integration**: Can be integrated with existing worlds
- **Multiple Configurations**: Different arm types and base configurations
- **ROS2 Control**: Full joint control and trajectory planning
- **Gazebo Integration**: Complete simulation support

## Quick Start

### 1. Clone and Build
```bash
cd ~/ros2_ws/src
git clone <your-repo-url> mobile_manipulator
cd ~/ros2_ws
colcon build --packages-select mobile_base robotic_arm mobile_manipulator
```

### 2. Launch Basic System
```bash
ros2 launch mobile_manipulator basic_system.launch.py
```

### 3. Launch with Line Follower Integration
```bash
ros2 launch mobile_manipulator integrated_system.launch.py
```

## Packages

### mobile_base
- Differential drive mobile base
- Multiple base configurations (TurtleBot3, custom)
- Navigation and control interfaces

### robotic_arm
- Multiple arm configurations (Panda, UR5, custom)
- Joint control and trajectory planning
- End-effector control

### mobile_manipulator
- Integration package
- Combined system launch files
- Coordination between base and arm

## Integration with Line Follower

This system can be integrated with your existing line follower by:
1. Using the same world file
2. Adding the mobile manipulator to the world
3. Coordinating between line following and manipulation tasks
