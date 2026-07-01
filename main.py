import time
from datetime import datetime
from pathlib import Path
from typing import Tuple

import pyautogui
import yaml

from src.application.bot_decision import ActionType, BotDecision
from src.application.bot_stats import BotStats
from src.application.interfaces import IMouseController
from src.application.stash_attempt_tracker import StashAttemptTracker
from src.domain.game_state import ChestType, GameState
from src.infrastructure.image_detector import ImageDetector
from src.infrastructure.inventory_monitor import InventoryMonitor
from src.infrastructure.mouse_controller import MouseController
from src.infrastructure.screen_capture import ScreenCapture
from src.interfaces.chest_clicker import ChestClicker
from src.interfaces.stash_clicker import StashClicker
from src.interfaces.stash_tab_switcher import StashTabSwitcher

CONFIG_PATH = Path(__file__).parent / "config.yaml"


def _load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as config_file:
        return yaml.safe_load(config_file)


def _template_path(templates_dir: str, filename: str) -> str:
    return str(Path(templates_dir) / filename)


def _log(message: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")


def _build_chest_clicker(
    config: dict,
    image_detector: ImageDetector,
    mouse_controller: IMouseController,
    monitor_offset: Tuple[int, int],
) -> ChestClicker:
    templates_dir = config["detection"]["templates_dir"]
    chest_filenames = config["detection"]["templates"]["chests"]
    chest_templates = {
        ChestType(chest_type): _template_path(templates_dir, filename)
        for chest_type, filename in chest_filenames.items()
    }
    return ChestClicker(image_detector, mouse_controller, chest_templates, monitor_offset)


def run() -> None:
    config = _load_config()

    pyautogui.FAILSAFE = config["mouse"]["failsafe"]

    templates_dir = config["detection"]["templates_dir"]
    image_detector = ImageDetector(confidence_threshold=config["detection"]["confidence_threshold"])
    screen_capture = ScreenCapture(monitor_index=config["screen_capture"]["monitor_index"])
    mouse_controller = MouseController(
        move_duration_range=(
            config["mouse"]["move_duration_min_seconds"],
            config["mouse"]["move_duration_max_seconds"],
        ),
        pre_click_delay_range=(
            config["mouse"]["pre_click_delay_min_seconds"],
            config["mouse"]["pre_click_delay_max_seconds"],
        ),
        restore_cursor_position=config["mouse"]["restore_cursor_position"],
    )

    monitor_offset = screen_capture.get_monitor_offset()
    chest_clicker = _build_chest_clicker(config, image_detector, mouse_controller, monitor_offset)
    stash_clicker = StashClicker(
        image_detector,
        mouse_controller,
        _template_path(templates_dir, config["detection"]["templates"]["stash_button"]),
        monitor_offset,
    )
    inventory_full_filenames = config["detection"]["templates"]["inventory_full"]
    inventory_monitor = InventoryMonitor(
        image_detector,
        [_template_path(templates_dir, filename) for filename in inventory_full_filenames],
    )
    tab_offsets = [tuple(offset) for offset in config["stash_tabs"]["offsets"]]
    stash_tab_switcher = StashTabSwitcher(mouse_controller, tab_offsets)
    bot_decision = BotDecision()

    loop_interval = config["loop"]["interval_seconds"]
    post_action_delay = config["loop"]["post_action_delay_seconds"]
    full_alert_check_delay = config["loop"]["full_alert_check_delay_seconds"]
    max_consecutive_full_attempts = config["loop"]["max_consecutive_full_attempts"]
    stash_attempt_tracker = StashAttemptTracker(max_attempts=max_consecutive_full_attempts)
    stats_summary_interval = config["loop"]["stats_summary_interval_minutes"] * 60
    bot_stats = BotStats()
    last_summary_at = time.monotonic()

    _log("TBH Bot iniciado. Mova o mouse para o canto superior esquerdo da tela para parar.")

    try:
        while True:
            screenshot = screen_capture.capture()
            state = GameState(
                inventory_full=inventory_monitor.is_full(screenshot),
                visible_chest=chest_clicker.locate(screenshot),
                stash_button_position=stash_clicker.locate(screenshot),
            )
            action = bot_decision.decide(state)

            if action.action_type == ActionType.STASH:
                _log(f"[stash] clicando em {action.position}")
                stash_clicker.click(action.position)
                bot_stats.record_stash_click()

                if stash_attempt_tracker.record_attempt():
                    _log("[stash] inventario nao esvaziou apos varias tentativas - trocando de aba da stash")
                    stash_tab_switcher.switch_to_next_tab(action.position)
                    bot_stats.record_tab_switch()

                time.sleep(post_action_delay)
            elif action.action_type == ActionType.OPEN_CHEST:
                chest_type = state.visible_chest.chest_type
                _log(f"[chest:{chest_type.value}] clicando em {action.position}")
                chest_clicker.click(action.position)
                bot_stats.record_chest_opened(chest_type)

                time.sleep(full_alert_check_delay)
                alert_screenshot = screen_capture.capture()
                if inventory_monitor.is_full(alert_screenshot):
                    _log("[inventory] alerta/icone de inventario cheio detectado apos abrir chest")
                    stash_position = stash_clicker.locate(alert_screenshot)
                    if stash_position is not None:
                        _log(f"[stash] clicando em {stash_position}")
                        stash_clicker.click(stash_position)
                        bot_stats.record_stash_click()
                        if stash_attempt_tracker.record_attempt():
                            _log("[stash] inventario nao esvaziou apos varias tentativas - trocando de aba da stash")
                            stash_tab_switcher.switch_to_next_tab(stash_position)
                            bot_stats.record_tab_switch()
                else:
                    stash_attempt_tracker.reset()

                time.sleep(post_action_delay)
            else:
                time.sleep(loop_interval)

            if time.monotonic() - last_summary_at >= stats_summary_interval:
                _log(f"[stats] {bot_stats.summary()}")
                last_summary_at = time.monotonic()
    except pyautogui.FailSafeException:
        _log("Failsafe ativado. Bot interrompido.")
        _log(f"[stats] {bot_stats.summary()}")
    except KeyboardInterrupt:
        _log("Interrompido pelo usuário.")
        _log(f"[stats] {bot_stats.summary()}")


if __name__ == "__main__":
    run()
