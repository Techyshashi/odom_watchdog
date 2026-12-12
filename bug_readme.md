---
title: Bug-Injection Experiment
description: Controlled publisher bug injection with failing and restored ROS 2 integration test output
ms.date: 2026-12-12
---

## Experiment Summary

A temporary bug was injected into the synthetic odometry publisher, the integration tests were run, and the original implementation was restored before rerunning the same tests. The injected version failed all four integration tests; the restored version passed all four.

## Injected Bug

The publishing guard in `synthetic_odom_publisher.py` was temporarily inverted from `if not self._publishing: return` to `if self._publishing: return`. This prevented odometry messages while publishing was enabled and allowed them through while paused. The watchdog therefore remained in `WAITING` instead of reaching `OK`.

The source was restored to its original guard and the package was rebuilt. No injected bug remains in the source tree.

## Test Procedure and Results

The same integration suite was run before and after restoring the publisher:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
python3 -m pytest src/odom_watchdog/test/test_integration_scenarios.py -v --tb=short
```

* Injected bug: 4 failed; pytest exited with code 1. Each test expected `OK` but observed only `WAITING`.
* Restored implementation: 4 passed; pytest exited with code 0.

Captured output:

* [Failing output](evidence/bug_injection_failing.txt)
* [Restored passing output](evidence/bug_injection_restored.txt)

## Time Notes

All timestamps are UTC on 2026-12-12. Durations are pytest-reported test-suite durations.

| Run                | Start    | End      | Duration     | Exit code |
|--------------------|----------|----------|--------------|-----------|
| Injected bug       | 05:52:26 | 05:52:46 | 17.08 seconds | 1         |
| Restored publisher | 05:53:24 | 05:53:38 | 12.97 seconds | 0         |

## Limitations

* This experiment covers one intentional mutation and the four scenarios in `test_integration_scenarios.py`; it does not demonstrate detection of every possible defect or replace the full test suite.
* Tests use a synthetic ROS 2 publisher, not a physical sensor or production robot hardware.
* The durations are from single local runs and depend on the machine, ROS discovery, and scheduling. They are not performance benchmarks.
