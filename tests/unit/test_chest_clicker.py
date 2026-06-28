import numpy as np

from src.domain.game_state import ChestType
from src.interfaces.chest_clicker import ChestClicker


class _FakeImageDetector:
    def __init__(self, results):
        self._results = results

    def find(self, template_path, screenshot):
        return self._results.get(template_path)


class _FakeMouseController:
    def __init__(self):
        self.clicked_at = None

    def click(self, position):
        self.clicked_at = position


def test_locate_skips_chest_types_with_missing_template_file(tmp_path):
    normal_path = tmp_path / "normal_chest_icon.png"
    normal_path.write_bytes(b"fake-png-bytes")
    boss_path = tmp_path / "boss_chest_icon.png"  # nunca criado, simula screenshot ausente

    fake_detector = _FakeImageDetector(results={str(boss_path): (1, 1)})
    chest_templates = {
        ChestType.NORMAL: str(normal_path),
        ChestType.BOSS: str(boss_path),
    }

    clicker = ChestClicker(fake_detector, _FakeMouseController(), chest_templates)
    result = clicker.locate(np.zeros((5, 5, 3), dtype=np.uint8))

    assert result is None


def test_locate_returns_first_match_with_correct_chest_type(tmp_path):
    normal_path = tmp_path / "normal_chest_icon.png"
    normal_path.write_bytes(b"x")
    rare_path = tmp_path / "rare_chest_icon.png"
    rare_path.write_bytes(b"x")

    fake_detector = _FakeImageDetector(results={str(rare_path): (30, 40)})
    chest_templates = {
        ChestType.NORMAL: str(normal_path),
        ChestType.RARE: str(rare_path),
    }

    clicker = ChestClicker(fake_detector, _FakeMouseController(), chest_templates)
    sighting = clicker.locate(np.zeros((5, 5, 3), dtype=np.uint8))

    assert sighting.chest_type == ChestType.RARE
    assert sighting.position == (30, 40)


def test_locate_returns_none_when_no_template_matches(tmp_path):
    normal_path = tmp_path / "normal_chest_icon.png"
    normal_path.write_bytes(b"x")

    clicker = ChestClicker(
        _FakeImageDetector(results={}), _FakeMouseController(), {ChestType.NORMAL: str(normal_path)}
    )
    result = clicker.locate(np.zeros((5, 5, 3), dtype=np.uint8))

    assert result is None


def test_click_delegates_to_mouse_controller(tmp_path):
    normal_path = tmp_path / "normal_chest_icon.png"
    normal_path.write_bytes(b"x")

    fake_mouse = _FakeMouseController()
    clicker = ChestClicker(_FakeImageDetector({}), fake_mouse, {ChestType.NORMAL: str(normal_path)})

    clicker.click((7, 8))

    assert fake_mouse.clicked_at == (7, 8)


def test_locate_applies_monitor_offset_to_detected_position(tmp_path):
    normal_path = tmp_path / "normal_chest_icon.png"
    normal_path.write_bytes(b"x")

    fake_detector = _FakeImageDetector(results={str(normal_path): (100, 50)})
    clicker = ChestClicker(
        fake_detector,
        _FakeMouseController(),
        {ChestType.NORMAL: str(normal_path)},
        monitor_offset=(-1920, 0),
    )

    sighting = clicker.locate(np.zeros((5, 5, 3), dtype=np.uint8))

    assert sighting.position == (100 + (-1920), 50 + 0)
