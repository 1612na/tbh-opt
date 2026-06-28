from pathlib import Path
from typing import List

import numpy as np

from src.infrastructure.image_detector import ImageDetector


class InventoryMonitor:
    def __init__(self, image_detector: ImageDetector, full_indicator_template_paths: List[str]):
        self._image_detector = image_detector
        self._template_paths = [path for path in full_indicator_template_paths if Path(path).is_file()]

    def is_full(self, screenshot: np.ndarray) -> bool:
        return any(
            self._image_detector.find(template_path, screenshot) is not None
            for template_path in self._template_paths
        )
