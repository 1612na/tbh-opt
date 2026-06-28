from abc import ABC, abstractmethod
from typing import Tuple

import numpy as np


class IScreenCapture(ABC):
    @abstractmethod
    def capture(self) -> np.ndarray:
        raise NotImplementedError

    @abstractmethod
    def get_monitor_offset(self) -> Tuple[int, int]:
        raise NotImplementedError


class IMouseController(ABC):
    @abstractmethod
    def click(self, position: Tuple[int, int]) -> None:
        raise NotImplementedError
