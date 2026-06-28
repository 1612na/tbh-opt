import pyautogui

from src.infrastructure.mouse_controller import MouseController


def test_click_moves_to_position_then_clicks(monkeypatch):
    move_calls = []
    click_calls = []
    sleep_calls = []

    monkeypatch.setattr(pyautogui, "position", lambda: (10, 20))
    monkeypatch.setattr(pyautogui, "moveTo", lambda x, y, duration: move_calls.append((x, y, duration)))
    monkeypatch.setattr(pyautogui, "click", lambda: click_calls.append(True))
    monkeypatch.setattr("src.infrastructure.mouse_controller.time.sleep", lambda seconds: sleep_calls.append(seconds))
    monkeypatch.setattr("src.infrastructure.mouse_controller.random.uniform", lambda a, b: a)

    controller = MouseController(move_duration_range=(0.3, 0.8), pre_click_delay_range=(0.05, 0.2))
    controller.click((123, 456))

    assert move_calls == [(123, 456, 0.3)]
    assert sleep_calls == [0.05]
    assert click_calls == [True]


def test_click_uses_random_duration_within_configured_range(monkeypatch):
    captured_durations = []

    monkeypatch.setattr(pyautogui, "position", lambda: (0, 0))
    monkeypatch.setattr(pyautogui, "moveTo", lambda x, y, duration: captured_durations.append(duration))
    monkeypatch.setattr(pyautogui, "click", lambda: None)
    monkeypatch.setattr("src.infrastructure.mouse_controller.time.sleep", lambda seconds: None)

    controller = MouseController(move_duration_range=(0.3, 0.8), pre_click_delay_range=(0.05, 0.2))
    controller.click((0, 0))

    assert 0.3 <= captured_durations[0] <= 0.8


def test_click_does_not_restore_cursor_by_default(monkeypatch):
    move_calls = []

    monkeypatch.setattr(pyautogui, "position", lambda: (10, 20))
    monkeypatch.setattr(pyautogui, "moveTo", lambda x, y, duration: move_calls.append((x, y)))
    monkeypatch.setattr(pyautogui, "click", lambda: None)
    monkeypatch.setattr("src.infrastructure.mouse_controller.time.sleep", lambda seconds: None)

    controller = MouseController(move_duration_range=(0.1, 0.1), pre_click_delay_range=(0.0, 0.0))
    controller.click((123, 456))

    assert move_calls == [(123, 456)]


def test_click_restores_cursor_to_original_position_when_enabled(monkeypatch):
    move_calls = []

    monkeypatch.setattr(pyautogui, "position", lambda: (10, 20))
    monkeypatch.setattr(pyautogui, "moveTo", lambda x, y, duration: move_calls.append((x, y)))
    monkeypatch.setattr(pyautogui, "click", lambda: None)
    monkeypatch.setattr("src.infrastructure.mouse_controller.time.sleep", lambda seconds: None)

    controller = MouseController(
        move_duration_range=(0.1, 0.1),
        pre_click_delay_range=(0.0, 0.0),
        restore_cursor_position=True,
    )
    controller.click((123, 456))

    assert move_calls == [(123, 456), (10, 20)]
