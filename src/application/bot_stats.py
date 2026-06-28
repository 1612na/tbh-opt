import time
from typing import Dict

from src.domain.game_state import ChestType


class BotStats:
    def __init__(self):
        self._start_time = time.monotonic()
        self._chests_opened: Dict[ChestType, int] = {chest_type: 0 for chest_type in ChestType}
        self._stash_clicks = 0
        self._tab_switches = 0

    def record_chest_opened(self, chest_type: ChestType) -> None:
        self._chests_opened[chest_type] += 1

    def record_stash_click(self) -> None:
        self._stash_clicks += 1

    def record_tab_switch(self) -> None:
        self._tab_switches += 1

    @property
    def total_chests_opened(self) -> int:
        return sum(self._chests_opened.values())

    @property
    def uptime_seconds(self) -> float:
        return time.monotonic() - self._start_time

    @property
    def chests_per_hour(self) -> float:
        if self.uptime_seconds <= 0:
            return 0.0
        return self.total_chests_opened / (self.uptime_seconds / 3600)

    def summary(self) -> str:
        chests_breakdown = ", ".join(
            f"{chest_type.value}={count}" for chest_type, count in self._chests_opened.items()
        )
        return (
            f"Tempo de execucao: {_format_uptime(self.uptime_seconds)} | "
            f"Chests abertos: {chests_breakdown} (total={self.total_chests_opened}, "
            f"{self.chests_per_hour:.1f}/h) | "
            f"Cliques em Stash All: {self._stash_clicks} | "
            f"Trocas de aba: {self._tab_switches}"
        )


def _format_uptime(total_seconds: float) -> str:
    hours, remainder = divmod(int(total_seconds), 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours}h{minutes:02d}m{seconds:02d}s"
