---
title: Requirements Trace
description: Traces the ROS 2 watchdog assignment requirements to implementation and evidence
---

# Requirements Trace

| Requirement | Implementing file | Verifying test or evidence |
|---|---|---|
| Build a Python ROS 2 Humble watchdog | `odom_watchdog_ws/src/odom_watchdog/odom_watchdog/watchdog_node.py` | Phase 2 build, `ros2 pkg executables`, and smoke test |
| Subscribe to `/odom` with `nav_msgs/msg/Odometry` | `watchdog_node.py` | ROS topic discovery and unit/integration tests |
| Publish `/odom_health` with `std_msgs/msg/String` at 5 Hz | `watchdog_node.py` | `ros2 topic hz` and integration health samples |
| Default `timeout_sec` to 1.0 and validate startup parameters | `watchdog_core.py`, `watchdog_node.py` | Unit tests for positive and invalid values |
| Measure elapsed time from local monotonic reception time | `watchdog_core.py`, `watchdog_node.py` | Unit tests and source review |
| Publish exact `WAITING`, `OK`, and `STALE` states | `watchdog_core.py`, `watchdog_node.py` | Unit and integration assertions |
| Wait with no odometry since startup | `watchdog_core.py` | Unit test and delayed-start integration scenario |
| Return `OK` when elapsed time is below timeout | `watchdog_core.py` | Unit test and brief-interruption scenario |
| Enter `STALE` at or beyond timeout and recover to `OK` | `watchdog_core.py`, `watchdog_node.py` | Boundary unit test and repeated dropout scenario |
| Never enter `STALE` before the first odometry message | `watchdog_core.py` | Unit test and delayed-start scenario |
| Run watchdog as a separate ROS process | `test/test_integration_scenarios.py` | Harness process-group evidence and tests |
| Test delayed startup | `test/test_integration_scenarios.py` | Integration scenario 1 |
| Test brief interruption below timeout | `test/test_integration_scenarios.py` | Integration scenario 2 |
| Test two repeated dropout/recovery cycles | `test/test_integration_scenarios.py` | Integration scenario 3 |
| Test timeout configuration timing | `test/test_integration_scenarios.py` | Integration scenario 4 |
| Account for DDS discovery before timing checks | `test/conftest.py` or harness helpers | Discovery wait logs and bounded timeout |
| Use bounded waits and monotonic receive timestamps | Harness helpers | Failure output with timestamps |
| Report expected and observed state sequences on failure | Harness helpers | Captured failing output |
| Exit nonzero on scenario failure | Integration test runner | Process exit status |
| Document timing tolerance | `README.md`, `DESIGN_DECISIONS.md` | README and design evidence |
| Provide unit tests independent of ROS | `test/test_watchdog_core.py` | `python3 -m pytest ... -v` |
| Package for ROS 2 Humble | `package.xml`, `setup.py`, `setup.cfg`, `resource/odom_watchdog` | Colcon build and executable list |
| Include Dockerfile and one Docker run command | `Dockerfile`, `docker/entrypoint.sh`, `scripts/run_tests.sh` | Docker build/run evidence after Docker is available |
| Run the full suite without manual setup | Docker entrypoint and test runner | Single `docker run` command in README |
| Introduce and restore a deliberate watchdog bug | A temporary inverted guard in `synthetic_odom_publisher.py` was restored; this is a publisher mutation, not a watchdog-logic bug | `bug_readme.md`, `evidence/bug_injection_failing.txt`, and `evidence/bug_injection_restored.txt`; watchdog-specific mutation remains incomplete |
| Capture a working system and test-case video | `docs/INTERVIEW_VIDEO_SCRIPT.md` | Script prepared; screen capture still needs to be recorded |
| Provide README build/test commands and limitations | `README.md` | README contains build/test commands, test design decision, evidence links, limitations, and unfinished work |
| Record passing and deliberately failing output | `evidence/pass_full_run.txt`, `evidence/bug_injection_failing.txt`, `evidence/bug_injection_restored.txt` | Captured output; deliberate failure is from a synthetic-publisher mutation, not a watchdog-logic defect |
| Record one test design decision and justification | `docs/DESIGN_DECISIONS.md`, `README.md` | Discovery is awaited before measuring transitions to avoid including DDS startup latency |
| Spend up to five hours and disclose unfinished work | `README.md`, `docs/ASSIGNMENT_REVIEW.md` | Open work is documented; total assignment time was not recorded |
| Share a Git repository link or ZIP | Configured remote: <https://github.com/Techyshashi/odom_watchdog> | Remote exists, but latest local documentation and experiment outputs are uncommitted and not shared |
