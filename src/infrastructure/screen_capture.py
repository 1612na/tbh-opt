from typing import Tuple

import cv2
import mss
import numpy as np
from PIL import Image

from src.application.interfaces import IScreenCapture


class ScreenCapture(IScreenCapture):
    def __init__(self, monitor_index: int = 1):
        self._monitor_index = monitor_index

    def capture(self) -> np.ndarray:
        with mss.mss() as sct:
            monitor = sct.monitors[self._monitor_index]
            raw = sct.grab(monitor)

        image = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    def get_monitor_offset(self) -> Tuple[int, int]:
        with mss.mss() as sct:
            monitor = sct.monitors[self._monitor_index]
            return monitor["left"], monitor["top"]
