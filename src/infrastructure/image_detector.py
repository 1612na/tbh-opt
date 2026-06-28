from typing import Dict, Optional, Tuple

import cv2
import numpy as np


class ImageDetector:
    def __init__(self, confidence_threshold: float):
        self._confidence_threshold = confidence_threshold
        self._template_cache: Dict[str, np.ndarray] = {}

    def find(self, template_path: str, screenshot: np.ndarray) -> Optional[Tuple[int, int]]:
        template = self._load_template(template_path)
        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        if max_val < self._confidence_threshold:
            return None

        template_height, template_width = template.shape[:2]
        center_x = max_loc[0] + template_width // 2
        center_y = max_loc[1] + template_height // 2
        return center_x, center_y

    def _load_template(self, template_path: str) -> np.ndarray:
        if template_path not in self._template_cache:
            template = cv2.imread(template_path, cv2.IMREAD_COLOR)
            if template is None:
                raise FileNotFoundError(f"Template not found: {template_path}")
            self._template_cache[template_path] = template
        return self._template_cache[template_path]
