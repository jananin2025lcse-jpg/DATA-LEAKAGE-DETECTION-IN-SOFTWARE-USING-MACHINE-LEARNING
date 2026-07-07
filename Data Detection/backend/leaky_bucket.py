import time
import threading

class LeakyBucket:
    def __init__(self, capacity, leak_rate):
        """
        :param capacity: Maximum number of 'tokens' the bucket can hold.
        :param leak_rate: Number of tokens leaked per second.
        """
        self.capacity = capacity
        self.leak_rate = leak_rate
        self.tokens = 0
        self.last_update = time.time()
        self.lock = threading.Lock()

    def _leak(self):
        now = time.time()
        elapsed = now - self.last_update
        leaked = elapsed * self.leak_rate
        if leaked > 0:
            self.tokens = max(0, self.tokens - leaked)
            self.last_update = now

    def add_token(self, amount=1):
        with self.lock:
            self._leak()
            if self.tokens + amount <= self.capacity:
                self.tokens += amount
                return True
            else:
                return False

    def get_status(self):
        with self.lock:
            self._leak()
            return {
                "current_tokens": self.tokens,
                "capacity": self.capacity,
                "usage_pct": (self.tokens / self.capacity) * 100 if self.capacity > 0 else 0
            }

# Example usage: 
# bucket = LeakyBucket(capacity=100, leak_rate=10) # 100MB burst, 10MB/s leak
