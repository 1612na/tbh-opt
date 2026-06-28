from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np

from src.application.interfaces import IMouseController
from src.domain.game_state import ChestSighting, ChestType
from src.infrastructure.image_detector import ImageDetector


class ChestClicker:
    def __init__(
        self,
        image_detector: ImageDetector,
        mouse_controller: IMouseController,
        chest_templates: Dict[ChestType, str],
        monitor_offset: Tuple[int, int] = (0, 0),
    ):
        self._image_detector = image_detector
        self._mouse_controller = mouse_controller
        self._chest_templates = {
            chest_type: path
            for chest_type, path in chest_templates.items()
            if Path(path).is_file()
        }
        self._offset_x, self._offset_y = monitor_offset

    def locate(self, screenshot: np.ndarray) -> Optional[ChestSighting]:
        for chest_type, template_path in self._chest_templates.items():
            position = self._image_detector.find(template_path, screenshot)
            if position is not None:
                global_position = (position[0] + self._offset_x, position[1] + self._offset_y)
                return ChestSighting(chest_type, global_position)
        return None

    def click(self, position: Tuple[int, int]) -> None:
        self._mouse_controller.click(position)
