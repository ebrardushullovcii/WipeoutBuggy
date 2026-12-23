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

Rounds won out of 100, with 15 waves on the coast. The other maps may be up to 10 points away from it.

| | Easy | Medium | Hard |
|---|---:|---:|---:|
| **Beginner**, builds and picks anything | 55 to 90 | 10 to 35 | up to 10 |
| **Average player, new car** | 85 to 100 | 55 to 75 | 20 to 40 |
| Average, today's car | | 55 to 80 | 25 to 50 |
| Average, every upgrade | | 65 to 90 | 35 to 60 |
| **Good player, new car** | | 70 to 90 | 30 to 55 |
| Only drives, no towers | | up to 15 | up to 5 |
| Only rams, takes nothing | | 0 | 0 |
| Only builds, car parked | | up to 5. **Not reached yet:** 18 | 0 |

- **Mostly driving, mostly building and both** end up within 15 points of each other.
- **No tower path, weapon or effect** moves the chance to win by more than 10 points against the average one, up or down. The simulation picks it on purpose in every round for this.
- **Losses are spread out.** No wave causes more than 30 of 100 losses, and hardly anyone loses before wave 5.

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
