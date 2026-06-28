import mss
import numpy as np

from src.infrastructure.screen_capture import ScreenCapture


class _FakeScreenshot:
    def __init__(self, width: int, height: int, bgra_bytes: bytes):
        self.size = (width, height)
        self.bgra = bgra_bytes


class _FakeMSS:
    def __init__(self, monitors: list, screenshot: _FakeScreenshot):
        self.monitors = monitors
        self.requested_monitor = None
        self._screenshot = screenshot

    def grab(self, monitor):
        self.requested_monitor = monitor
        return self._screenshot

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return False


def _build_fake_sct(width: int, height: int, monitor_index: int, left: int = 0, top: int = 0):
    pixels = []
    for i in range(width * height):
        b, g, r = i % 256, (i + 1) % 256, (i + 2) % 256
        pixels.append(bytes([b, g, r, 0]))
    bgra_bytes = b"".join(pixels)

    monitors = [{} for _ in range(monitor_index + 1)]
    monitors[monitor_index] = {"left": left, "top": top, "width": width, "height": height}

    screenshot = _FakeScreenshot(width, height, bgra_bytes)
    return _FakeMSS(monitors=monitors, screenshot=screenshot)


def test_capture_returns_bgr_ndarray_with_expected_shape(monkeypatch):
    width, height = 4, 3
    fake_sct = _build_fake_sct(width, height, monitor_index=1)
    monkeypatch.setattr(mss, "mss", lambda: fake_sct)

    capture = ScreenCapture(monitor_index=1)
    result = capture.capture()

    assert isinstance(result, np.ndarray)
    assert result.shape == (height, width, 3)
    assert result.dtype == np.uint8


def test_capture_preserves_bgr_channel_order(monkeypatch):
    width, height = 2, 1
    fake_sct = _build_fake_sct(width, height, monitor_index=1)
    monkeypatch.setattr(mss, "mss", lambda: fake_sct)

    capture = ScreenCapture(monitor_index=1)
    result = capture.capture()

    assert tuple(result[0, 0]) == (0, 1, 2)
    assert tuple(result[0, 1]) == (1, 2, 3)


def test_capture_uses_monitor_matching_configured_index(monkeypatch):
    width, height = 2, 2
    fake_sct = _build_fake_sct(width, height, monitor_index=2)
    monkeypatch.setattr(mss, "mss", lambda: fake_sct)

    capture = ScreenCapture(monitor_index=2)
    capture.capture()

    assert fake_sct.requested_monitor == {"left": 0, "top": 0, "width": width, "height": height}


def test_get_monitor_offset_returns_negative_left_for_monitor_left_of_primary(monkeypatch):
    fake_sct = _build_fake_sct(width=1920, height=1080, monitor_index=1, left=-1920, top=0)
    monkeypatch.setattr(mss, "mss", lambda: fake_sct)

    capture = ScreenCapture(monitor_index=1)

    assert capture.get_monitor_offset() == (-1920, 0)
