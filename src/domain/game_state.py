from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple


class ChestType(Enum):
    NORMAL = "normal"
    RARE = "rare"
    BOSS = "boss"


@dataclass(frozen=True)
class ChestSighting:
    chest_type: ChestType
    position: Tuple[int, int]


@dataclass(frozen=True)
class GameState:
    inventory_full: bool
    visible_chest: Optional[ChestSighting]
    stash_button_position: Optional[Tuple[int, int]]
