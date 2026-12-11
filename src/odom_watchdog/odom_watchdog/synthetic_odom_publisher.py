import argparse
import sys

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import (
    QoSDurabilityPolicy,
    QoSHistoryPolicy,
    QoSReliabilityPolicy,
    QoSProfile,
)


class SyntheticOdomPublisher(Node):
    def __init__(self, rate_hz: float = 20.0) -> None:
        super().__init__("synthetic_odom_publisher")
        if rate_hz <= 0:
            raise ValueError("rate_hz must be greater than zero")
        reliable = QoSProfile(
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )
        self.publisher = self.create_publisher(Odometry, "/odom", reliable)
        self._publishing = True
        self._timer = self.create_timer(1.0 / rate_hz, self._publish)

    def start(self) -> None:
        self._publishing = True

    def pause(self) -> None:
        self._publishing = False

    def resume(self) -> None:
        self._publishing = True

    def stop(self) -> None:
        self._publishing = False

    def _publish(self) -> None:
        if not self._publishing:
            return
        msg = Odometry()
        msg.header.stamp.sec = 0
        msg.header.stamp.nanosec = 0
        msg.header.frame_id = "odom"
        msg.child_frame_id = "base_link"
        self.publisher.publish(msg)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Publish simulated odometry")
    parser.add_argument("--rate-hz", type=float, default=20.0)
    parser.add_argument("--duration", type=float, default=None)
    return parser


def main(args=None) -> int:
    parser = create_parser()
    cli_args = parser.parse_args(args)
    rclpy.init(args=args)
    node = None
    try:
        node = SyntheticOdomPublisher(cli_args.rate_hz)
        if cli_args.duration is None:
            rclpy.spin(node)
        else:
            import time

            deadline = time.monotonic() + cli_args.duration
            while rclpy.ok() and time.monotonic() < deadline:
                rclpy.spin_once(node, timeout_sec=0.1)
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as exc:
        print("synthetic_odom_publisher error: %s" % exc, file=sys.stderr)
        return 1
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    sys.exit(main())
