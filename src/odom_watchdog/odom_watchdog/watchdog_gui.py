import os
import signal
import subprocess
import sys
import threading
import time

import rclpy
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QApplication,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from rclpy.executors import ExternalShutdownException, SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import (
    QoSDurabilityPolicy,
    QoSHistoryPolicy,
    QoSReliabilityPolicy,
    QoSProfile,
)
from std_msgs.msg import String


STATE_COLORS = {
    "WAITING": "#d97706",
    "OK": "#16a34a",
    "STALE": "#dc2626",
    "UNKNOWN": "#64748b",
}


class HealthNode(Node):
    def __init__(self, status_callback) -> None:
        super().__init__("odom_watchdog_gui")
        self._status_callback = status_callback
        qos = QoSProfile(
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )
        self.create_subscription(
            String,
            "/odom_health",
            self._health_callback,
            qos,
        )

    def _health_callback(self, msg: String) -> None:
        self._status_callback(msg.data)


class ProcessManager:
    def __init__(self) -> None:
        self._watchdog: subprocess.Popen | None = None
        self._publisher: subprocess.Popen | None = None

    def start_watchdog(self, timeout_sec: float) -> None:
        self.stop_watchdog()
        self._watchdog = subprocess.Popen(
            [
                "ros2",
                "run",
                "odom_watchdog",
                "watchdog_node",
                "--ros-args",
                "-p",
                "timeout_sec:=%.3f" % timeout_sec,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )

    def stop_watchdog(self) -> None:
        self._stop_process("_watchdog")

    def start_publisher(self) -> None:
        self.stop_publisher()
        self._publisher = subprocess.Popen(
            ["ros2", "run", "odom_watchdog", "synthetic_odom_publisher"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )

    def stop_publisher(self) -> None:
        self._stop_process("_publisher")

    def stop_all(self) -> None:
        self.stop_publisher()
        self.stop_watchdog()

    def _stop_process(self, attribute: str) -> None:
        process = getattr(self, attribute)
        if process is None:
            return
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGINT)
            try:
                process.wait(timeout=1.5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=1.5)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=2.0)
        setattr(self, attribute, None)


class WatchdogWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ROS 2 Odometry Watchdog")
        self.resize(720, 520)

        self._processes = ProcessManager()
        self._health_node: HealthNode | None = None
        self._executor: SingleThreadedExecutor | None = None
        self._ros_thread: threading.Thread | None = None
        self._last_state = "UNKNOWN"

        central = QWidget()
        layout = QVBoxLayout(central)

        title = QLabel("Odometry Health Monitor")
        title.setFont(QFont("Sans Serif", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.status_label = QLabel("UNKNOWN")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFixedHeight(110)
        self.status_label.setFont(QFont("Sans Serif", 36, QFont.Bold))
        self.status_label.setStyleSheet(
            "border-radius: 12px; color: white; background: #64748b;"
        )
        layout.addWidget(self.status_label)

        form = QFormLayout()
        self.timeout_edit = QLineEdit("1.0")
        form.addRow("Timeout (seconds):", self.timeout_edit)
        layout.addLayout(form)

        controls = QHBoxLayout()
        self.watchdog_button = QPushButton("Start Watchdog")
        self.publisher_button = QPushButton("Start Publisher")
        self.stop_publisher_button = QPushButton("Stop Publisher")
        self.stop_button = QPushButton("Stop All")
        self.watchdog_button.clicked.connect(self.start_watchdog)
        self.publisher_button.clicked.connect(self.start_publisher)
        self.stop_publisher_button.clicked.connect(self.stop_publisher)
        self.stop_button.clicked.connect(self.stop_all)
        controls.addWidget(self.watchdog_button)
        controls.addWidget(self.publisher_button)
        controls.addWidget(self.stop_publisher_button)
        controls.addWidget(self.stop_button)
        layout.addLayout(controls)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        self.setCentralWidget(central)
        self._append_log("GUI started")
        self._start_ros()

    def _append_log(self, message: str) -> None:
        timestamp = time.strftime("%H:%M:%S")
        self.log.append("[%s] %s" % (timestamp, message))

    def _set_state(self, state: str) -> None:
        state = state if state in STATE_COLORS else "UNKNOWN"
        color = STATE_COLORS[state]
        self.status_label.setText(state)
        self.status_label.setStyleSheet(
            "border-radius: 12px; color: white; background: %s;" % color
        )
        if state != self._last_state:
            self._append_log("Health changed: %s" % state)
            self._last_state = state

    def _start_ros(self) -> None:
        try:
            if not rclpy.ok():
                rclpy.init()
            self._health_node = HealthNode(self._set_state)
            self._executor = SingleThreadedExecutor()
            self._executor.add_node(self._health_node)
            self._ros_thread = threading.Thread(
                target=self._spin_ros,
                daemon=True,
            )
            self._ros_thread.start()
            self._append_log("ROS 2 health subscription started")
        except Exception as exc:
            self._append_log("ROS 2 startup failed: %s" % exc)

    def _spin_ros(self) -> None:
        try:
            self._executor.spin()
        except ExternalShutdownException:
            return

    def start_watchdog(self) -> None:
        try:
            timeout_sec = float(self.timeout_edit.text())
            if timeout_sec <= 0:
                raise ValueError("timeout must be greater than zero")
            self._processes.start_watchdog(timeout_sec)
            self.watchdog_button.setText("Restart Watchdog")
            self._append_log("Watchdog started with timeout %.3fs" % timeout_sec)
        except ValueError as exc:
            self._append_log("Invalid timeout: %s" % exc)

    def start_publisher(self) -> None:
        self._processes.start_publisher()
        self.publisher_button.setText("Restart Publisher")
        self._append_log("Synthetic odometry publisher started")

    def stop_publisher(self) -> None:
        self._processes.stop_publisher()
        self.publisher_button.setText("Start Publisher")
        self._append_log("Synthetic odometry publisher stopped")

    def stop_all(self) -> None:
        self._processes.stop_all()
        self.watchdog_button.setText("Start Watchdog")
        self.publisher_button.setText("Start Publisher")
        self._append_log("Watchdog and publisher stopped")

    def closeEvent(self, event) -> None:
        self.stop_all()
        if self._executor is not None:
            self._executor.shutdown()
            if self._ros_thread is not None:
                self._ros_thread.join(timeout=2.0)
        if self._health_node is not None:
            self._health_node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
        event.accept()


def main() -> int:
    app = QApplication(sys.argv)
    window = WatchdogWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
