import numpy as np

from src.interfaces.stash_clicker import StashClicker


class _FakeImageDetector:
    def __init__(self, result):
        self._result = result
        self.requested_template_path = None

    def find(self, template_path, screenshot):
        self.requested_template_path = template_path
        return self._result


class _FakeMouseController:
    def __init__(self):
        self.clicked_at = None

    def click(self, position):
        self.clicked_at = position


def test_locate_returns_position_from_image_detector():
    fake_detector = _FakeImageDetector(result=(15, 25))
    clicker = StashClicker(fake_detector, _FakeMouseController(), "assets/templates/stash_button.png")

    result = clicker.locate(np.zeros((5, 5, 3), dtype=np.uint8))

    assert result == (15, 25)
    assert fake_detector.requested_template_path == "assets/templates/stash_button.png"


def test_locate_returns_none_when_not_found():
    fake_detector = _FakeImageDetector(result=None)
    clicker = StashClicker(fake_detector, _FakeMouseController(), "assets/templates/stash_button.png")

    result = clicker.locate(np.zeros((5, 5, 3), dtype=np.uint8))

    assert result is None


def test_click_delegates_to_mouse_controller():
    fake_mouse = _FakeMouseController()
    clicker = StashClicker(_FakeImageDetector(None), fake_mouse, "assets/templates/stash_button.png")

    clicker.click((3, 4))

    assert fake_mouse.clicked_at == (3, 4)


def test_locate_applies_monitor_offset_to_detected_position():
    fake_detector = _FakeImageDetector(result=(100, 50))
    clicker = StashClicker(
        fake_detector, _FakeMouseController(), "assets/templates/stash_button.png", monitor_offset=(-1920, 0)
    )

    result = clicker.locate(np.zeros((5, 5, 3), dtype=np.uint8))

    assert result == (100 - 1920, 50)
