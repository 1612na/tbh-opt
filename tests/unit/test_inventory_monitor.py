import numpy as np

from src.infrastructure.inventory_monitor import InventoryMonitor


class _FakeImageDetector:
    def __init__(self, results):
        self._results = results

    def find(self, template_path, screenshot):
        return self._results.get(template_path)


def test_is_full_returns_true_when_any_indicator_found(tmp_path):
    full_path = tmp_path / "inventory_full.png"
    full_path.write_bytes(b"x")
    alert_path = tmp_path / "inventory_full_alert.png"
    alert_path.write_bytes(b"x")

    fake_detector = _FakeImageDetector(results={str(alert_path): (5, 5)})
    monitor = InventoryMonitor(fake_detector, [str(full_path), str(alert_path)])

    screenshot = np.zeros((10, 10, 3), dtype=np.uint8)

    assert monitor.is_full(screenshot) is True


def test_is_full_returns_false_when_no_indicator_found(tmp_path):
    full_path = tmp_path / "inventory_full.png"
    full_path.write_bytes(b"x")
    alert_path = tmp_path / "inventory_full_alert.png"
    alert_path.write_bytes(b"x")

    fake_detector = _FakeImageDetector(results={})
    monitor = InventoryMonitor(fake_detector, [str(full_path), str(alert_path)])

    screenshot = np.zeros((10, 10, 3), dtype=np.uint8)

    assert monitor.is_full(screenshot) is False


def test_is_full_skips_indicator_templates_with_missing_file(tmp_path):
    alert_path = tmp_path / "inventory_full_alert.png"
    alert_path.write_bytes(b"x")
    missing_full_path = tmp_path / "inventory_full.png"  # nunca criado

    fake_detector = _FakeImageDetector(results={str(missing_full_path): (1, 1)})
    monitor = InventoryMonitor(fake_detector, [str(missing_full_path), str(alert_path)])

    screenshot = np.zeros((10, 10, 3), dtype=np.uint8)

    assert monitor.is_full(screenshot) is False
