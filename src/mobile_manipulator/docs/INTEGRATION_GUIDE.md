# Mobile Manipulator Integration Guide

## Overview

This repository provides a modular mobile manipulator system that can be integrated with your existing line follower system. The system consists of three main packages:

1. **mobile_base** - Differential drive mobile base
2. **robotic_arm** - Robotic arm with joint control
3. **mobile_manipulator** - Integration package

## Repository Structure

```
mobile_manipulator/
├── mobile_base/                 # Mobile base package
│   ├── launch/                  # Launch files for mobile base
│   ├── models/                  # Gazebo models
│   │   └── mobile_base/
│   ├── config/                  # Configuration files
│   └── package.xml
├── robotic_arm/                 # Robotic arm package
│   ├── launch/                  # Launch files for robotic arm
│   ├── models/                  # Gazebo models
│   │   └── simple_arm/
│   ├── config/                  # Configuration files
│   └── package.xml
├── mobile_manipulator/          # Integration package
│   ├── launch/                  # Combined system launch files
│   ├── models/                  # Combined models
│   │   └── mobile_manipulator/
│   ├── worlds/                  # World files
│   └── package.xml
├── docs/                        # Documentation
├── setup.sh                     # Linux setup script
├── setup.bat                    # Windows setup script
└── README.md
```

## Installation

### Prerequisites

- ROS2 Humble
- Gazebo
- Required ROS2 packages:
  ```bash
  sudo apt install ros-humble-gazebo-ros-pkgs
  sudo apt install ros-humble-gazebo-ros2-control
  sudo apt install ros-humble-controller-manager
  sudo apt install ros-humble-joint-trajectory-controller
  sudo apt install ros-humble-joint-state-broadcaster
  ```

### Setup

1. **Clone the repository:**
   ```bash
   cd ~/ros2_ws/src
   git clone <your-repo-url> mobile_manipulator
   ```

2. **Build the packages:**
   ```bash
   cd ~/ros2_ws
   colcon build --packages-select mobile_base robotic_arm mobile_manipulator
   source install/setup.bash
   ```

## Usage

### Basic System (Mobile Base + Arm)

Launch the basic mobile manipulator system:

```bash
ros2 launch mobile_manipulator basic_system.launch.py
```

This will:
- Start Gazebo with an empty world
- Spawn a mobile base
- Spawn a robotic arm
- Connect them together

### Integration with Line Follower

To integrate with your existing line follower system:

```bash
ros2 launch mobile_manipulator integrated_system.launch.py
```

This will:
- Use your existing line follower world
- Spawn the mobile manipulator
- Start the line follower node
- Allow coordinated movement and manipulation

## Customization

### Adding Different Arm Types

1. **Create new arm model:**
   ```bash
   # Copy and modify existing arm model
   cp -r robotic_arm/models/simple_arm robotic_arm/models/your_arm
   # Edit the SDF file for your arm configuration
   ```

2. **Update launch files:**
   ```python
   # In launch files, change the model path
   arguments=['-file', os.path.join(share, 'models', 'your_arm', 'model.sdf'),
              '-entity', 'your_arm']
   ```

### Adding Different Base Types

1. **Create new base model:**
   ```bash
   # Copy and modify existing base model
   cp -r mobile_base/models/mobile_base mobile_base/models/your_base
   # Edit the SDF file for your base configuration
   ```

2. **Update launch files accordingly**

### Custom World Integration

To use your own world:

1. **Copy your world file:**
   ```bash
   cp your_world.world mobile_manipulator/worlds/
   ```

2. **Update launch file:**
   ```python
   world = os.path.join(mobile_manipulator_share, 'worlds', 'your_world.world')
   ```

## ROS2 Topics

### Mobile Base Topics

- `/mobile_base/cmd_vel` - Velocity commands
- `/mobile_base/odom` - Odometry data
- `/mobile_base/joint_states` - Joint states

### Robotic Arm Topics

- `/simple_arm/joint_states` - Joint states
- `/simple_arm/joint_trajectory_controller/commands` - Trajectory commands

### Combined System Topics

- `/mobile_manipulator/cmd_vel` - Combined velocity commands
- `/mobile_manipulator/joint_states` - All joint states

## Control Examples

### Move Mobile Base

```bash
# Move forward
ros2 topic pub /mobile_base/cmd_vel geometry_msgs/msg/Twist "linear: {x: 0.5, y: 0.0, z: 0.0}
angular: {x: 0.0, y: 0.0, z: 0.0}"

# Turn left
ros2 topic pub /mobile_base/cmd_vel geometry_msgs/msg/Twist "linear: {x: 0.0, y: 0.0, z: 0.0}
angular: {x: 0.0, y: 0.0, z: 0.5}"
```

### Control Robotic Arm

```bash
# Send joint trajectory
ros2 topic pub /simple_arm/joint_trajectory_controller/commands trajectory_msgs/msg/JointTrajectory "
header:
  stamp: {sec: 0, nanosec: 0}
  frame_id: ''
joint_names: ['joint1', 'joint2', 'joint3', 'joint4']
points:
- positions: [0.5, -0.5, 0.0, 0.0]
  velocities: [0.0, 0.0, 0.0, 0.0]
  time_from_start: {sec: 2, nanosec: 0}"
```

## Troubleshooting

### Common Issues

1. **Models not found:**
   - Check `GAZEBO_MODEL_PATH` environment variable
   - Ensure models are properly installed

2. **Controllers not working:**
   - Check if `ros2_control` plugin is loaded
   - Verify controller configuration

3. **Integration issues:**
   - Ensure both systems use compatible coordinate frames
   - Check for topic name conflicts

### Debug Commands

```bash
# List all topics
ros2 topic list

# Check topic info
ros2 topic info /mobile_base/cmd_vel

# Monitor topics
ros2 topic echo /mobile_base/odom

# Check node info
ros2 node info /mobile_base
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

Apache-2.0 License
