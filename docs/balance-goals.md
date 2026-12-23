# What good balance means here

The owner found the game a bit too easy: in the first waves you could just run everyone over. He wants to be able to lose, enemies that hurt the car up close, big crowds, and crazy combos that run wild in endless mode. **Newest: a round gets harder through many more enemies, not through stronger ones,** and waves come nonstop by default. This page turns that into goals that a simulation can check.

```
node sim/balance.mjs 60 Medium                  who wins how often, and whether that's what we want
WAVES=1 node sim/balance.mjs 60 Medium average  the same for every single wave
TRY=data/balance_before.csv node sim/balance.mjs 60 Medium      the numbers from before
NONSTOP=6/10 node sim/balance.mjs 60 Medium     waves come by themselves, 6 seconds after 10% are left
node sim/tower-ranking.mjs 60                   every tower and path
```

Everybody in it is a simulated player. Real ones will play better and worse than that, so the owner's own rounds always win over this page.

## Who should win how often

**The owner's goals from 23 December, in the evening.** They replace 7 of 10 on medium and 3 of 10 on hard. What counts isn't one number, it's the gap between a player who picks anything and one with a plan.

Rounds won out of 100, with 15 waves and a new car:

| | Easy | Medium | Hard |
|---|---:|---:|---:|
| **Picks anything:** towers anywhere, no plan for upgrades or weapons | over 50 | 10 to 30 | 0 to 2 |
| **Average player:** good places, about 30 towers, half of them finished | over 90 | **about 50** | up to 15 |
| **Plans well:** the right towers in the right places, the right weapons, drives well | nearly always | 75 to 90 | **about 50** |
| Only builds, car parked | | up to 15 | 0 |
| Only drives, no towers | | 0 to 5 | 0 |

- **Several different good mixes win about equally often.** Choices have to matter without only one of them being right. No tower path, weapon or effect moves the chance to win by more than 10 points against the average one, up or down.
- **Losses are spread out.** No wave causes more than 30 of 100 losses, and hardly anyone loses before wave 5.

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

**Nothing here speaks against 50 on medium.** For a roguelike it's rather generous, and rounds are short enough to try again. Classic tower defense games are much easier on normal, because there you repeat a level until it works. Here a lost round pays for the garage, so losing still moves you forward.

## How a round should feel

| | Goal |
|---|---|
| Waves 1 and 2 | The tank stays full. Ramming works on plain surfers and does 10 to 30% of the damage |
| From wave 4 | Somebody touches the tank in at least every third round. Normal crowds do it too, not only kites and melon dads |
| Tank after the last wave | 35 to 75% full in rounds that were won. **Not reached yet:** half the winners still have over 90% |
| One special enemy | Never takes more than 5% of the tank alone |
| Car | Loses 10 to 60% of its health in a normal wave, and it can be wrecked from wave 5 on |
| Share of the car's weapons | 60 to 90% of the damage in waves 1 to 3, 35 to 60% later. Towers do the rest |
| Crowds | About 180 on the island at once in wave 5 and 400 from wave 10. `MostEnemiesAlive` stops at 400, because the most that was really measured is 403 |
| Tough ones | Surfers never get more health to make a wave harder, their number grows. Big enemies and bosses stay rare |
| XP lying around unused | Less than the price of one good upgrade |
| A wave | 50 to 130 seconds |
| Endless | Everybody loses at some point. Strong combos get much further than the rest, and may look absurd |

## Rules for changing numbers

1. **Ramming and driving stay as they are.** They're the fun part. The crowds change instead.
2. **Change one thing, test it on rounds you haven't used yet.** With 50 rounds, luck alone moves a result by 7 points. For a difference of 10 points between two things, play about 200 rounds each.
3. **Run `node sim/balance-before.mjs` after changing a number**, and write the reason into `data/balance_before.csv`. F1 can then switch between before and after.
