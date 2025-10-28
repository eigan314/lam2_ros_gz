# LAM2 ROS2 Workspace

A comprehensive ROS2 workspace containing mobile manipulator systems and line following capabilities for robotics applications.

## Overview

This repository contains a complete ROS2 workspace with two main packages:
- **follower**: A line-following robot system with camera-based navigation
- **mobile_manipulator**: A modular mobile manipulator system with mobile base and robotic arm components

## Repository Structure

```
lam_ros2_ws/
├── src/
│   ├── follower/                     # Line following robot package
│   │   ├── follower/                 # Python nodes
│   │   ├── launch/                   # Launch files
│   │   ├── models/                   # Gazebo models
│   │   │   ├── custom_turtlebot/     # Custom robot model
│   │   │   ├── gates/               # Track gates
│   │   │   ├── screen/              # Display screen
│   │   │   └── track2/              # Track model
│   │   ├── worlds/                   # Gazebo world files
│   │   └── package.xml
│   └── mobile_manipulator/           # Mobile manipulator system
│       ├── mobile_base/              # Mobile base package
│       ├── robotic_arm/              # Robotic arm package
│       ├── mobile_manipulator/       # Integration package
│       ├── docs/                     # Documentation
│       └── setup scripts
├── build/                            # Build artifacts
├── install/                          # Installed packages
├── log/                              # Build logs
└── README.md
```

## Packages

### Follower Package

A differential drive robot system that follows a Robotrace track using camera-based navigation.

**Features:**
- Camera-based line detection and following
- Custom TurtleBot3 model with LDS sensor
- Track environment with gates and obstacles
- Multiple launch configurations

**Launch Files:**
- `bringup.launch.py` - Basic follower system
- `new_track.launch.py` - Track environment
- `panda_and_follower.launch.py` - Integrated with Panda arm
- `simple_panda_follower.launch.py` - Simplified integration

**Models:**
- Custom TurtleBot3 with differential drive
- Track gates and obstacles
- Display screen for visualization

### Mobile Manipulator Package

A modular system combining mobile base and robotic arm capabilities.

**Components:**

#### Mobile Base (`mobile_base`)
- Differential drive mobile base
- Navigation and control interfaces
- Multiple base configurations

#### Robotic Arm (`robotic_arm`)
- Multiple arm configurations (Panda, UR5, custom)
- Joint control and trajectory planning
- End-effector control

#### Integration (`mobile_manipulator`)
- Combined system launch files
- Integration with existing worlds
- Modular design for easy customization

**Launch Files:**
- `basic_system.launch.py` - Basic mobile manipulator
- `integrated_system.launch.py` - With line follower integration
- `simple_basic_system.launch.py` - Simplified configuration

## Prerequisites

- ROS2 Humble
- Gazebo
- Python 3.8+

### Required ROS2 Packages

```bash
sudo apt install ros-humble-gazebo-ros-pkgs
sudo apt install ros-humble-gazebo-ros2-control
sudo apt install ros-humble-controller-manager
sudo apt install ros-humble-joint-trajectory-controller
sudo apt install ros-humble-joint-state-broadcaster
sudo apt install ros-humble-turtlebot3-gazebo
```

## Installation

### 1. Clone Repository

```bash
cd ~/ros2_ws/src
git clone https://github.com/eigan314/lam2_ros_gz.git
cd ~/ros2_ws
```

### 2. Build Workspace

```bash
colcon build
source install/setup.bash
```

### 3. Setup Environment

For TurtleBot3 (if using follower package):
```bash
echo 'export TURTLEBOT3_MODEL=waffle_pi' >> ~/.bashrc
source ~/.bashrc
```

## Usage

### Line Following Robot

Launch the basic follower system:
```bash
ros2 launch follower bringup.launch.py
```

Launch with track environment:
```bash
ros2 launch follower new_track.launch.py
```

### Mobile Manipulator

Launch basic mobile manipulator:
```bash
ros2 launch mobile_manipulator basic_system.launch.py
```

Launch integrated system with line follower:
```bash
ros2 launch mobile_manipulator integrated_system.launch.py
```

### Combined System

Launch follower with Panda arm integration:
```bash
ros2 launch follower panda_and_follower.launch.py
```

## Configuration

### Robot Models

The repository includes several robot models:
- Custom TurtleBot3 with LDS sensor
- Panda robotic arm
- UR5 robotic arm
- Custom mobile base configurations

### World Files

- Track environment with gates and obstacles
- Empty world for testing
- Custom environments for specific applications

## Development

### Adding New Models

1. Place model files in appropriate `models/` directory
2. Update launch files to reference new models
3. Rebuild workspace: `colcon build`

### Customizing Launch Files

Launch files are located in each package's `launch/` directory and can be modified to:
- Change robot models
- Adjust simulation parameters
- Add additional nodes or configurations

### Integration

The modular design allows easy integration of:
- Different robot platforms
- Custom sensors and actuators
- Additional navigation algorithms
- New manipulation capabilities

## Troubleshooting

### Common Issues

1. **Gazebo not launching**: Ensure Gazebo is properly installed and ROS2 environment is sourced
2. **Model not found**: Check that model paths are correct in launch files
3. **Controller errors**: Verify that required ROS2 control packages are installed

### Build Issues

If build fails:
```bash
# Clean build
rm -rf build/ install/ log/
colcon build --packages-up-to <package_name>
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Acknowledgments

This project builds upon the ROS2 ecosystem and integrates various robotics packages for educational and research purposes.
