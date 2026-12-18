"""Bounded, identifier-free process metrics; disabled without an operator token."""

from collections import Counter
from threading import Lock


class RequestMetrics:
    def __init__(self):
        self.counts = Counter()
        self.seconds = 0.0
        self.lock = Lock()

    def observe(self, status, seconds):
        bucket = min(5, max(1, status // 100))
        with self.lock:
            self.counts[bucket] += 1
            self.seconds += seconds

    def render(self):
        with self.lock:
            lines = ["# TYPE sealguard_http_requests_total counter"]
            lines.extend(
                f'sealguard_http_requests_total{{status_class="{key}xx"}} {value}'
                for key, value in sorted(self.counts.items())
            )
            lines += [
                "# TYPE sealguard_http_request_duration_seconds_sum counter",
                f"sealguard_http_request_duration_seconds_sum {self.seconds}",
            ]
        return "\n".join(lines) + "\n"
