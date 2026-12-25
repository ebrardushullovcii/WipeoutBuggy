# A gentler first hour for new players

**Built by agents, 25 December 2026. Not decided by the owner, and switched off.** The lead agent asked for it after the report on [a new player's first hour](findings/progress.md). Every number here is an agent's choice and can change after playing.

## In short

Somebody new gets almost nothing in their first hour today. With this switched on, a brand new save gets:

1. **A short first round.** Five waves on the coast that end with the surf van, about four minutes of fighting. It pays garage points and brings the first new tower.
2. **Something new after each of the first two rounds,** also when they're lost.
3. **New towers a few at a time.** At most two towers or tower spots after one round, and the rest after the next rounds, instead of four to seven things on one screen.
4. **The first car at half price.**

**It's one switch, and it's off:** `FirstHour` in `data/rules.csv`, or the first line of the F1 page **First hour**.

**Only an empty save changes.** A save counts as a new start if nothing was ever played, earned, bought or opened in it while the switch was on. Every other save, the owner's included, plays exactly as before, with the switch on or off. Nobody ever loses a tower, a spot or a car they have.

## What was already there

**A new save already starts on Easy.** The report said Medium, but that's only the fallback for a damaged file (`Profile.cpp`, `Fix`). Since 24 December an empty save has Easy picked on the difficulty page, and Medium is one click away. A test holds that now.

## What a new player notices

On Easy, with the times the harness measured. The short round's time is the fighting plus an estimate for building and picking.

| Time | Today | With the switch on |
|---|---|---|
| 0:07 | In the middle of the first round | **The short round is won:** 180 points, enough for four garage levels, and the Decoy tower |
| 0:24 | First win: 610 points, the Decoy and the race | |
| 0:31 | | First win on the whole coast: 610 points, the race and the ramp tower |
| 0:40 | After the race: Redwater | After the race: Redwater. 1,250 points earned so far, and **the monster truck costs 900** |
| 1:04 | Redwater won: two towers and the next race | Redwater won: one tower and the next race. 1,860 points earned so far |
| First car | 1,800 points. About 1:15 for somebody who never buys a garage level, 2:40 otherwise | 900 points. From 0:40 for somebody who saves, and by about 1:05 with ten garage levels bought as well |

On Medium, where an average player loses the first two rounds:

| Round | Today | With the switch on |
|---|---|---|
| 1 | Lost after 18 minutes, nothing new | The short round, won after about 7 minutes: 270 points and the Decoy |
| 2 | Lost, nothing new | Lost, and still the ramp tower |
| 3 | Won: the race and three towers at once | Lost, nothing new |
| 4 | | Won: the race and one tower |

Later bursts get spread the same way. The win that brings four stars' worth today, five things and two drivers at once, brings the race and two of them, and the other two after the next round.

## How it works

### Who is a new start

- A save becomes a new start when it's empty while the switch is on: no round played, no points, nothing bought, opened or found. That's written into its file as `firstHour`.
- A save that isn't empty never becomes one. Its file gets nothing new in it.
- **Switched off again,** a new start plays as always: the stars open everything at once, and it keeps what it was given early. If it finishes a round that way, it's a save like any other from then on, also when the switch comes back.

### The short first round

- It's the list `First` in `data/waves.csv` and `data/wave_scaling.csv`: 40, 56, 76, 98 and 114 surfers, a second road from wave 3, six kite surfers in wave 4, and the map's halfway boss in wave 5 with less health than usual. On Easy about half of them come, like in every round.
- A new start's first round on the coast is this one, whatever difficulty is picked. The map's card says 5 waves.
- **It pays like a round:** 8 points a wave, 40 for the boss and 100 for the win, so 180 on Easy and 270 on Medium.
- **It's no win on the map.** No star, no record, no race, and no endless afterwards. The two cards after a win lead to the whole coast and to the garage.
- **It comes until it's won, at most twice** (`FirstRoundTries`). After that the real rounds begin.
- Leaving it and coming back later works like in any round.

**What the harness says,** 16 rounds each with a new buggy ([first-hour.txt](../harness/scenarios/first-hour.txt)):

| Player | Won | Minutes of fighting | Tank lost, of 1,000 |
|---|---:|---:|---:|
| Easy, beginner | 16 of 16 | 4.0 | 1 |
| Easy, average | 16 of 16 | 3.7 | 1 |
| Easy, only drives, never builds | 16 of 16 | 5.8 | 58 |
| Easy, does nothing | 0 of 16 | | 1,000 |
| Medium, beginner | 16 of 16 | 5.8 | 105 |
| Medium, average | 16 of 16 | 5.3 | 82 |

**Not built from [first-round.md](first-round.md):** the tips, going straight from Play to driving, the glowing square, the planned first chest, waves that start partway down the road, and the tank that can't fall below 30%. The owner hasn't decided on that plan, and the menus stay as they are.

### New things a few at a time

- For a new start, towers and tower spots don't follow the stars directly. After each round the game hands over what the stars have earned, in the order of their stars, **two at most** (`FirstHourMostPerRound`). What's left comes after the next rounds, won or lost.
- **The first two rounds always bring one** (`FirstHourGiftRounds`): if nothing was earned, the next tower in line comes early.
- **A race that opens never waits,** because it's the way to the next map. It comes on top of the two. With `FirstHourRaceCounts` at 1 it's one of the two instead. That's off because somebody who wins every round on Easy opens a race every round, and would then get one tower a round while earning more: by the eighth map five towers would be waiting.
- Extra waves after a win share the round's two with that win.
- The stars and the F1 actions "Stars" and "Win Sunbreak Cay" hand over everything at once, so trying things out doesn't wait.
- **Drivers aren't touched.** They come from what a player does, and have their own screen.
- On the map's card, "2 more for the ramp tower" becomes "Next round: the ramp tower" when it's earned and waiting. The locked tiles still say how many stars a tower takes.

### The first car at half price

- A new start's first car costs `FirstCarShare` of its price, 0.5, rounded to tens. The monster truck is 900 instead of 1,800.
- The second car costs the full price. A car that was found doesn't use the half price up.
- **Why a rule, and not waiting for the cheap cars:** the motorcycle (1,200) and the lawnmower (1,500) aren't in the game yet (`Ready` in `car_extras.csv`). When they are, the first car is 600 with this rule, and the share may want to go up.

## The F1 page "First hour"

| Line | What it does |
|---|---|
| A gentler first hour, for saves that start empty | The switch |
| This save | Says whether this save is a new start, and whether its short round is done |
| The next round is the short first one | Plays the five short waves once, on any save. It pays, but brings no star. This is how to see it without a new save |
| This round's waves | Which list this round has |
| New towers and tower spots after one round, at most | 2 |
| A race that opens is one of them | Off |
| First rounds that always bring something, also lost ones | 2 |
| The short first round comes until it's won, at most | 2 times |
| The first car you buy costs | 50% of its price |

**To try all of it** without touching your own save, start the game with `-ProfileDir=` and an empty folder, and switch it on there.

## What was checked, and what wasn't

- **Tests:** `python3 harness/harness.py firsthour`, and GitHub's check runs them. They hold that a save which wasn't empty pays, opens and costs exactly what it did, that its file gets nothing new, that nothing is taken away when the switch goes off and on again, and everything in the lists above.
- **The same rounds:** with the switch off, 36 rounds of eight waves and 4 full rounds with fixed seeds came out the same, number for number, as on `next` without this.
- **Never compiled in Unreal, and nobody has played it.** The menus, the two cards after the short round and the F1 page were only compiled in the harness, which doesn't draw them.
- **The times in the tables** are put together from measured rounds, like in the report. Nobody has played an hour of it.

## For the owner to decide

1. Whether to switch it on.
2. Whether the short round should also skip the menus, like [first-round.md](first-round.md) suggests.
3. Whether half price for the first car is right, or too generous once the cheap cars are in.
