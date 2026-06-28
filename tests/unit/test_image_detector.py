import cv2
import numpy as np
import pytest

from src.infrastructure.image_detector import ImageDetector


def _make_flat_image(width: int, height: int, color: tuple) -> np.ndarray:
    image = np.zeros((height, width, 3), dtype=np.uint8)
    image[:, :] = color
    return image


def _make_textured_template(width: int, height: int) -> np.ndarray:
    template = np.zeros((height, width, 3), dtype=np.uint8)
    for y in range(height):
        for x in range(width):
            template[y, x] = ((x * 13) % 256, (y * 17) % 256, ((x + y) * 7) % 256)
    return template


@pytest.fixture
def template_path(tmp_path):
    template = _make_textured_template(20, 20)
    path = tmp_path / "template.png"
    cv2.imwrite(str(path), template)
    return str(path)


def test_find_returns_center_when_match_above_threshold(template_path):
    screenshot = _make_flat_image(100, 100, (200, 200, 200))
    template = cv2.imread(template_path)
    screenshot[40:60, 30:50] = template

    detector = ImageDetector(confidence_threshold=0.9)
    result = detector.find(template_path, screenshot)

    assert result == (30 + 10, 40 + 10)


def test_find_returns_none_when_no_match(template_path):
    screenshot = _make_flat_image(100, 100, (200, 200, 200))

    detector = ImageDetector(confidence_threshold=0.95)
    result = detector.find(template_path, screenshot)

    assert result is None


def test_find_raises_when_template_file_missing(tmp_path):
    screenshot = _make_flat_image(100, 100, (200, 200, 200))
    missing_path = str(tmp_path / "missing.png")

    detector = ImageDetector(confidence_threshold=0.8)

    with pytest.raises(FileNotFoundError):
        detector.find(missing_path, screenshot)


def test_find_caches_template_after_first_load(template_path, monkeypatch):
    screenshot = _make_flat_image(100, 100, (200, 200, 200))
    detector = ImageDetector(confidence_threshold=0.5)

    original_imread = cv2.imread
    call_count = {"count": 0}

    def counting_imread(*args, **kwargs):
        call_count["count"] += 1
        return original_imread(*args, **kwargs)

    monkeypatch.setattr(cv2, "imread", counting_imread)

    detector.find(template_path, screenshot)
    detector.find(template_path, screenshot)

    assert call_count["count"] == 1
