# assignment_package_py Package

Python ROS 2 package containing two nodes for the interactive terminal teleoperation and obstacle avoidance algorithm and map-edge safety.

## Nodes

### `safe_drive`

Acts as a safety node between the user's velocity commands input and the simulated robot, monitoring laser scans and odometry to prevent collisions with obstacles and leaving the map boundaries.

**Behavior:**
- Forwards the latest `/drive_command` velocities to `/cmd_vel` at a `0.1` s timer rate when the path is clear.
- Scans `/scan` data to find the closest valid obstacle distance and classifies its direction into sectors: `left`, `right`, `front` or `none` (no valid range).
- Checks `/odom` position to monitor that robot's position is inside the map with a `1.0` m safety margin.
- When an obstacle is closer than the active threshold (default `0.75` m) or the robot enters the map-edge margin, it publishes a stop command and executes a recovery turn at `1.0` rad/s for `3.15` s (approx. 180° turn) before resuming the latest `/drive_command`.
- Continuously reports the closest obstacle status on `/obstacle_status` and exposes `/set_threshold` to update the safety threshold at runtime (must be positive and finite).

**Topics, Services, and Custom Messages:**
- **Subscribes:**
  - `/drive_command` (`geometry_msgs/msg/Twist`): User's linear and angular velocities from `drive_terminal`.
  - `/scan` (`sensor_msgs/msg/LaserScan`): Laser range measurements for obstacle detection.
  - `/odom` (`nav_msgs/msg/Odometry`): Robot position on the map.
- **Publishes:**
  - `/cmd_vel` (`geometry_msgs/msg/Twist`): Safety-checked velocity command sent to the simulation.
  - `/obstacle_status` (`assignment_interfaces/msg/ObstacleInfo`): Closest obstacle distance, direction sector, and active threshold.
- **Provides Service:**
  - `/set_threshold` (`assignment_interfaces/srv/SetSafetyThreshold`): Dynamically updates the obstacle safety threshold.

---

### `drive_terminal`

Provides an interactive command-line interface for sending linear and angular velocity commands to the robot.

**Behavior:**
- Reads `<linear_velocity> <angular_velocity>` from standard input (`stdin`).
- Publishes the active velocity command continuously on `/drive_command`.
- Stores the last 5 valid velocity inputs entered by the user to compute running averages.
- Entering `0 0` stops the robot; entering `q`, `quit`, or `exit` publishes a zero velocity command and shuts down the node.
- Must be run in a dedicated interactive terminal.

**Topics, Services, and Custom Messages:**
- **Publishes:**
  - `/drive_command` (`geometry_msgs/msg/Twist`): User's linear (`x`) and angular (`z`) velocity.
- **Provides Service:**
  - `/get_average_velocity` (`assignment_interfaces/srv/GetAverageVelocity`): Returns the average linear velocity, average angular velocity, and `sample_count` (up to 5) from recent terminal inputs.

Example service calls:

```bash
ros2 service call /set_threshold assignment_interfaces/srv/SetSafetyThreshold "{threshold: 0.5}"
ros2 service call /get_average_velocity assignment_interfaces/srv/GetAverageVelocity "{}"
```