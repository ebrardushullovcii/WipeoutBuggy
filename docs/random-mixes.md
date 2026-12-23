# Ranking every weapon and effect at once

`sim/mixes.mjs` gives each simulated player **three random weapons and two random effects**, plays thousands of rounds, and works out how many points of winning each item adds. Every round says something about five items at once, so it needs far fewer rounds than testing them one by one.

**It only measures. It never changes a number of the game.** And it only counts wins: an item at the bottom can still be the most fun.

## Run it

From the repo folder, with Node 22 or newer:

```
node sim/mixes.mjs            4,000 rounds
node sim/mixes.mjs 600        a quick look, only good for finding big problems
```

It took 3 to 8 minutes on a cloud computer, depending on the version and what else was running. It keeps the last result in `sim/out` and says what moved since then, so **run it before and after a big change.**

| Setting | What it does |
|---|---|
| `READY=now` or `READY=15` | Only these weapons. Without it, all of them, finished or not |
| `MAP=Redwater`, `CAR=today`, `WORKERS=3` | As in the other checks |
| `DIFFICULTY=Medium`, `STYLES=car,mixed` | Other difficulty, only some ways of playing |
| `HEALTH=1.6` | How tough enemies are. Without it, it looks for a value where about half the rounds are won, because differences disappear when nearly everybody wins |
| `SEED=2` | Other rounds, to see what stays |
| `RETEST=0` | Leaves out the second look on new seeds |
| `ROAM=1` | Surfers leave the roads. Works once `sim/roam-run.mjs` from the new package is in `main` |

In PowerShell a setting goes in front: `$env:READY='now'; node sim/mixes.mjs`

## Read it

- **`Bubble blower +7 ±2 *`** means: 7 points more wins than the average weapon, give or take 2. Only the `*` ones are clearly more than luck.
- **"Both halves agree by 0.9"** compares one half of the rounds with the other. Below 0.5, play more rounds before believing the order.
- **"Depends on the player"** marks items that are strong for one way of playing and not for another.
- **Weapons that merge** should clearly do more than the two alone. A merge near 0 isn't worth the trouble.
- **"Played again on new seeds"** is the honest number. Whatever ends up on top was also lucky, so quote this one. The expected number next to it is usually too extreme.
- **"Look at these first"** lists what's broken rather than weak: waves that never end, impossible numbers, weapons that do no damage.

## First result

Measured on 23 December 2026 with the newer enemies and harder waves of `next`, and the updated simulation from the branch `claude/project-thread-dcy3mv` at `7013b66`: two runs of 4,000 rounds with different seeds, Hard, coast, new buggy, enemy health ×1.2, all weapons and 20 effects, 57% won. Average of the two:

| | Strongest | Weakest |
|---|---|---|
| Weapons | Seagull swarm +14, Bubble blower +8, Whale drop +7, Inflatable flamingo +7 | Coconut mortar −10, Fire trail −9, Saw wheels −8, Sunscreen slick −6 |
| Effects | More at once +7, Air time +7 | Lucky −7, Big tank −5, Snacks −4 |

- **The ends hold up.** Seagull swarm and Air time were near the top and Fire trail at or near the bottom in all eight full runs of that day, with three versions of the waves and enemies.
- **The stated error is honest.** The runs of one version differed by as much as the ±2 says.
- **One run isn't a ranking of places.** Roof tower got −1 and +6. The middle moves around, and with 20 effects even more.
- On new seeds, the best mixes won 85 and 92%, middle ones 44 and 52%, and the worst 26%.
- **Merging two weapons brings only about 4 points** more than the two alone would explain.
- Surfers stayed on the roads in these runs.

These are leads for later, not a request to change anything.

## What it can't tell

- Every weapon comes at level 3 in wave 6. **A weapon that only gets good late, or is only good early, looks average.**
- **The simulation has to know the newest tables.** An older `sim/` ignored the new columns `HealthGrows`, `ShrugsOff`, `LeastDamage` and `WaterTaken` in `enemies.csv`, and wins fell from 46% to 1% within an hour. If `sim/game.mjs` doesn't mention `HealthGrows`, don't trust the ranking, and distrust every sudden jump like this one.
- It plays with the simulation's rules, and its mistakes. Take the top and bottom few as leads, try them in the game, and only then change something.
- A few points up or down are nothing. For one item with 4,000 rounds, about 6 points is the smallest difference it can call clear.

The idea behind it, and what else is worth testing, is in [testing-the-game.md](testing-the-game.md).
