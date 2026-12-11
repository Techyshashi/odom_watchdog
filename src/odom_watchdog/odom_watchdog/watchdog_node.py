import math
import signal
import sys
import time

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import (
    QoSDurabilityPolicy,
    QoSHistoryPolicy,
    QoSReliabilityPolicy,
    QoSProfile,
)
from std_msgs.msg import String

from .watchdog_core import WatchdogCore


class WatchdogNode(Node):
    def __init__(self) -> None:
        super().__init__("odom_watchdog")
        self.declare_parameter("timeout_sec", 1.0)
        timeout_sec = self.get_parameter("timeout_sec").value
        if isinstance(timeout_sec, bool) or not isinstance(timeout_sec, (int, float)):
            raise ValueError("timeout_sec must be numeric")
        timeout_sec = float(timeout_sec)
        if not math.isfinite(timeout_sec) or timeout_sec <= 0:
            raise ValueError("timeout_sec must be finite and greater than zero")

        self.core = WatchdogCore(timeout_sec)
        self._last_logged_state: str | None = None

        reliable = QoSProfile(
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )
        self.subscription = self.create_subscription(
            Odometry, "/odom", self._odom_callback, reliable
        )
        self.publisher = self.create_publisher(String, "/odom_health", reliable)
        self.timer = self.create_timer(0.2, self._publish_health)
        self.get_logger().info("timeout_sec=%.3f" % timeout_sec)

    def _odom_callback(self, _msg: Odometry) -> None:
        self.core.on_message(time.monotonic_ns())

    def _publish_health(self) -> None:
        state = self.core.evaluate(time.monotonic_ns())
        msg = String()
        msg.data = state
        self.publisher.publish(msg)
        if state != self._last_logged_state:
            self.get_logger().info("state=%s" % state)
            self._last_logged_state = state


def main(args=None) -> int:
    rclpy.init(args=args)
    node = None
    try:
        node = WatchdogNode()
        rclpy.spin(node)
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as exc:
        print("watchdog_node error: %s" % exc, file=sys.stderr)
        return 1
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    sys.exit(main())
