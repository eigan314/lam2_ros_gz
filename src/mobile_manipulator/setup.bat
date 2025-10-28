@echo off
REM Mobile Manipulator Setup Script for Windows

echo Setting up Mobile Manipulator System...

REM Check if we're in a ROS2 workspace
if not exist "install\setup.bash" (
    echo Error: This script must be run from a ROS2 workspace root
    echo Please run: cd C:\path\to\ros2_ws && setup.bat
    pause
    exit /b 1
)

REM Build the packages
echo Building mobile manipulator packages...
colcon build --packages-select mobile_base robotic_arm mobile_manipulator

if %errorlevel% equ 0 (
    echo Build successful!
    echo.
    echo To use the system:
    echo 1. Source the workspace: source install/setup.bash
    echo 2. Launch basic system: ros2 launch mobile_manipulator basic_system.launch.py
    echo 3. Launch with line follower: ros2 launch mobile_manipulator integrated_system.launch.py
    echo.
    echo Note: Make sure you have the 'follower' package in your workspace for integration.
) else (
    echo Build failed! Please check the error messages above.
    pause
    exit /b 1
)

pause
