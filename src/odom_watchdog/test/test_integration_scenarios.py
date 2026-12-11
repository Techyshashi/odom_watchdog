import time

from odom_watchdog.synthetic_odom_publisher import SyntheticOdomPublisher

from .conftest import (
    HEALTH_PERIOD,
    JITTER_MARGIN,
    assert_never,
    wait_for_discovery,
    wait_for_state,
)


def add_publisher(publisher, executor):
    executor.add_node(publisher)
    return publisher


def remove_publisher(publisher, executor):
    executor.remove_node(publisher)
    publisher.destroy_node()


def test_delayed_startup(ros_harness):
    node, recorder, processes, executor, domain_id = ros_harness
    process = processes.start_watchdog(1.0, domain_id)
    assert process.poll() is None
    wait_for_discovery(node)

    start = time.monotonic()
    wait_for_state(recorder, "WAITING", start, 2.0)

    publisher = add_publisher(SyntheticOdomPublisher(20.0), executor)
    ok = wait_for_state(recorder, "OK", start, 3.0)
    assert ok[1] == "OK"
    remove_publisher(publisher, executor)


def test_brief_interruption(ros_harness):
    node, recorder, processes, executor, domain_id = ros_harness
    timeout = 1.0
    processes.start_watchdog(timeout, domain_id)
    publisher = add_publisher(SyntheticOdomPublisher(20.0), executor)
    wait_for_discovery(node)
    wait_for_state(recorder, "OK", time.monotonic(), 3.0)

    publisher.pause()
    interrupted_at = time.monotonic()
    time.sleep(timeout * 0.4)
    assert_never(
        recorder,
        "STALE",
        interrupted_at,
        time.monotonic(),
    )
    publisher.resume()
    wait_for_state(recorder, "OK", interrupted_at, 2.0)
    remove_publisher(publisher, executor)


def test_dropout_recovery_repeated(ros_harness):
    node, recorder, processes, executor, domain_id = ros_harness
    timeout = 1.0
    processes.start_watchdog(timeout, domain_id)
    publisher = add_publisher(SyntheticOdomPublisher(20.0), executor)
    wait_for_discovery(node)
    wait_for_state(recorder, "OK", time.monotonic(), 3.0)

    for cycle in range(2):
        publisher.pause()
        dropout_at = time.monotonic()
        stale_observation = wait_for_state(
            recorder,
            "STALE",
            dropout_at,
            timeout + HEALTH_PERIOD + JITTER_MARGIN + 1.0,
        )
        stale_delay = stale_observation[0] - dropout_at
        assert timeout - 0.05 <= stale_delay <= timeout + HEALTH_PERIOD + JITTER_MARGIN

        publisher.resume()
        recovery_at = time.monotonic()
        wait_for_state(
            recorder,
            "OK",
            recovery_at,
            HEALTH_PERIOD + JITTER_MARGIN,
        )
        time.sleep(0.25)

    remove_publisher(publisher, executor)


def test_timeout_configuration(ros_harness):
    node, recorder, processes, executor, domain_id = ros_harness
    for timeout in (0.5, 1.5):
        processes.start_watchdog(timeout, domain_id)
        wait_for_discovery(node)

        publisher = add_publisher(SyntheticOdomPublisher(20.0), executor)
        wait_for_state(recorder, "OK", time.monotonic(), 3.0)
        publisher.pause()
        dropout_at = time.monotonic()

        stale = wait_for_state(
            recorder,
            "STALE",
            dropout_at,
            timeout + HEALTH_PERIOD + JITTER_MARGIN + 1.0,
        )
        stale_delay = stale[0] - dropout_at
        assert timeout - 0.05 <= stale_delay <= timeout + HEALTH_PERIOD + JITTER_MARGIN

        publisher.resume()
        recovery_at = time.monotonic()
        wait_for_state(
            recorder,
            "OK",
            recovery_at,
            HEALTH_PERIOD + JITTER_MARGIN,
        )
        remove_publisher(publisher, executor)
        processes.stop_all()
        time.sleep(0.25)
