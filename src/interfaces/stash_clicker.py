from typing import Optional, Tuple

import numpy as np

from src.application.interfaces import IMouseController
from src.infrastructure.image_detector import ImageDetector


class StashClicker:
    def __init__(
        self,
        image_detector: ImageDetector,
        mouse_controller: IMouseController,
        template_path: str,
        monitor_offset: Tuple[int, int] = (0, 0),
    ):
        self._image_detector = image_detector
        self._mouse_controller = mouse_controller
        self._template_path = template_path
        self._offset_x, self._offset_y = monitor_offset

    def locate(self, screenshot: np.ndarray) -> Optional[Tuple[int, int]]:
        position = self._image_detector.find(self._template_path, screenshot)
        if position is None:
            return None
        return position[0] + self._offset_x, position[1] + self._offset_y

    def click(self, position: Tuple[int, int]) -> None:
        self._mouse_controller.click(position)
