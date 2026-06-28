from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple

from src.domain.game_state import GameState


class ActionType(Enum):
    STASH = "stash"
    OPEN_CHEST = "open_chest"
    WAIT = "wait"


@dataclass(frozen=True)
class BotAction:
    action_type: ActionType
    position: Optional[Tuple[int, int]] = None


class BotDecision:
    def decide(self, state: GameState) -> BotAction:
        if state.inventory_full:
            if state.stash_button_position is not None:
                return BotAction(ActionType.STASH, state.stash_button_position)
            return BotAction(ActionType.WAIT)

        if state.visible_chest is not None:
            return BotAction(ActionType.OPEN_CHEST, state.visible_chest.position)

        return BotAction(ActionType.WAIT)
