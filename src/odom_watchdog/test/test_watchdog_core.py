import math
import pytest

from odom_watchdog.watchdog_core import WatchdogCore


def test_initial_state_is_waiting():
    core = WatchdogCore(1.0)
    assert core.evaluate(0) == "WAITING"


def test_message_makes_state_ok_and_expires_at_boundary():
    core = WatchdogCore(1.0)
    core.on_message(10_000_000_000)
    assert core.evaluate(10_900_000_000) == "OK"
    assert core.evaluate(11_000_000_000) == "STALE"


def test_recovery_after_resume():
    core = WatchdogCore(1.0)
    core.on_message(0)
    assert core.evaluate(1_000_000_000) == "STALE"
    core.on_message(1_500_000_000)
    assert core.evaluate(1_500_000_000) == "OK"


@pytest.mark.parametrize("invalid", [0, -1, math.inf, -math.inf, math.nan, "bad", True])
def test_invalid_timeout_is_rejected(invalid):
    with pytest.raises(ValueError):
        WatchdogCore(invalid)
