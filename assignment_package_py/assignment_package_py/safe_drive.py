import math
import time

from assignment_interfaces.msg import ObstacleInfo
from assignment_interfaces.srv import SetSafetyThreshold
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class SafeDrive(Node):

    def __init__(self):
        super().__init__('safe_drive')
        self.threshold = 0.75
        self.map_min_x = -7.5
        self.map_max_x = 12.5
        self.map_min_y = -12.5
        self.map_max_y = 7.5
        self.margin = 1.0
        self.latest_dist = 100.0
        self.latest_direction = 'none'
        self.turning = False
        self.obstacle_handling = False
        self.map_edge_handling = False
        self.lin_vel = 0.0
        self.ang_vel = 0.0
        self.turn_speed = 1.0
        self.turn_duration = 3.15
        self.turn_start = None

        self.cmd_publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.obstacle_publisher = self.create_publisher(ObstacleInfo, '/obstacle_status', 10)

        self.create_subscription(Twist, '/drive_command', self.command_callback, 10)
        self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.create_subscription(Odometry, '/odom', self.odometry_callback, 10)
        self.create_service(SetSafetyThreshold, '/set_threshold', self.set_threshold_callback)

        self.create_timer(0.1, self.control_callback)

        if self.threshold <= 0.0:
            raise ValueError('Threshold must be a positive finite value')

    def command_callback(self, command):
        self.lin_vel = command.linear.x
        self.ang_vel = command.angular.z

    def scan_callback(self, scan):
        closest_distance = 100.0
        closest_angle = None

        for index, distance in enumerate(scan.ranges):
            if (scan.range_min <= distance <= scan.range_max and distance < closest_distance):
                closest_distance = distance
                closest_angle = scan.angle_min + index * scan.angle_increment

        self.latest_dist = closest_distance
        self.latest_direction = self.direction_for_angle(closest_angle)
        self.check_scan_threshold(closest_distance)
        self.publish_obstacle_status()

    def odometry_callback(self, odometry):
        position = odometry.pose.pose.position
        near_map_edge = (
            position.x <= self.map_min_x + self.margin or
            position.x >= self.map_max_x - self.margin or
            position.y <= self.map_min_y + self.margin or
            position.y >= self.map_max_y - self.margin
        )

        if near_map_edge:
            if not self.map_edge_handling:
                self.map_edge_handling = True
                self.start_turn()
        else:
            self.map_edge_handling = False

    @staticmethod
    def direction_for_angle(angle):
        if angle is None:
            return 'none'
        if angle > math.pi / 6.0:
            return 'left'
        if angle < -math.pi / 6.0:
            return 'right'
        return 'front'

    def publish_obstacle_status(self):
        status = ObstacleInfo()
        status.distance = self.latest_dist
        status.direction = self.latest_direction
        status.threshold = self.threshold
        self.obstacle_publisher.publish(status)

    def check_scan_threshold(self, distance):
        if distance < self.threshold:
            if not self.obstacle_handling and not self.turning:
                self.obstacle_handling = True
                self.start_turn()
            return

        if not self.turning:
            self.obstacle_handling = False

    def start_turn(self):
        if self.turning:
            return
        self.turning = True
        self.turn_start = time.time()
        self.pub_stop()

    def set_threshold_callback(self, request, response):
        if request.threshold <= 0.0:
            response.success = False
            response.message = 'Threshold must be a positive finite value'
            return response

        self.threshold = request.threshold
        self.check_scan_threshold(self.latest_dist)
        self.publish_obstacle_status()
        response.success = True
        response.message = 'Threshold set to {:.2f} m'.format(
            self.threshold)
        self.get_logger().info(response.message)
        return response

    def control_callback(self):
        if self.turning:
            if time.time() - self.turn_start >= self.turn_duration:
                self.turning = False
            else:
                command = Twist()
                command.angular.z = self.turn_speed
                self.cmd_publisher.publish(command)
                return

        command = Twist()
        command.linear.x = self.lin_vel
        command.angular.z = self.ang_vel
        self.cmd_publisher.publish(command)

    def pub_stop(self):
        self.cmd_publisher.publish(Twist())


def main(args=None):
    rclpy.init(args=args)
    node = SafeDrive()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.pub_stop()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
