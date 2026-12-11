---
title: Design Decisions
description: Architecture and test decisions for the ROS 2 watchdog assignment
---

# Design Decisions

* Package layout: use a single `ament_python` package at `src/odom_watchdog/` because it matches the ROS 2 Humble Python toolchain and keeps the assignment isolated.
* Transport split: `watchdog_core.py` contains no `rclpy` imports and owns state and monotonic timing; `watchdog_node.py` contains only ROS parameters, subscriptions, timers, and QoS.
* QoS: `/odom` and `/odom_health` use `RELIABLE`, `VOLATILE`, and `KEEP_LAST` depth 10 so a reliable synthetic publisher matches the watchdog subscriber.
* Timeout boundary: elapsed time is stale at `>= timeout_sec`; this is documented and unit-tested at exactly the boundary.
* Parameter validation: `timeout_sec` must be finite and greater than zero; invalid values raise `ValueError` at node construction and the process exits nonzero.
* Test framework: `pytest` plus `rclpy` and `subprocess.Popen` is the default because it supports standard assertions, fresh watchdog processes, and per-scenario domain IDs.
* Process isolation: each scenario uses a fresh watchdog process, a distinct `ROS_DOMAIN_ID`, and `start_new_session=True` so domain state and process cleanup do not leak.
* Discovery: every timing test waits at most 10 seconds for the test node to observe the health publisher and the watchdog to observe an odometry subscriber.
* Tolerances: the health timer is 0.2 seconds. Stale observation is expected from `timeout - 0.05` through `timeout + 0.35` seconds after the last message to allow for the fixed 0.2-second sample and scheduling jitter.
* Recovery: the first published health sample after resumed odometry must be `OK`, with a 0.35-second observation deadline.
* Stale receive filtering: integration assertions ignore samples whose callback receive timestamp is before the scenario step began.
* Container discovery trial: Fast DDS default discovery was tried with `docker run --rm -e ROS_LOCALHOST_ONLY= odom-watchdog-test`; 10 unit tests and 4 integration scenarios passed in 10.14 seconds, exit 0.
* Container localhost trial: the image defaults to `ROS_LOCALHOST_ONLY=1` and `RMW_IMPLEMENTATION=rmw_fastrtps_cpp`; exact `docker run --rm odom-watchdog-test` runs passed in 10.40 seconds, 10.19 seconds, and 10.30 seconds.
* Per-scenario domains: integration domain IDs remain in the valid 100–199 range; no Fast DDS profile or `/dev/shm` override was required in the measured container runs.
* Exit propagation trial: `docker run --rm -e WATCHDOG_TEST_FORCE_FAIL=1 odom-watchdog-test` ran the tests successfully, then the runner returned exit 1, confirming Docker exit propagation without source changes.
