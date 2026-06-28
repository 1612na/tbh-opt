from src.application.stash_attempt_tracker import StashAttemptTracker


def test_record_attempt_returns_false_before_reaching_threshold():
    tracker = StashAttemptTracker(max_attempts=3)

    assert tracker.record_attempt() is False
    assert tracker.record_attempt() is False


def test_record_attempt_returns_true_on_reaching_threshold_and_resets():
    tracker = StashAttemptTracker(max_attempts=3)

    tracker.record_attempt()
    tracker.record_attempt()
    assert tracker.record_attempt() is True


def test_record_attempt_keeps_triggering_every_threshold_when_never_resolved():
    # Simula o cenario real: TODAS as abas da stash continuam cheias para
    # sempre (inventario nunca esvazia). O contador deve continuar
    # disparando a cada N tentativas, indefinidamente - nao deve "travar"
    # depois da primeira troca de aba.
    tracker = StashAttemptTracker(max_attempts=3)

    results = [tracker.record_attempt() for _ in range(12)]

    assert results == [
        False, False, True,
        False, False, True,
        False, False, True,
        False, False, True,
    ]


def test_reset_clears_progress_toward_threshold():
    tracker = StashAttemptTracker(max_attempts=3)

    tracker.record_attempt()
    tracker.record_attempt()
    tracker.reset()

    assert tracker.record_attempt() is False
    assert tracker.record_attempt() is False
    assert tracker.record_attempt() is True
