import os
import signal
import subprocess
import threading
import time

import pytest
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import (
    QoSDurabilityPolicy,
    QoSHistoryPolicy,
    QoSReliabilityPolicy,
    QoSProfile,
)
from std_msgs.msg import String

DISCOVERY_TIMEOUT = 10.0
HEALTH_PERIOD = 0.2
JITTER_MARGIN = 0.15


class HealthRecorder:
    def __init__(self, node: Node) -> None:
        self._lock = threading.Lock()
        self._observations: list[tuple[float, str]] = []
        reliable = QoSProfile(
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )
        node.create_subscription(
            String, "/odom_health", self._callback, reliable
        )

    def _callback(self, msg: String) -> None:
        with self._lock:
            self._observations.append((time.monotonic(), msg.data))

    def observations_since(self, since: float) -> list[tuple[float, str]]:
        with self._lock:
            return [(t, s) for t, s in self._observations if t >= since]


class ProcessManager:
    def __init__(self) -> None:
        self.processes: list[subprocess.Popen] = []

    def start_watchdog(self, timeout_sec: float, domain_id: int) -> subprocess.Popen:
        env = os.environ.copy()
        env["ROS_DOMAIN_ID"] = str(domain_id)
        env["ROS_LOCALHOST_ONLY"] = "1"
        process = subprocess.Popen(
            [
                "ros2", "run", "odom_watchdog", "watchdog_node",
                "--ros-args", "-p", "timeout_sec:=%.3f" % timeout_sec,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
            start_new_session=True,
        )
        self.processes.append(process)
        return process

    def stop_all(self) -> None:
        for process in self.processes:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGINT)
        deadline = time.monotonic() + 2.0
        for process in self.processes:
            while process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.05)
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
        deadline = time.monotonic() + 2.0
        for process in self.processes:
            while process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.05)
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=2.0)
        self.processes.clear()


def wait_for_discovery(test_node: Node, timeout: float = DISCOVERY_TIMEOUT) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        publishers = test_node.count_publishers("/odom_health")
        subscribers = test_node.count_subscribers("/odom")
        if publishers >= 1 and subscribers >= 1:
            return
        time.sleep(0.05)
    raise AssertionError(
        "DISCOVERY timeout: publishers(/odom_health)=%d subscribers(/odom)=%d"
        % (test_node.count_publishers("/odom_health"), test_node.count_subscribers("/odom"))
    )


def wait_for_state(
    recorder: HealthRecorder, state: str, since: float, timeout: float
) -> tuple[float, str]:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        observations = recorder.observations_since(since)
        for observation in observations:
            if observation[1] == state:
                return observation
        time.sleep(0.02)
    observed = recorder.observations_since(since)
    raise AssertionError(
        "EXPECTED: %s OBSERVED: %s" % (state, observed)
    )


def assert_never(
    recorder: HealthRecorder, state: str, since: float, until: float
) -> None:
    observations = recorder.observations_since(since)
    violating = [item for item in observations if item[0] <= until and item[1] == state]
    if violating:
        raise AssertionError(
            "EXPECTED: never %s OBSERVED: %s" % (state, violating)
        )


@pytest.fixture
def ros_harness(request):
    domain_id = 100 + (abs(hash(request.node.name)) % 100)
    os.environ["ROS_DOMAIN_ID"] = str(domain_id)
    os.environ["ROS_LOCALHOST_ONLY"] = "1"
    rclpy.init()
    node = rclpy.create_node("integration_harness")
    recorder = HealthRecorder(node)
    executor = SingleThreadedExecutor()
    executor.add_node(node)
    spinning = threading.Thread(target=executor.spin, daemon=True)
    spinning.start()
    processes = ProcessManager()
    yield node, recorder, processes, executor, domain_id
    processes.stop_all()
    executor.remove_node(node)
    executor.shutdown()
    spinning.join(timeout=2.0)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
