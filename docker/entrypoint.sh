#!/usr/bin/env bash
set -eo pipefail

. /opt/ros/humble/setup.bash
. /odom_watchdog_ws/install/setup.bash

exec "$@"
