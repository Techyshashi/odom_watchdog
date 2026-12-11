FROM ros:humble-ros-base

ENV DEBIAN_FRONTEND=noninteractive
ENV RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ENV ROS_DOMAIN_ID=100
ENV ROS_LOCALHOST_ONLY=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        python3-pytest \
        python3-colcon-common-extensions && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /odom_watchdog_ws
COPY src/ src/

RUN . /opt/ros/humble/setup.sh && \
    colcon build --symlink-install --packages-select odom_watchdog

COPY docker/ docker/
COPY scripts/ scripts/

RUN chmod +x docker/entrypoint.sh scripts/run_tests.sh

ENTRYPOINT ["/odom_watchdog_ws/docker/entrypoint.sh"]
CMD ["/odom_watchdog_ws/scripts/run_tests.sh"]
