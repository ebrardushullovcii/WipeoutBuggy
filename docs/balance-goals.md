# What good balance means here

The owner found the game a bit too easy: in the first waves you could just run everyone over. He wants to be able to lose, enemies that hurt the car up close, big crowds, and crazy combos that run wild in endless mode. **Newest: a round gets harder through many more enemies, not through stronger ones,** and waves come nonstop by default. This page turns that into goals that a simulation can check.

The harness (`harness` folder, pull request 189) plays whole rounds with the game's own code, and it decides. `sim` is an older simulation, good for quick comparisons.

```
python3 harness/harness.py run my-scenario.txt -n 20     who wins how often, in the game's own code
node sim/balance.mjs 60 Medium                           the same in the old simulation, within a minute
node sim/tower-ranking.mjs 60                            every tower and path in the old simulation
```

Everybody in it is a simulated player. Real ones will play better and worse than that, so the owner's own rounds always win over this page.

## Who should win how often

**The goal now** (27 December, made exact on 28 December): on Medium the strong simulated player wins roughly 60 to 67 of 100 rounds, with an empty garage on the first map and on later maps with what players own by then. On Hard it's 15 to 20 of 100, and Easy stays as it was in version 13. See [numbers-13.md](numbers-13.md). The table below is from before.

**The goal of 24 December, no longer in use:** on medium and a normal map, a good setup played by the simulation wins **about 50 of 100, rather a bit less than more**. Real players will squeeze everything out of it and get close to 100 with that.

**A good setup on a normal map,** in the owner's words turned into an order along the road:

1. **Near the start:** slowers and freezers, and damage that lasts a while.
2. **Behind them:** area damage and towers for big targets, so everybody walks through it slowly.

Some maps need something else, so no single layout should be best everywhere.

**The first few waves are nearly free,** like in Bloons. The owner wants players to plan their start tightly for a better late game. How many waves that is was left open, so this split is an agent's suggestion:

| Waves | What they ask for |
|---|---|
| 1 to 6 | Safe with two or three basic towers of any kind |
| 7 to 10 | Gentle. Only having no plan at all costs you something |
| 11 to 30 | Choices count, and the boss in wave 16 is the first big test |

**Not every tower should be strong all the time.** Some are early towers that carry you until you can afford the expensive ones. So judge a tower by the waves it's meant for: a cheap one that fades late is fine.

Rounds won out of 100, with 30 waves and a new car. **Only the bold one is the owner's.** Agents suggest the others so that they fit to it:

| | Easy | Medium | Hard |
|---|---:|---:|---:|
| **Picks anything:** towers anywhere, no plan for upgrades or weapons | over 50 | 0 to 10 | 0 |
| **Average player:** decent places, about 30 towers, almost half of them finished | over 90 | 20 to 35 | 0 to 10 |
| **Good setup:** the layout above, fitting upgrades and weapons, drives well | nearly always | **40 to 50** | 15 to 30 |
| Only builds, car parked | | 0 to 5 | 0 |
| Only drives, no towers | | 0 to 5 | 0 |

- **Several different good mixes win about equally often.** Choices have to matter without only one of them being right. No tower path, weapon or effect moves the chance to win by more than 10 points against the average one, up or down.
- **Losses are spread out.** No wave causes more than 30 of 100 losses, and hardly anyone loses before wave 10.

### How often players win in other games

Only what the makers or the shops publish, looked up on 23 December 2026. Only the first two rows are about rounds. The others say how many owners ever managed something, and most of them tried many times, so those can't be compared with a win rate directly.

| Game | What's documented | Source |
|---|---|---|
| Slay the Spire 2, all rounds | 25 of 100 won. 16 on the lowest level, about 17 on the highest | [Mega Crit, May 2026](https://megacrit.com/news/2026-5-22-neowsletter-issue-22/) |
| Slay the Spire 1, all rounds | 9 of 100 on the lowest level, 3 on the highest | same |
| Slay the Spire 1, players | 56 of 100 ever won with the first character, 7 reached the highest level | [Steam](https://steamcommunity.com/stats/646570/achievements) |
| Kingdom Rush Frontiers, players | 53 of 100 finished the campaign on normal, 20 on veteran | [Exophase](https://www.exophase.com/game/kingdom-rush-frontiers-steam/achievements/) |
| Orcs Must Die 3, players | 47 of 100 finished the campaign, 9 on the hardest level | [Exophase](https://www.exophase.com/game/orcs-must-die-3-steam/achievements/) |
| Bloons TD 6, players | 86 of 100 ever won on a beginner map, 44 on an advanced one. Nothing found about hard | [Steam](https://steamcommunity.com/stats/960090/achievements) |
| Vampire Survivors, players | 84 of 100 ever lasted 20 minutes. Nothing found about how many rounds are won | [Steam](https://steamcommunity.com/stats/1794680/achievements) |

**Nothing here speaks against 50 on medium for a good setup.** and rounds are short enough to try again. Classic tower defense games are much easier on normal, because there you repeat a level until it works. Here a lost round pays for the garage, so losing still moves you forward.

## Start small, end in chaos

The owner's words after playing a whole round on 24 December: like Vampire Survivors, "at the first few minutes, you can see every single projectile that you're throwing, and they all matter", and "by the end of the game, you're just destroying everything".

| | At the start | At the end |
|---|---|---|
| Waves | 45 plain surfers in wave 1 | More than 2,500 in wave 30, in a steady stream. The next wave rolls in while the last ones are still there |
| Surfers at once | Under 100 | 900 to 1,000 since 27 December, before it was 400 to 650. The ship waits at `MostEnemiesAlive` 950 |
| The car's shots | One every three seconds | 40 or more a second |
| Its weapons | One. A second from wave 3, a third from wave 7, then one more every 4 waves (`SecondWeaponWave`, `NextWeaponWaves`) | Six, or merged ones |

Early hits are strong and rare. Fire rate and the number of projectiles come with the levels, so a finished weapon looks and feels different from a new one. **A weapon's reach has to feel earned,** so nothing on the car shoots across the whole map: the farthest one is the coconut mortar with 90 m at level 5.

## How a round should feel

| | Goal |
|---|---|
| Waves 1 to 4 | The tank stays full. Ramming works on plain surfers and does 10 to 30% of the damage |
| From wave 8 | Somebody touches the tank in at least every third round. Normal crowds do it too, not only kites and melon dads |
| Tank after the last wave | 35 to 75% full in rounds that were won. **Not reached yet:** most winners still have over 90% |
| One special enemy | Never takes more than 5% of the tank alone |
| Car | Loses 10 to 60% of its health in a normal wave, and it can be wrecked from wave 10 on |
| Share of the car's weapons | 60 to 90% of the damage in waves 1 to 4, 30 to 55% later. Towers do the rest, and neither is enough alone |
| Crowds | 400 to 650 on the island at once from wave 20 or so |
| Building | About 30 towers after the last wave, half of them fully upgraded, the rest about half. On the car three to four evolved weapons, or one or two merged ones |
| Who holds a side | From wave 15, one tower alone or the car alone holds at most every fifth side |
| Tough ones | Surfers never get more health to make a wave harder, their number grows. Big enemies and bosses stay rare |
| XP lying around unused | Less than the price of one good upgrade |
| A wave | 25 to 60 seconds until the next one starts. A round takes about 25 minutes |
| Endless | Everybody loses at some point. Strong combos get much further than the rest, and may look absurd |

## Rules for changing numbers

1. **Ramming and driving stay as they are.** They're the fun part. The crowds change instead.
2. **Change one thing, test it on rounds you haven't used yet.** With 50 rounds, luck alone moves a result by 7 points. For a difference of 10 points between two things, play about 200 rounds each.
3. **Run `node sim/balance-before.mjs` after changing a number**, and write the reason into `data/balance_before.csv`. F1 can then switch between before and after.
