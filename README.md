# Assignment ROS 2

This repository contains two custom ROS 2 packages for driving a simulated robot from the terminal and handling basic obstacle and map-edge safety.

## Packages

- [`assignment_package_py`](assignment_package_py/README.md) — Python nodes (`safe_drive`, `drive_terminal`) for safety filtering, terminal velocity input, and runtime services.
- [`assignment_interfaces`](assignment_interfaces/README.md) — Custom message (`ObstacleInfo`) and service (`SetSafetyThreshold`, `GetAverageVelocity`) definitions.

## Quick Start

Requires an external ROS 2 simulation (not included in this repository), such as [`bme_gazebo_sensors`](https://github.com/CarmineD8/bme_gazebo_sensors), providing `/scan` and `/odom` and consuming `/cmd_vel`.

1. Build and source your workspace:
   ```bash
   colcon build
   source install/setup.bash

2. Start the simulation environment:
`ros2 launch bme_gazebo_sensors spawn_robot.launch.py`

3. Start the safety node (in a new sourced terminal):
`ros2 run assignment_package_py safe_drive`

4. Start the interactive terminal driver (in a new sourced terminal):
`ros2 run assignment_package_py drive_terminal`