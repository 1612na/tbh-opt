from src.application.bot_decision import ActionType, BotDecision
from src.domain.game_state import ChestSighting, ChestType, GameState


def test_decide_returns_wait_when_nothing_detected():
    state = GameState(inventory_full=False, visible_chest=None, stash_button_position=None)

    action = BotDecision().decide(state)

    assert action.action_type == ActionType.WAIT
    assert action.position is None


def test_decide_returns_open_chest_when_chest_visible_and_not_full():
    sighting = ChestSighting(ChestType.RARE, (100, 200))
    state = GameState(inventory_full=False, visible_chest=sighting, stash_button_position=None)

    action = BotDecision().decide(state)

    assert action.action_type == ActionType.OPEN_CHEST
    assert action.position == (100, 200)


def test_decide_returns_stash_when_full_and_button_found():
    state = GameState(inventory_full=True, visible_chest=None, stash_button_position=(50, 60))

    action = BotDecision().decide(state)

    assert action.action_type == ActionType.STASH
    assert action.position == (50, 60)


def test_decide_returns_wait_when_full_but_button_not_found():
    state = GameState(inventory_full=True, visible_chest=None, stash_button_position=None)

    action = BotDecision().decide(state)

    assert action.action_type == ActionType.WAIT


def test_decide_prioritizes_stash_over_chest_when_full():
    sighting = ChestSighting(ChestType.NORMAL, (1, 2))
    state = GameState(inventory_full=True, visible_chest=sighting, stash_button_position=(50, 60))

    action = BotDecision().decide(state)

    assert action.action_type == ActionType.STASH
    assert action.position == (50, 60)
