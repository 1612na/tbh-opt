import random
import time
from typing import Tuple

import pyautogui

from src.application.interfaces import IMouseController


class MouseController(IMouseController):
    def __init__(
        self,
        move_duration_range: Tuple[float, float],
        pre_click_delay_range: Tuple[float, float],
        restore_cursor_position: bool = False,
    ):
        self._move_duration_range = move_duration_range
        self._pre_click_delay_range = pre_click_delay_range
        self._restore_cursor_position = restore_cursor_position

    def click(self, position: Tuple[int, int]) -> None:
        origin_x, origin_y = pyautogui.position()

        x, y = position
        pyautogui.moveTo(x, y, duration=random.uniform(*self._move_duration_range))

        time.sleep(random.uniform(*self._pre_click_delay_range))
        pyautogui.click()

        if self._restore_cursor_position:
            pyautogui.moveTo(origin_x, origin_y, duration=random.uniform(*self._move_duration_range))
