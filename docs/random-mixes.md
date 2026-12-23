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

Measured on 23 December 2026 with `next` at `d2b8658`, **before the newer enemies and harder waves came in**: two runs of 4,000 rounds with different seeds, Hard, coast, new buggy, enemy health ×1.6, all weapons and 20 effects, 46% won. Average of the two:

| | Strongest | Weakest |
|---|---|---|
| Weapons | Seagull swarm +11, UFO +6, Inflatable flamingo +6, Beach ball +6 | Fire trail −11, Saw wheels −6, Coconut mortar −6, Sunscreen slick −6 |
| Effects | More at once +8, Air time +8, Bigger area +7 | Last stand −7, Big tank −7, Lucky −5 |

- **The stated error is honest.** The two runs differed by as much as the ±2 says, and so did four earlier ones on `main`.
- **One run isn't a ranking of places.** Beach ball got +3 and +10. The ends of the list stay, the middle moves around.
- On new seeds, the best mixes won 73 and 84%, middle ones 41 and 52%, and the worst 15 and 35%.
- **Merging two weapons brings about 6 or 7 points** more than the two alone would explain.
- Four runs with the older numbers in `main` had Seagull swarm and Air time near the top and Fire trail at the bottom too.

These are leads for later, not a request to change anything.

## What it can't tell

- Every weapon comes at level 3 in wave 6. **A weapon that only gets good late, or is only good early, looks average.**
- **The simulation has to know the newest tables.** With `next` at `ec681f2`, wins fell from 46% to 1%, because `sim/` ignores the new columns `HealthGrows`, `ShrugsOff`, `LeastDamage` and `WaterTaken` in `enemies.csv`. Surfers in kitchen armor then get far too tough. Rank again once `sim/` knows them, and distrust every sudden jump like this one.
- It plays with the simulation's rules, and its mistakes. Take the top and bottom few as leads, try them in the game, and only then change something.
- A few points up or down are nothing. For one item with 4,000 rounds, about 6 points is the smallest difference it can call clear.

The idea behind it, and what else is worth testing, is in [testing-the-game.md](testing-the-game.md).
