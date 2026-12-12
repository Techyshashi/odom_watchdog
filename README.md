---
title: ROS 2 Odometry Watchdog
description: Installation, test, terminal demonstration, and PyQt GUI launch instructions
---

# ROS 2 Odometry Watchdog

This project contains a ROS 2 Humble watchdog for `/odom` and a PyQt5 GUI for displaying `/odom_health`.

The watchdog publishes `WAITING`, `OK`, or `STALE` every 0.2 seconds on `/odom_health`.

![ROS 2 odometry watchdog architecture and workflow](./techyshashi-odom_watchdog-diagram.png)

## Prerequisites

* Ubuntu 22.04 or a compatible ROS 2 Humble environment
* ROS 2 Humble with `rclpy`, `nav_msgs`, and `std_msgs`
* Colcon
* PyQt5 for the GUI

Install PyQt5 when needed:

```bash
sudo apt-get update
sudo apt-get install -y python3-pyqt5
```

## Build the Workspace

Run this once from the workspace root:

```bash
cd /home/techy_shashi/oak_vio/odom_watchdog_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-select odom_watchdog
source install/setup.bash
```

Verify the executables:

```bash
ros2 pkg executables odom_watchdog
```

Expected executables include `watchdog_node`, `synthetic_odom_publisher`, and `watchdog_gui`.

## Manual Terminal Launch

Open three terminals and source the workspace in each terminal.

### Terminal 1: Start the watchdog

```bash
cd /home/techy_shashi/oak_vio/odom_watchdog_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 run odom_watchdog watchdog_node --ros-args -p timeout_sec:=1.0
```

### Terminal 2: Observe watchdog health

```bash
cd /home/techy_shashi/oak_vio/odom_watchdog_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 topic echo /odom_health
```

The first published state is `WAITING`.

### Terminal 3: Publish synthetic odometry

```bash
cd /home/techy_shashi/oak_vio/odom_watchdog_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 run odom_watchdog synthetic_odom_publisher
```

The health topic changes to `OK`.

### Demonstrate dropout and recovery

1. Stop the synthetic publisher in Terminal 3 with `Ctrl+C`.
2. Wait longer than `timeout_sec=1.0`.
3. Confirm `STALE` appears in Terminal 2.
4. Restart the synthetic publisher.
5. Confirm `OK` appears again.

## GUI Launch

Build and source the workspace first:

```bash
cd /home/techy_shashi/oak_vio/odom_watchdog_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
```

Launch the PyQt5 GUI:

```bash
ros2 run odom_watchdog watchdog_gui
```

### GUI reviewer demonstration

1. Enter `1.0` as the timeout.
2. Click **Start Watchdog**.
3. Confirm the status is `WAITING`.
4. Click **Start Publisher**.
5. Confirm the status changes to `OK`.
6. Click **Stop Publisher** to create a dropout.
7. Wait past one second and confirm `STALE`.
8. Click **Start Publisher** again and confirm `OK`.
9. Click **Stop All** before closing the GUI.

The GUI is not a replacement for the terminal commands. Both controls and health display run through the same ROS 2 topics and processes.

## Run Tests Locally

Unit tests:

```bash
cd /home/techy_shashi/oak_vio/odom_watchdog_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
python3 -m pytest src/odom_watchdog/test/test_watchdog_core.py -v
```

Integration scenarios:

```bash
cd /home/techy_shashi/oak_vio/odom_watchdog_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
python3 -m pytest src/odom_watchdog/test/test_integration_scenarios.py -v --tb=short
```

## Bug-Injection Experiment

A controlled bug-injection experiment was run and the original publisher behavior was restored. See [bug_readme.md](bug_readme.md) for the injected bug, time notes, limitations, and captured failing/restored test output.

### Test Design Decision

The integration harness waits for ROS discovery before timing state transitions. This keeps DDS startup latency out of the measured dropout interval, while a bounded 10-second discovery wait prevents a stalled test.

### Limitations and Unfinished Work

* Tests use synthetic odometry and do not validate a physical sensor or production robot.
* The captured mutation is in the synthetic publisher, not watchdog logic. A watchdog-specific bug experiment and the assignment video capture remain unfinished.
* Total time spent on the assignment was not recorded.

## Docker Launch

Build and run the complete suite:

```bash
cd /home/techy_shashi/oak_vio/odom_watchdog_ws
docker build -t odom-watchdog-test .
docker run --rm odom-watchdog-test
```

On this WSL2 environment, Docker socket access may require the Docker group:

```bash
sg docker -c "docker build -t odom-watchdog-test ."
sg docker -c "docker run --rm odom-watchdog-test"
```

The Docker container does not enable host networking or privileged mode.

## Evidence

* Passing container output: [evidence/pass_full_run.txt](evidence/pass_full_run.txt)
* Failing synthetic-publisher mutation: [evidence/bug_injection_failing.txt](evidence/bug_injection_failing.txt)
* Passing output after restoring the publisher: [evidence/bug_injection_restored.txt](evidence/bug_injection_restored.txt)
* Manual smoke test: [evidence/smoke_test.txt](evidence/smoke_test.txt)
* Docker and environment evidence: [evidence/environment.txt](evidence/environment.txt)
* Design decisions: [docs/DESIGN_DECISIONS.md](docs/DESIGN_DECISIONS.md)
* Assignment readiness review: [docs/ASSIGNMENT_REVIEW.md](docs/ASSIGNMENT_REVIEW.md)
* GUI instructions: [docs/GUI.md](docs/GUI.md)
* Interview video script: [docs/INTERVIEW_VIDEO_SCRIPT.md](docs/INTERVIEW_VIDEO_SCRIPT.md)
