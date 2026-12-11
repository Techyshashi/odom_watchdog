import math
import threading


class WatchdogCore:
    """Pure state logic for odometry timeout monitoring."""

    def __init__(self, timeout_sec: float) -> None:
        if isinstance(timeout_sec, bool) or not isinstance(timeout_sec, (int, float)):
            raise ValueError("timeout_sec must be a number")
        timeout_ns = float(timeout_sec) * 1_000_000_000
        if not math.isfinite(timeout_ns) or timeout_ns <= 0:
            raise ValueError("timeout_sec must be finite and greater than zero")
        self.timeout_ns = int(timeout_ns)
        self._last_rx_ns: int | None = None
        self._lock = threading.Lock()

    def on_message(self, now_ns: int) -> None:
        with self._lock:
            self._last_rx_ns = now_ns

    def evaluate(self, now_ns: int) -> str:
        with self._lock:
            last_rx_ns = self._last_rx_ns

        if last_rx_ns is None:
            return "WAITING"
        elapsed_ns = now_ns - last_rx_ns
        if elapsed_ns < self.timeout_ns:
            return "OK"
        return "STALE"
