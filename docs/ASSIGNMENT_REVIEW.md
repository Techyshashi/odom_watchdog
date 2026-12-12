---
title: Assignment Readiness Review
description: Evidence-based review of the ROS 2 watchdog internship assignment deliverables
ms.date: 2026-12-12
---

## Verdict

The implementation and automated test requirements are substantially met, but the submission is not fully complete. The assignment specifically requests a watchdog-logic bug injection and a recorded screen-capture video; the current bug experiment changes the synthetic publisher, and no video file is present.

Review basis: [assignment brief](<../../assignment/Uncharted_AI_ROS2_Intern_Assignment (1).md>), current source, README, test code, and captured evidence in this workspace.

## Findings Summary

**Severity counts:** 3 high, 1 medium, 0 low.

* **High — Watchdog bug experiment not demonstrated:** The captured mutation in [bug_readme.md](../bug_readme.md) inverts the synthetic publisher guard, not the watchdog state logic. It shows the integration harness catches a publisher failure, but does not satisfy the requested watchdog-bug experiment exactly.
* **High — Screen-capture video missing:** The assignment asks for a working system and test-case video. [INTERVIEW_VIDEO_SCRIPT.md](INTERVIEW_VIDEO_SCRIPT.md) is a script only; no video recording exists in the workspace.
* **High — Latest deliverables are not shared:** The README, review/script documents, and new experiment outputs are local uncommitted changes. The configured GitHub remote exists, but these files are not part of a shared submission yet.
* **Medium — Five-hour limit cannot be confirmed:** The experiment run times are recorded, but total assignment start/end time was not tracked.

## Requirement Checklist

| Assignment condition | Status | Evidence or gap |
|----------------------|--------|------------------|
| ROS 2 Humble node subscribes to `/odom` and publishes `/odom_health` at 5 Hz | Satisfied | `watchdog_node.py` uses `Odometry`, `String`, and a 0.2-second timer |
| Default `timeout_sec` is 1.0; elapsed time is measured from local receipt | Satisfied | Node declares the default and timestamps message receipt with `time.monotonic_ns()`; the core evaluates elapsed time |
| `WAITING`, `OK`, `STALE`, and recovery behavior | Satisfied | Core and node implementation; unit and integration test coverage |
| Separate watchdog process and all four requested integration scenarios | Satisfied | `test_integration_scenarios.py` launches `ros2 run` and tests each scenario |
| Discovery waits, bounded checks, documented tolerance, failure diagnostics | Satisfied | Harness waits up to 10 seconds for discovery; design docs specify tolerance; failures include expected and observed states |
| Dockerfile and one `docker run` command for the full suite | Satisfied | Dockerfile, entrypoint, test runner, README, and passing container evidence |
| Failing and restored output for a deliberate watchdog bug | Partial | Failing and restored output exist, but the mutation is in the synthetic publisher rather than watchdog logic |
| README build/test commands, passing output, failing output, design decision, limitations/open work | Mostly satisfied | README links to commands and evidence, states a test-design decision, and lists open work; the failed mutation is explicitly identified as publisher-side |
| Video showing the system and test cases | Not satisfied | Script exists; recording is still required |
| Share repository link or ZIP | Not satisfied for current state | Remote URL is configured, but latest deliverables remain uncommitted and unshared |
| Spend up to five hours and disclose unfinished work | Partial | Unfinished work is listed; total elapsed assignment time is not recorded |

## Recommended Next Steps

1. Perform a temporary, watchdog-specific mutation in `watchdog_core.py` or `watchdog_node.py`; capture its failing test output, restore the source, rerun the same test, and record both outputs.
2. Record the live `WAITING` → `OK` → `STALE` → `OK` demonstration and the test suite, following [INTERVIEW_VIDEO_SCRIPT.md](INTERVIEW_VIDEO_SCRIPT.md).
3. Update stale status rows in the requirements trace and task checklist, then commit and publish the final submission files or prepare a ZIP.
4. Record the total time spent if it is still known; otherwise state that it was not tracked.
