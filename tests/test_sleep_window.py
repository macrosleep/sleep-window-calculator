import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sleep_window import calculate, weekly_adjustment


def test_reference_example():
    # 5.5 h average sleep, 88% efficiency, need score 11, wake 07:00
    r = calculate(diary_nights=7, avg_total_sleep_min=330, sleep_efficiency_pct=88,
                  sleep_need_score=11, wake_time="07:00")
    assert r.initial_window_min == 360
    assert r.earliest_bedtime == "01:00"
    assert r.weekly_adjustment_min == 15
    assert r.next_window_min == 375


def test_safety_brake():
    # Low efficiency but already very sleepy: do not compress.
    assert weekly_adjustment(75, 14) == 0
    assert weekly_adjustment(75, 9) == -15


def test_titration_table():
    assert weekly_adjustment(90, 13) == 30
    assert weekly_adjustment(90, 10) == 15
    assert weekly_adjustment(90, 9) == 0
    assert weekly_adjustment(82, 15) == 0


def test_floor_and_diary_gate():
    r = calculate(diary_nights=5, avg_total_sleep_min=280, sleep_efficiency_pct=70,
                  sleep_need_score=8, current_window_min=360)
    assert r.initial_window_min == 360
    assert r.next_window_min == 360  # floor blocks the -15 step
    try:
        calculate(diary_nights=4, avg_total_sleep_min=330, sleep_efficiency_pct=88,
                  sleep_need_score=11)
        raise AssertionError("should require 5 diary nights")
    except ValueError:
        pass
