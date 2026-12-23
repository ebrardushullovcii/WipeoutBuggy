# Balance

**Status:** every number has a first version, and all the files load. Tuning isn't finished. It stopped on the Mac and continues on the PC.

The numbers are in [data](../data/README.md) and the simulation is in `sim`. All results below come from simulated players, not real ones.

## How a normal round goes

Medium, average player, mixing buggy and towers. Pausing to build isn't counted.

| Starts at | Wave | What happens | Most on screen | Towers | Best tier |
|---:|---:|---|---:|---:|---:|
| 0:00 | 1 | One road, 18 surfers, one tower | 18 | 1 | 0 |
| 2:30 | 3 | First tower breakers | 34 | 3 | 0 |
| 3:50 | 4 | Second road | 44 | 4 | 1 |
| 5:05 | 5 | First kite surfers. The tank usually takes its first hits | 51 | 4–5 | 2 |
| 6:30 | 6 | First car hunters | 63 | 6 | 2 |
| 7:55 | 7 | Third road, first crowd carriers | 84 | 6 | 3 |
| 9:40 | 8 | **Surf van**, the halfway boss | 70 | 7 | 3 |
| 11:15 | 9 | Lots of kite surfers | 99 | 7 | 3–4 |
| 14:20 | 11 | Fourth road and a pack of hunters | 148 | 9 | 4–5 |
| 17:35 | 13 | Air raid | 204 | 9 | 5–6 |
| 19:05 | 14 | Everything at once | 217 | 9 | 6 |
| 20:55 | 15 | **Board giant**, the final boss | 207 | 9 | 6 |
| 22:35 | | Win | | | |

## Win rates

| | Buggy-focused | Mixed | Tower-focused | Measured |
|---|---:|---:|---:|---|
| Easy | 94% | 96% | 90% | Before the last change |
| **Medium** | **85%** | **77%** | **67%** | **Current numbers** |
| Hard | 68% | 54% | 34% | Before the last change |
| 5 waves, easy | 100% | 100% | 100% | Before the last change |
| 5 waves, medium | 98% | 95% | 100% | Before the last change |
| 5 waves, hard | 80% | 80% | 88% | Before the last change |

Each number is 40 to 60 rounds, so read it as give or take 5 to 7 points. The last change made towers 15% stronger and the two highest weapon levels slightly weaker.

On medium, the buggy does 73%, 71% and 45% of the damage in those three styles.

## Paying or waiting

- Paying empties the tower's own bar. The free upgrade can be any tier the tower may take next.
- Prices go 60, 110, 220, 400, 650 and 1000 XP. The bars are shorter: 45, 75, 130, 210, 320 and 480.
- **Pay early** for towers on quiet roads, because their bars barely move.
- **Wait** for busy towers. They fill a bar in roughly one to three waves.
- **Pay late** only when you need the tower now, like before a boss.

A simulated player who decides per tower pays 13 to 15 times with a nearly empty bar, 4 to 5 times midway and about once with a nearly full one. They also get 9 to 18 free upgrades. Only waiting looked worst for mixed play. The other habits were too close to call, so this choice needs more rounds.

## What the checks caught

- **The buggy killed everything at the ships,** so towers did nothing. Its first weapon is now much weaker.
- **Water cannons could hold a road forever** by pushing. Surfers now resist a second push or freeze for 2.5 seconds.
- **Stopping at tier 3 beat going for tier 6.** High tiers are now cheaper and stronger.
- **Some weapons got weaker per hit as they leveled up.** The files now refuse to load if that happens.
- **Super weapons came too late.** Loot now offers things you own 4 times as often. Aiming for Pinball got it in 83 to 88% of buggy and mixed rounds and 54% of tower rounds, usually by wave 12 or 13.

## My choices, not yours

Change any of these if they feel wrong:

- Paying to fix a knocked-out tower costs a quarter of its build price. Parking next to it takes 3 seconds.
- The drive-thru fully repairs the car in 4 seconds, then needs 40 seconds before it works again.
- The tank looks damaged below 70% health and critical below 35%. It never heals during a round.
- The surf van and board giant are the bosses on the coast.
- The 5-wave version has no loot, so the personal wave levels up by itself.

## Least sure about

1. **How often surfers hit you.** This depends on how the car really handles. The simulation guesses how well people dodge.
2. **Tower-focused play.** It's still the weakest style, and it needs some loot. Skipping all loot almost never won.
3. **Tank damage.** Nearly all of it comes from kite surfers. In the 5-wave version the tank is hardly ever hit.
4. **The water cannon.** In one earlier check, tower-focused players on hard never won without it. The other towers got stronger since, but I haven't rechecked.
5. **The other bosses.** The kite captain was far too hard halfway through. I weakened him and the shark rider without testing again.

A simulation also can't tell whether driving is fun, whether a crowd is readable, or whether pausing to build breaks the flow. It ignores hills and obstacles, and uses a guessed average speed.

## What to watch in the first playtest

- Does the first tower help in waves 1 to 3, or do you clear everything yourself?
- Can you kill the whole crowd at the ship? If so, the start is too easy.
- How often do you need the drive-thru? The simulation says about once per wave.
- Does wave 5 feel tense if the tank never gets hit?
- Do you look at a tower's bar before you pay?

## Next steps for whoever continues

The PC needs Node 22 or newer and nothing else. Run these from the repo folder:

1. `node sim/load.mjs` checks the files.
2. `node sim/rounds.mjs 60 Easy,Hard` and `node sim/rounds.mjs 40 Easy,Medium,Hard Playtest` fill in the results that predate the last change.
3. Bring tower-focused play on hard up to about 45%, and buggy-focused down to about 60%. Raise base tower damage in `data/tower_stats.csv` or lower weapon levels 4 and 5 in `data/weapon_levels.csv`.
4. `node sim/check.mjs paths 60` shows whether the water cannon is still a must and whether any path is weak.
5. `node sim/check.mjs wait 100` settles paying against waiting. Deciding per tower should clearly beat always paying and always waiting. If it doesn't, change `data/tower_bars.csv`.
6. `node sim/check.mjs bosses 40`, then `tiers`, `super`, `effects`, `weapons`, `drivers`, `extremes` and `endless` in place of `bosses`. Drivers and the garage haven't been tested at all.
7. Put more pressure on the tank in the 5-wave version, for example with a few kite surfers if they're ready.
8. The tower squares come from an unfinished map file. When the map is done, run `node sim/import-map.mjs <map-coast folder>` and repeat step 2.
