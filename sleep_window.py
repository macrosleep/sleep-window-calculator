#!/usr/bin/env python3
"""Educational sleep-window calculator based on published CBT-I principles.

This is a habit-planning aid, not a medical device and not a substitute for
clinical care. See README.md for safety screening and sources.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass


@dataclass
class Result:
    initial_window_min: int
    earliest_bedtime: str | None
    weekly_adjustment_min: int
    next_window_min: int
    floor_min: int
    notes: list[str]


def _round15(minutes: float) -> int:
    return int(round(minutes / 15) * 15)


def _bedtime(wake_time: str, window_min: int) -> str:
    hh, mm = (int(x) for x in wake_time.split(":"))
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        raise ValueError("wake time must be HH:MM in 24-hour format")
    total = (hh * 60 + mm - window_min) % (24 * 60)
    return f"{total // 60:02d}:{total % 60:02d}"


def weekly_adjustment(sleep_efficiency_pct: float, sleep_need_score: int) -> int:
    """VA-style two-signal titration: efficiency plus daytime sleep need.

    The sleep-need score acts as a brake: when someone is already very
    sleepy in the daytime, the window is not compressed further.
    """
    if not 0 <= sleep_efficiency_pct <= 100:
        raise ValueError("sleep efficiency must be between 0 and 100")
    if not 4 <= sleep_need_score <= 20:
        raise ValueError("sleep need score must be between 4 and 20 (4 items, 1-5 each)")
    if sleep_efficiency_pct >= 85:
        if sleep_need_score >= 13:
            return 30
        if sleep_need_score >= 10:
            return 15
        return 0
    if sleep_efficiency_pct >= 80:
        return 0
    return -15 if sleep_need_score <= 9 else 0


def calculate(
    *,
    diary_nights: int,
    avg_total_sleep_min: float,
    sleep_efficiency_pct: float,
    sleep_need_score: int,
    wake_time: str | None = None,
    current_window_min: int | None = None,
    floor_min: int = 360,
) -> Result:
    if diary_nights < 5:
        raise ValueError("at least 5 complete diary nights are required before calculating a window")
    if not 60 <= avg_total_sleep_min <= 960:
        raise ValueError("average total sleep must be between 60 and 960 minutes")
    if floor_min < 300:
        raise ValueError("floor must be at least 300 minutes")

    initial = max(floor_min, _round15(avg_total_sleep_min + 30))
    adjustment = weekly_adjustment(sleep_efficiency_pct, sleep_need_score)
    base = current_window_min if current_window_min is not None else initial
    next_window = max(floor_min, base + adjustment)

    notes = [
        "Keep the wake time fixed seven days a week; go to bed only when sleepy and not before the earliest bedtime.",
        "Reassess after at least one week, not night by night.",
    ]
    if adjustment == 0 and sleep_efficiency_pct < 80 and sleep_need_score > 9:
        notes.append("Safety brake applied: efficiency is low but daytime sleep need is high, so the window is not compressed.")
    if next_window == floor_min and base + adjustment < floor_min:
        notes.append("Floor applied: the window was not reduced below the configured minimum.")

    return Result(
        initial_window_min=initial,
        earliest_bedtime=_bedtime(wake_time, initial) if wake_time else None,
        weekly_adjustment_min=adjustment,
        next_window_min=next_window,
        floor_min=floor_min,
        notes=notes,
    )


def main() -> None:
    p = argparse.ArgumentParser(description="Educational CBT-I sleep-window calculator")
    p.add_argument("--diary-nights", type=int, required=True, help="complete diary nights (minimum 5)")
    p.add_argument("--avg-sleep-min", type=float, required=True, help="average total sleep per night, minutes")
    p.add_argument("--sleep-efficiency", type=float, required=True, help="average sleep efficiency, percent")
    p.add_argument("--sleep-need-score", type=int, required=True, help="Spielman sleep-need score, 4-20")
    p.add_argument("--wake-time", help="fixed wake time, HH:MM")
    p.add_argument("--current-window-min", type=int, help="current window if titrating an existing plan")
    p.add_argument("--floor-min", type=int, default=360,
                   help="minimum window (default 360, MacroSleep conservative floor; use 330 for the VA manual floor)")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args()

    try:
        result = calculate(
            diary_nights=args.diary_nights,
            avg_total_sleep_min=args.avg_sleep_min,
            sleep_efficiency_pct=args.sleep_efficiency,
            sleep_need_score=args.sleep_need_score,
            wake_time=args.wake_time,
            current_window_min=args.current_window_min,
            floor_min=args.floor_min,
        )
    except ValueError as exc:
        p.error(str(exc))

    if args.json:
        print(json.dumps(asdict(result), indent=2))
        return
    print(f"Initial sleep window: {result.initial_window_min} min ({result.initial_window_min / 60:.2f} h)")
    if result.earliest_bedtime:
        print(f"Earliest bedtime for wake time {args.wake_time}: {result.earliest_bedtime}")
    print(f"Weekly adjustment: {result.weekly_adjustment_min:+d} min -> next window {result.next_window_min} min")
    for note in result.notes:
        print(f"- {note}")
    print("Educational habit-planning aid only; not medical advice. See README safety screening.")


if __name__ == "__main__":
    main()
