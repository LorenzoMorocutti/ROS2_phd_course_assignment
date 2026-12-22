# Assignment ROS 2

This repository contains two custom ROS 2 packages for driving a simulated robot from the terminal and handling basic obstacle avoidance and map-edge safety.

## Packages

- **assignment_package_py** — Python nodes (`safe_drive`, `drive_terminal`) for safety filtering, terminal velocity input, and runtime services.
- **assignment_interfaces** — Custom message (`ObstacleInfo.msg`) and service (`SetSafetyThreshold.srv`, `GetAverageVelocity.srv`) definitions.

## How to run

Requires an external ROS 2 simulation (not included in this repository), possible to find at: [`bme_gazebo_sensors`](https://github.com/CarmineD8/bme_gazebo_sensors), providing `/scan` and `/odom` and accepting commands through `/cmd_vel`.

1. Build and source your workspace:
   ```bash
   colcon build
   source install/local_setup.bash

2. Start the simulation environment:
    ```bash
    ros2 launch bme_gazebo_sensors spawn_robot.launch.py

3. Start the safety node (in a new sourced terminal):
    ```bash
    ros2 run assignment_package_py safe_drive

4. Start the interactive terminal driver (in a new sourced terminal) that will be the terminal the user will interact with:
    ```bash
    ros2 run assignment_package_py drive_terminal

The overall architecture produces by `rqt_graph` is: ![architecture diagram](/root/ROS2_phd_course_assignment/architecture.png)