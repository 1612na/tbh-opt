from src.application.bot_stats import BotStats
from src.domain.game_state import ChestType


def test_total_chests_opened_starts_at_zero():
    stats = BotStats()

    assert stats.total_chests_opened == 0


def test_record_chest_opened_counts_by_type():
    stats = BotStats()

    stats.record_chest_opened(ChestType.NORMAL)
    stats.record_chest_opened(ChestType.NORMAL)
    stats.record_chest_opened(ChestType.RARE)
    stats.record_chest_opened(ChestType.BOSS)

    assert stats.total_chests_opened == 4


def test_record_stash_click_and_tab_switch_are_tracked_independently():
    stats = BotStats()

    stats.record_stash_click()
    stats.record_stash_click()
    stats.record_tab_switch()

    summary = stats.summary()

    assert "Cliques em Stash All: 2" in summary
    assert "Trocas de aba: 1" in summary


def test_summary_includes_breakdown_for_every_chest_type():
    stats = BotStats()

    stats.record_chest_opened(ChestType.NORMAL)
    stats.record_chest_opened(ChestType.RARE)
    stats.record_chest_opened(ChestType.RARE)

    summary = stats.summary()

    assert "normal=1" in summary
    assert "rare=2" in summary
    assert "boss=0" in summary
    assert "total=3" in summary


def test_uptime_seconds_is_non_negative_and_increases():
    stats = BotStats()

    first_reading = stats.uptime_seconds
    second_reading = stats.uptime_seconds

    assert first_reading >= 0
    assert second_reading >= first_reading


def test_chests_per_hour_is_zero_when_nothing_opened():
    stats = BotStats()

    assert stats.chests_per_hour == 0.0
