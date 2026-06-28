import numpy as np
import pytest

from src.application.interfaces import IMouseController, IScreenCapture


def test_iscreen_capture_cannot_be_instantiated_directly():
    with pytest.raises(TypeError):
        IScreenCapture()


def test_imouse_controller_cannot_be_instantiated_directly():
    with pytest.raises(TypeError):
        IMouseController()


def test_concrete_iscreen_capture_subclass_must_implement_capture():
    class IncompleteScreenCapture(IScreenCapture):
        pass

    with pytest.raises(TypeError):
        IncompleteScreenCapture()


def test_concrete_iscreen_capture_subclass_works_when_implemented():
    class FakeScreenCapture(IScreenCapture):
        def capture(self) -> np.ndarray:
            return np.zeros((1, 1, 3), dtype=np.uint8)

        def get_monitor_offset(self):
            return (0, 0)

    result = FakeScreenCapture().capture()
    assert isinstance(result, np.ndarray)


def test_concrete_imouse_controller_subclass_works_when_implemented():
    class FakeMouseController(IMouseController):
        def __init__(self):
            self.clicked_at = None

        def click(self, position) -> None:
            self.clicked_at = position

    controller = FakeMouseController()
    controller.click((5, 7))

    assert controller.clicked_at == (5, 7)
