---
title: Task Checklist
description: Live checklist and evidence for the ROS 2 watchdog assignment
---

# Task Checklist

## Phase 0 - Repository and Environment Validation

- [x] Read the assignment spec and execution plan.
- [x] Verified operating system, kernel, architecture, CPU, memory, and disk.
- [x] Verified ROS Humble, Python imports, package count, pytest, and colcon.
- [x] Verified Git CLI is installed.
- [x] Confirmed the workspace is not a Git repository.
- [x] Confirmed Docker CLI is now available and Docker Engine access was resolved via the `docker` group.
- [x] Created `evidence/environment.txt` with real command output.
- [x] Created `docs/REQUIREMENTS_TRACE.md`.
- [x] Inventoried existing assignment and workspace files.
- [x] Documented HVE Core artifact presence.

## Preserved Existing Files

- `assignment/prompt.md`
- `assignment/Uncharted_AI_ROS2_Intern_Assignment (1).md`
- `assignment/*.Zone.Identifier`
- `venv/`
- `.gitignore`
- `.vscode/mcp.json`

## Confirmed

- OS is Ubuntu 22.04.5 LTS on WSL2.
- Kernel is `6.18.58.1-microsoft-standard-WSL2`.
- Architecture is `x86_64` with 8 logical CPUs.
- ROS 2 Humble is sourced and `rclpy`, `nav_msgs`, and `std_msgs` import successfully.
- 397 ROS packages are listed.
- Python 3.10.12, pytest 6.2.5, colcon, and Git 2.34.1 are available.
- Disk has approximately 936 GiB free.
- Docker is available at CLI version 29.1.3 and Docker Engine 29.1.3 is reachable through `sg docker -c`.
- The initial direct Docker socket check was denied because this shell had stale group membership; `sg docker` confirmed engine access.
- `/home/techy_shashi/oak_vio` is not a Git repository.
- No repository-local HVE Core instructions, `.github/` directory, `AGENTS.md`, or `hve*` directory were found.

## Hypotheses

- A new login shell may show `docker` in the user's default group list; this remains an environment-session detail rather than an engine issue.
- Docker packaging (Phase 5) remains unstarted pending explicit approval.

## HVE Core Status

HVE Core not available in this environment. The repository-local HVE Core artifact search found no HVE Core, Copilot instructions, `.github/`, or `AGENTS.md` files.

## Stop Point

Phase 0 Docker gate resolved: Docker CLI 29.1.3 and Engine 29.1.3 were verified through the `docker` group.

## Phase 1-4 Progress

- [x] Added `docs/DESIGN_DECISIONS.md`.
- [x] Added the `odom_watchdog` ament Python package scaffold.
- [x] Added pure `watchdog_core.py` state logic.
- [x] Added the ROS `watchdog_node.py` transport.
- [x] Added `synthetic_odom_publisher.py`.
- [x] Added unit tests and integration helpers.
- [x] Added all four integration scenarios.
- [x] Built the package successfully with `colcon`.
- [x] Listed both ROS executables.
- [x] Unit tests: 10 passed.
- [x] Manual smoke test showed `WAITING -> OK -> STALE -> OK`.
- [x] Integration suite passed four scenarios in one run.
- [x] Integration suite passed 5 consecutive runs.
- [x] Phase 5 Docker packaging: image built and full suite passed in recorded container runs.

## Phase 5 Progress

- [x] Pulled and verified `ros:humble-ros-base`.
- [x] Added Dockerfile, `.dockerignore`, entrypoint, and test runner.
- [x] Built `odom-watchdog-test` successfully.
- [x] Fast DDS default discovery trial passed.
- [x] Container suite passed three exact localhost runs.
- [x] Recorded passing output in `evidence/pass_full_run.txt`.
- [x] Confirmed forced nonzero container exit via runner environment flag.
- [x] Ran a temporary synthetic-publisher guard mutation; all four integration tests failed, then passed after restoration.
- [ ] Run a watchdog-logic mutation as specifically required by the assignment.
- [ ] Record and save the working-system and test-case screen capture using `docs/INTERVIEW_VIDEO_SCRIPT.md`.

## GUI Progress

- [x] Added a PyQt5 desktop GUI.
- [x] Added `watchdog_gui` ROS 2 executable.
- [x] Added timeout, start, restart, and stop controls.
- [x] Added live `/odom_health` status and event log.
- [x] Added GUI launch documentation.
- [x] Core unit tests remain passing after GUI integration.
