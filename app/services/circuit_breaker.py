import time
from collections import defaultdict

class CircuitBreaker:
    def __init__(self, threshold=3, cooldown=20):
        self.threshold, self.cooldown = threshold, cooldown
        self.failures = defaultdict(int)
        self.opened_at = {}

    def available(self, provider):
        opened = self.opened_at.get(provider)
        if opened is None:
            return True
        if time.monotonic() - opened >= self.cooldown:
            return True  # half-open probe
        return False

    def success(self, provider):
        self.failures[provider] = 0
        self.opened_at.pop(provider, None)

    def failure(self, provider):
        self.failures[provider] += 1
        if self.failures[provider] >= self.threshold:
            self.opened_at[provider] = time.monotonic()

breaker = CircuitBreaker()
