---
title: PyQt Watchdog GUI
description: How to launch and demonstrate the ROS 2 watchdog desktop GUI
---

# PyQt Watchdog GUI

## Start the GUI

From the workspace root:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 run odom_watchdog watchdog_gui
```

The GUI requires PyQt5:

```bash
sudo apt-get install python3-pyqt5
```

## Reviewer Demonstration

1. Start the GUI.
2. Enter `1.0` in **Timeout**.
3. Click **Start Watchdog**.
4. Confirm the status is `WAITING`.
5. Click **Start Publisher**.
6. Confirm the status changes to `OK`.
7. Click **Restart Publisher** to restart or stop and start it while demonstrating a dropout.
8. Wait beyond the timeout to show `STALE`.
9. Start the publisher again to show recovery to `OK`.
10. Click **Stop All** before closing the GUI.
