class StashAttemptTracker:
    def __init__(self, max_attempts: int):
        self._max_attempts = max_attempts
        self._count = 0

    def record_attempt(self) -> bool:
        self._count += 1
        if self._count >= self._max_attempts:
            self._count = 0
            return True
        return False

    def reset(self) -> None:
        self._count = 0
