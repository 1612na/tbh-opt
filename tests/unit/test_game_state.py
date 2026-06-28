from src.domain.game_state import ChestSighting, ChestType, GameState


def test_chest_type_values():
    assert ChestType.NORMAL.value == "normal"
    assert ChestType.RARE.value == "rare"
    assert ChestType.BOSS.value == "boss"


def test_chest_sighting_equality_by_value():
    first = ChestSighting(ChestType.RARE, (10, 20))
    second = ChestSighting(ChestType.RARE, (10, 20))

    assert first == second


def test_game_state_equality_by_value():
    state_a = GameState(inventory_full=False, visible_chest=None, stash_button_position=None)
    state_b = GameState(inventory_full=False, visible_chest=None, stash_button_position=None)

    assert state_a == state_b


def test_game_state_is_immutable():
    state = GameState(inventory_full=False, visible_chest=None, stash_button_position=None)

    try:
        state.inventory_full = True
        assert False, "expected FrozenInstanceError"
    except AttributeError:
        pass
