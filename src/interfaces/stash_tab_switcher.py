from typing import List, Tuple

from src.application.interfaces import IMouseController


class StashTabSwitcher:
    def __init__(self, mouse_controller: IMouseController, tab_offsets: List[Tuple[int, int]]):
        self._mouse_controller = mouse_controller
        self._tab_offsets = tab_offsets
        self._current_tab_index = 0

    def switch_to_next_tab(self, stash_button_position: Tuple[int, int]) -> None:
        self._current_tab_index = (self._current_tab_index + 1) % len(self._tab_offsets)
        offset_x, offset_y = self._tab_offsets[self._current_tab_index]
        tab_position = (stash_button_position[0] + offset_x, stash_button_position[1] + offset_y)
        self._mouse_controller.click(tab_position)
