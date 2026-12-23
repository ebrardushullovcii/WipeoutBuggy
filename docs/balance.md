# Balance

**Status:** the first full balance is done, on the final coast map. All three ways to play can win on every difficulty, and the 5-wave version is ready to try.

The numbers are in [data](../data/README.md) and the simulation is in `sim`. All results come from simulated players, not real ones.

## Win rates

| | Buggy-focused | Mixed | Tower-focused |
|---|---:|---:|---:|
| Easy | 98% | 98% | 98% |
| **Medium** | **87%** | **86%** | **76%** |
| Hard | 73% | 75% | 51% |
| 5 waves, easy, new player | 100% | 100% | 100% |
| 5 waves, medium | 93% | 94% | 98% |
| 5 waves, hard | 72% | 57% | 74% |

Each number is 100 to 130 rounds with an average player, except where it says new player. Luck alone moves them by up to 4 or 5 points. An earlier 100 rounds gave tower-focused play 84% on medium, so the truth is probably around 80%.

The gap between styles on hard was 34 points and is now about 24. The buggy does 67%, 62% and 36% of the damage in the three styles on medium.

## How a normal round goes

Medium, average player, mixing buggy and towers. Pausing to build isn't counted.

| Starts at | Wave | What happens | Most on screen | Towers | Best tier |
|---:|---:|---|---:|---:|---:|
| 0:00 | 1 | One road, 18 surfers | 18 | 2 | 0 |
| 2:20 | 3 | First tower breakers | 33 | 3 | 1 |
| 3:30 | 4 | Second road | 46 | 4 | 2 |
| 4:50 | 5 | First kite surfers. The tank takes its first hits | 50 | 4 | 2 |
| 6:10 | 6 | First car hunters | 64 | 6 | 3 |
| 7:30 | 7 | Third road, first crowd carriers | 86 | 6 | 3 |
| 9:15 | 8 | **Surf van**, the halfway boss | 73 | 7 | 4 |
| 10:50 | 9 | Lots of kite surfers | 105 | 7 | 4 |
| 13:55 | 11 | Fourth road and a pack of hunters | 155 | 9 | 5 |
| 17:10 | 13 | Air raid | 201 | 9 | 6 |
| 18:35 | 14 | Everything at once | 213 | 9 | 6 |
| 20:20 | 15 | **Board giant**, the final boss | 211 | 9 | 6 |
| 22:10 | | Win | | | |

## The 5-wave version

It only uses basic surfers, the water cannon and the freezer. It takes about 8 minutes without pauses.

| Wave | Roads | Surfers | Lasts |
|---:|---:|---:|---:|
| 1 | 1 | 18 | 1:15 |
| 2 | 1 | 38 | 1:20 |
| 3 | 2 | 88 | 1:30 |
| 4 | 3 | 150 | 1:45 |
| 5 | 4 | 230, then a last rush of 60 | 2:05 |

- **Before:** the tank was never hit. Tougher surfers didn't help, because it went from too easy to unfair within a small change.
- **Now:** new roads open in the last two waves, so you can't cover everything. On medium the tank is hit in the last wave in 52 to 85% of rounds. It usually ends at 81 to 97% health, and at 49 to 88% in a bad round.
- **Start on medium.** Even simulated beginners win 95 to 99% there. Easy is safe but calmer: the tank is only hit in the last wave in 27 to 60% of rounds.

## Super weapons

All 27 weapons and 14 super weapons have numbers now. Six weapons have models and can be offered: personal wave, shark pack, beach ball, coconut mortar, rubber duck army and boomerang surfboard.

**With those six, only Pinball can be reached.** It needs the beach ball, the boomerang surfboard and Bounce. No other recipe in the plan uses two of the six.

| Medium | Buggy-focused | Mixed | Tower-focused |
|---|---:|---:|---:|
| Gets Pinball when following the loot screen's hints | 93% | 88% | 57% |
| Gets Pinball when picking freely | 45% | 48% | 18% |

It usually comes in wave 11 when aiming for it. Before, it came one or two waves later.

**Best next model: the whale.** Everyone starts with the personal wave, so Tsunami would be half done from the first second. In the test, players aiming for it got it in 74 to 98% of rounds, around wave 9 to 11.

## What changed and why

- **Towers reach 20% farther.** Extra damage barely helped tower-focused players, but reach did.
- **Towers cost about a third less, and their own XP bars are about 30% shorter.** Tower players spread the same XP over three times as many towers, so this helps them most.
- **The top weapon levels are weaker and the early ones stronger.** Maxed weapons were what made buggy-focused play run away with it.
- **Surfers hit the tank harder and the buggy softer.** Most losses were wrecked buggies. Now it's a mix, and the tank matters.
- **The missing part of a super weapon is offered 3 times as often** once you own one of its weapons.
- **Every tower path was brought closer together.** On hard, leaning on one wins 43 to 67% of rounds. Pressure and Ice Beam are still slightly ahead, Flood and Blizzard slightly behind.
- **The buggy's speed matches the Unreal version.** Its test drives averaged 16.4 m/s on the roads, and the simulation uses 16.3.

## Answers to the open questions

**Is the water cannon a must-have?** No. Without it, tower-focused players win 58% on hard. Leaving out another tower gives 53 to 62%.

**Should you pay or wait?** Results on hard:

| | Mixed | Tower-focused |
|---|---:|---:|
| Decides per tower | 73% | 59% |
| Always pays | 73% | 47% |
| Always waits | 59% | 35% |

- **Pay early** for quiet towers. This is most payments, about 18 per round.
- **Wait** for busy towers. With many towers it beats always paying. With fewer it makes no difference.
- **Pay late** only when the bar no longer matters, like before the last wave. That tested about the same as not doing it, so it's a fair choice but not a trick.
- **Never paying** is the only clearly bad habit.

**Do high tiers pay off?** Yes. On hard, stopping every tower at tier 3 wins 40% for mixed and 10% for tower-focused play. Going to tier 6 wins 73% and 60%. That's only 30 rounds each, but the gap is large.

**Can you ignore half the game?** No. On medium, no towers wins 10%, no loot wins 40%, and parking the buggy never wins.

**Flying enemies:** kite surfers do most of the tank damage. The worst moments are wave 5 for everyone and wave 13 for buggy-focused players. The fan helps but isn't required.

**Bosses, medium, mixed play:**

| | Halfway | Last wave |
|---|---:|---:|
| Surf van | 92% | not tested |
| Board giant | 85% | 92% |
| Shark rider | 87% | 93% |
| Kite captain | 82% | 95% |
| Surfer king | not tested | 73% |

The first playtest has the surf van halfway and the board giant at the end. Together they gave 92%.

**Drivers:** 63 to 90% on hard, against 73% without one. That's mostly luck of 60 rounds each. Tina Torque at 90% is the only one that might be too strong.

**Garage:** buying everything takes hard from 73% to 88%. Tires do nothing in the simulation, because it has no sand or mud.

**Endless:** after a win, players last about 6 to 9 more waves.

## My choices, not yours

Change any of these if they feel wrong:

- Paying to fix a knocked-out tower costs a quarter of its build price. Parking next to it takes 3 seconds.
- The drive-thru fully repairs the car in 4 seconds, then needs 40 seconds before it works again.
- The tank looks damaged below 70% health and critical below 35%. It never heals during a round.
- The surf van and board giant are the bosses on the coast.
- The 5-wave version has no loot, so the personal wave levels up by itself.
- What each new weapon does at every level, and that a storm grid also runs lightning between towers.

## Least sure about

1. **How often surfers hit you.** The simulation guesses how well people dodge. If real players get hit twice as often, every win rate here is too high.
2. **Whether the last wave of the 5-wave version is right.** It's sensitive: a draft with about 30% more surfer health and a few more surfers took beginners from at least 95% wins down to 78 to 90%.
3. **Tower-focused play on hard.** 51% is fine, but these rounds vary the most.
4. **The 21 weapons without models.** Their damage was matched to the six real ones on a test crowd. How they feel is unknown.
5. **Storm grid and ghost army.** They do 0.8 and 1.2 times the damage of the two weapons they replace. The others do 1.2 to 3.7 times. Both depend on where you drive, so I'd judge them in the game.
6. **Merged towers** aren't in the simulation, because the plan doesn't say yet what each pair becomes.

A simulation also can't tell whether driving is fun, whether a crowd is readable, or whether pausing to build breaks the flow. It ignores hills and obstacles.

## What to watch when you play the 5 waves

- **Wave 1:** does the first tower help, or do you clear everything yourself?
- **At the ships:** can you beat a whole crowd as it lands? If so, the start is too easy.
- **Waves 4 and 5:** did you notice the new road opening, and did you get there in time?
- **Last rush:** tense or unfair? If it's unfair, lower `HealthMultiplier` of `P05` in `data/wave_scaling.csv` from 8.4 to about 7.5. If it's boring, raise it to about 9.
- **Drive-thru:** the simulation says about 3 visits in the whole round. Many more means surfers hit too hard.
- **Upgrades:** do you look at a tower's own bar before you pay?

## Running the checks

The PC needs Node 22 or newer and nothing else. Run these from the repo folder. They use two cores at low priority. `WORKERS=3` uses three, and `ALL=1` also offers the weapons that have no model yet.

1. `node sim/load.mjs` checks the files. Run it after every edit.
2. `node sim/rounds.mjs 100` gives the win rates. Add `Hard Normal table` for a wave-by-wave table.
3. `node sim/playtest.mjs` checks the 5-wave version.
4. `node sim/check.mjs paths 60` compares the tower paths. Use `wait`, `bosses`, `drivers`, `tiers`, `super`, `effects`, `weapons`, `skill`, `extremes` or `endless` in place of `paths`.
5. `node sim/supers.mjs` compares each super weapon with the two weapons it replaces.
6. If the map changes, run `sim/read-map.py` in Blender and then `node sim/import-map.mjs`. Both files start with the exact command.

## Next

1. Compare the first real playtest with these numbers, starting with how often surfers hit the buggy.
2. When a new weapon gets its model, set it to `Ready` and run `node sim/check.mjs super`.
3. Rerun the win rates once there are more than six weapons. With all 27, buggy-focused play got weaker in a quick test (70 to 86% on medium) because matching weapons are harder to find.
