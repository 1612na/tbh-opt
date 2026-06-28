from src.interfaces.stash_tab_switcher import StashTabSwitcher


class _FakeMouseController:
    def __init__(self):
        self.clicked_positions = []

    def click(self, position):
        self.clicked_positions.append(position)


def test_switch_to_next_tab_clicks_second_tab_offset_first():
    fake_mouse = _FakeMouseController()
    offsets = [(-100, -300), (-50, -300), (0, -300)]
    switcher = StashTabSwitcher(fake_mouse, offsets)

    switcher.switch_to_next_tab(stash_button_position=(1000, 700))

    assert fake_mouse.clicked_positions == [(950, 400)]


def test_switch_to_next_tab_cycles_through_all_offsets_then_wraps():
    fake_mouse = _FakeMouseController()
    offsets = [(-100, -300), (-50, -300), (0, -300)]
    switcher = StashTabSwitcher(fake_mouse, offsets)

    anchor = (1000, 700)
    for _ in range(4):
        switcher.switch_to_next_tab(anchor)

    assert fake_mouse.clicked_positions == [
        (950, 400),
        (1000, 400),
        (900, 400),
        (950, 400),
    ]


def test_switch_to_next_tab_applies_offset_to_given_anchor():
    fake_mouse = _FakeMouseController()
    switcher = StashTabSwitcher(fake_mouse, tab_offsets=[(10, 20)])

    switcher.switch_to_next_tab(stash_button_position=(500, 500))

    assert fake_mouse.clicked_positions == [(510, 520)]
