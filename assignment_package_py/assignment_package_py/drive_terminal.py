import select
import sys

from assignment_interfaces.srv import GetAverageVelocity
from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node


class TerminalDrive(Node):

    def __init__(self):
        super().__init__('drive_terminal')
        self.publisher = self.create_publisher(Twist, '/drive_command', 10)
        self.lin_vel = 0.0
        self.ang_vel = 0.0
        self.vel_history = []
        self.quit_req = False
        self.create_service(GetAverageVelocity, '/get_average_velocity', self.get_average_velocity)
        self.create_timer(0.1, self.command_pub)
        print('Enter: <linear velocity> <angular velocity> (example: 0.2 0.1, max: 1.0)')
        print('Enter 0 0 to stop, or q to quit.')
        self.show_vel_on_terminal()

    def set_velocity(self, linear_velocity, angular_velocity):
        self.lin_vel = linear_velocity
        self.ang_vel = angular_velocity

    def command_pub(self):
        self.read_input_user()
        command = Twist()
        command.linear.x = self.lin_vel
        command.angular.z = self.ang_vel
        self.publisher.publish(command)

    def read_input_user(self):
        readable, _, _ = select.select([sys.stdin], [], [], 0)
        if not readable:
            return

        values = sys.stdin.readline().strip()
        if values.lower() in ('q', 'quit', 'exit'):
            self.quit_req = True
            self.set_velocity(0.0, 0.0)
            return

        parts = values.split()
        try:
            if len(parts) != 2:
                raise ValueError
            linear_velocity, angular_velocity = map(float, parts)
        except ValueError:
            print('Too many inputs or wrong key.')
            self.show_vel_on_terminal()
            return

        self.set_velocity(linear_velocity, angular_velocity)
        self.vel_history.append((linear_velocity, angular_velocity))
        if len(self.vel_history) > 5:
            self.vel_history.pop(0)
        self.show_vel_on_terminal()

    def get_average_velocity(self, _request, response):
        response.sample_count = len(self.vel_history)
        if self.vel_history:
            response.average_linear_velocity = sum(
                item[0] for item in self.vel_history) / response.sample_count
            response.average_angular_velocity = sum(
                item[1] for item in self.vel_history) / response.sample_count
        else:
            response.average_linear_velocity = 0.0
            response.average_angular_velocity = 0.0
        return response

    @staticmethod
    def show_vel_on_terminal():
        print('linear angular > ', end='', flush=True)

    @property
    def quit_requested(self):
        return self.quit_req

    def stop(self):
        self.set_velocity(0.0, 0.0)
        command = Twist()
        self.publisher.publish(command)


def main(args=None):
    rclpy.init(args=args)
    node = TerminalDrive()
    try:
        while rclpy.ok() and not node.quit_requested:
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
