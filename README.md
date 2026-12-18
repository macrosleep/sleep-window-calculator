# Sleep Window Calculator

A small, dependency-free Python tool that turns a week of sleep-diary averages
into an educational **sleep window** (time-in-bed plan) and a weekly adjustment,
using the two-signal titration rule published in the U.S. Department of
Veterans Affairs (VA) self-guided insomnia manual: sleep efficiency **plus**
daytime sleep need, so the window is never compressed further when someone is
already very sleepy in the daytime.

> **Educational habit-planning aid only.** This tool does not diagnose or treat
> insomnia or any other condition and is not a substitute for clinical care.
> Read the safety screening below before using any sleep-restriction approach.

## Quick start

No dependencies. Python 3.10+.

```bash
python3 sleep_window.py \
  --diary-nights 7 \
  --avg-sleep-min 330 \
  --sleep-efficiency 88 \
  --sleep-need-score 11 \
  --wake-time 07:00
```

Output:

```text
Initial sleep window: 360 min (6.00 h)
Earliest bedtime for wake time 07:00: 01:00
Weekly adjustment: +15 min -> next window 375 min
```

Add `--json` for machine-readable output, and `--current-window-min` when
titrating an existing plan instead of starting a new one.

## Inputs

| Input | Meaning |
|---|---|
| `--diary-nights` | Complete sleep-diary nights. The tool refuses to calculate below 5, matching the VA diary gate. |
| `--avg-sleep-min` | Average total sleep per night over the diary period, in minutes (including naps). |
| `--sleep-efficiency` | Average sleep efficiency: total sleep ÷ time in bed × 100. |
| `--sleep-need-score` | Spielman sleep-need questionnaire total: 4 items scored 1–5 (daytime tiredness, sleepiness, napping/dozing, perceived sleep adequacy), range 4–20. |
| `--wake-time` | Fixed wake time (`HH:MM`), kept seven days a week and no later than the earliest time you must get up that week. |

## How it calculates

**Initial window** = average total sleep + 30 minutes, rounded to the nearest
15 minutes, with a floor. The default floor here is **360 minutes (6 hours)**,
a conservative choice for unsupervised use; the VA manual floor is 330 minutes
(5.5 hours) in a clinician-supported context — pass `--floor-min 330` to
reproduce the manual's floor. The earliest bedtime is counted back from the
fixed wake time; go to bed only when sleepy, and not before that time.

**Weekly adjustment** (reassess after at least one week, not night by night):

| Last week's sleep efficiency | Sleep-need score | Adjustment |
|---|---|---|
| ≥ 85% | ≥ 13 | +30 min |
| ≥ 85% | 10–12 | +15 min |
| ≥ 85% | ≤ 9 | no change |
| 80–84% | any | no change |
| < 80% | > 9 | no change — safety brake: already sleepy, do not compress |
| < 80% | ≤ 9 | −15 min (never below the floor) |

The daytime-sleepiness brake is the point of the two-signal rule: single-signal
rules that only look at efficiency can keep shrinking the window of someone who
is already struggling to stay awake.

## Safety screening — do not self-apply sleep restriction if any apply

Talk to a clinician first, and do not use a compressed sleep window, if you
have: bipolar disorder or mania history, epilepsy/seizures, psychosis,
untreated or suspected sleep apnea (loud snoring, witnessed breathing pauses,
morning headaches), restless legs syndrome, parasomnias such as sleepwalking,
excessive daytime sleepiness, a safety-critical job (driving, heavy machinery,
working at height), fall risk, shift/night work, pregnancy, or a major illness
or recent surgery. Never drive drowsy. If you have thoughts of harming
yourself, seek urgent help from local emergency or crisis services.

## Sources

- U.S. Department of Veterans Affairs, *Improve Your Sleep: A Self-Guided
  Approach for Veterans with Insomnia* (manual underlying the VA CBT-i Coach /
  Insomnia Coach apps): diary gate, window formula, sleep-need questionnaire,
  and the two-signal weekly titration table.
- Carney et al. (2012), consensus sleep diary fields.
- Spielman et al. (1987), sleep restriction therapy; Bootzin, stimulus control.

This implementation is original code written from the published method; it
contains no VA code, text, or branding, and implies no endorsement by the VA.

## Tests

```bash
python3 -m pytest tests/   # or run the test functions with any runner
```

## License

MIT — see [LICENSE](LICENSE).

---

Built by **MacroSleep** (DreamMeng LLC) — sleep-age assessment and CBT-I-based
sleep-habit coaching. Learn more at [macrosleep.org](https://macrosleep.org).
