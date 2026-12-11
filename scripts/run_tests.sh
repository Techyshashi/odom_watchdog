#!/usr/bin/env bash
set -euo pipefail
set -o pipefail

mkdir -p /evidence_out

{
    echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "command: docker run --rm odom-watchdog-test"
    echo "ROS_DISTRO=$ROS_DISTRO"
    echo "RMW_IMPLEMENTATION=${RMW_IMPLEMENTATION:-}"
} 2>&1 | tee /evidence_out/container_test_output.txt

python3 -m pytest src/odom_watchdog/test/test_watchdog_core.py -v 2>&1 | tee -a /evidence_out/container_test_output.txt
unit_status="${PIPESTATUS[0]}"
if [ "$unit_status" -ne 0 ]; then
    exit "$unit_status"
fi

python3 -m pytest src/odom_watchdog/test/test_integration_scenarios.py -v --tb=short 2>&1 | tee -a /evidence_out/container_test_output.txt
integration_status="${PIPESTATUS[0]}"
if [ "${WATCHDOG_TEST_FORCE_FAIL:-0}" = "1" ]; then
    echo "FORCED_TEST_FAILURE: WATCHDOG_TEST_FORCE_FAIL=1"
    exit 1
fi
exit "$integration_status"
