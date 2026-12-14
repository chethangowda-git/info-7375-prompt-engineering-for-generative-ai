"""Per-run budgets (PLAN.md section 5). Only Chethan changes the limits, in PLAN.md."""

import threading
import time

NETWORK = 200        # requests per run
CLAUDE = 50          # `claude -p` calls per run
SECONDS = 600        # 10 minutes


class BudgetExceeded(Exception):
    pass


class Budget:
    def __init__(self, network=NETWORK, claude=CLAUDE, seconds=SECONDS, clock=time.monotonic):
        self.limits = {"network": network, "claude": claude}
        self.used = {"network": 0, "claude": 0}
        self.seconds = seconds
        self._clock = clock
        self._start = clock()
        self._lock = threading.Lock()

    def spend(self, kind):
        """Count one unit BEFORE it is used; refuse if the limit is already reached."""
        with self._lock:
            if self.used[kind] >= self.limits[kind]:
                raise BudgetExceeded(f"{kind} budget spent: {self.used[kind]}/{self.limits[kind]}")
            self.used[kind] += 1

    def elapsed(self):
        return self._clock() - self._start

    def out_of_time(self):
        return self.elapsed() > self.seconds

    def report(self):
        return {"network": f"{self.used['network']}/{self.limits['network']}",
                "claude": f"{self.used['claude']}/{self.limits['claude']}",
                "seconds": f"{round(self.elapsed(), 1)}/{self.seconds}"}
