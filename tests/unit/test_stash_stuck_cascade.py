from src.application.stash_attempt_tracker import StashAttemptTracker
from src.interfaces.stash_tab_switcher import StashTabSwitcher


class _FakeMouseController:
    def __init__(self):
        self.clicked_positions = []

    def click(self, position):
        self.clicked_positions.append(position)


def test_bot_keeps_advancing_tabs_when_every_tab_stays_full():
    # Simula main.py: a cada acao STASH, registra a tentativa; se o
    # contador disparar, troca de aba. Aqui simulamos que o inventario
    # NUNCA esvazia (todas as 6 abas estao cheias), entao essa sequencia
    # deveria continuar avancando de aba em aba, sem nunca "travar"
    # tentando a mesma aba para sempre.
    offsets = [(-173, -339), (-127, -339), (-83, -339), (-41, -339), (1, -339), (43, -339)]
    fake_mouse = _FakeMouseController()
    switcher = StashTabSwitcher(fake_mouse, offsets)
    tracker = StashAttemptTracker(max_attempts=3)

    stash_button_position = (1000, 700)
    total_stash_clicks = 18  # 3 ciclos completos de troca (18 / 3 = 6 trocas)

    for _ in range(total_stash_clicks):
        fake_mouse.click(stash_button_position)  # simula o clique normal em Stash All
        if tracker.record_attempt():
            switcher.switch_to_next_tab(stash_button_position)

    tab_switch_clicks = [pos for pos in fake_mouse.clicked_positions if pos != stash_button_position]

    # 18 tentativas com limite 3 -> deveria ter trocado de aba 6 vezes.
    assert len(tab_switch_clicks) == 6

    # As trocas devem ciclar por TODAS as 6 abas, nao repetir a mesma.
    assert len(set(tab_switch_clicks)) == 6
