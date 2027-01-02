# Are the seven long races fair?

**Counted by agents on 2 January 2027, not decided by the owner.** 3,080 races with the average robot in the buggy on the seven long tracks: 220 for each track and garage, 840 of them on another computer. The code is that of commit `66e7260b`, so later changes to the races aren't in here.

**A new buggy gets a fair race on every track.** It wins 45 to 56%, and every one of the races was finished: nobody missed the plane or ran out of time. **Upgrades bring 14 points on average,** and the goal is 10 to 15, see [decisions.md](../decisions.md). Single tracks are further off.

| Track | New buggy wins | Fully upgraded | Difference | Mean place | Middle time |
|---|---:|---:|---:|---:|---:|
| Salt Rush | 56% | 70% | +14 (±9) | 2.0 / 1.6 | 254 / 211 s |
| Pipe Dream | 45% | 55% | +9 (±9) | 2.0 / 2.0 | 251 / 212 s |
| Down the Drain | 50% | 61% | +11 (±9) | 1.7 / 1.6 | 224 / 196 s |
| Abandon Ship | 47% | 53% | +6 (±9) | 2.1 / 2.1 | 247 / 210 s |
| Short Cut | 48% | 70% | +22 (±9) | 2.2 / 1.7 | 254 / 213 s |
| Final Boarding Call | 54% | 74% | +20 (±9) | 1.8 / 1.6 | 251 / 212 s |
| Black Run | 50% | 65% | +15 (±9) | 2.2 / 1.7 | 249 / 212 s |
| **All** | 50% | 64% | +14 (±3) | | |

A win rate can be 7 points off by chance. The difference is given with its own margin.

- **Short Cut and Final Boarding Call** give the most for upgrades and are probably above the goal. `UpgradeHelpLong` in `race_tracks.csv` is the number to lower for that.
- **Abandon Ship** gives the least for upgrades, and 0.4 is its `UpgradeHelpLong`. It may still be within the goal, the margin is too wide to say.
- **No race is decided early.** Whoever leads after a third of the way wins 24% of the time, after two thirds 33%, at nine tenths 47%.
- **Driving slowly on Short Cut is no fault.** The new buggy does it almost only on the shortcuts through the corn, and it wins about as often with them as without.

**What this doesn't say.** The robots never use a car's own trick, so no two cars can be compared with it. Good and careful drivers and the items weren't counted.

To repeat it, with the long tracks in `MAPS` (see [harness.md](../harness.md)):

```
python3 harness/race_fairness.py run --maps MAPS --out harness/runs/race-tracks.jsonl --races 160
python3 harness/race_fairness.py summarize harness/runs/race-tracks.jsonl
```
