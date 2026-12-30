# A gentler first hour for new players

**Built by agents, 25 December 2026. The owner switched it on the same day.** On 27 December he decided that a map always starts the whole map, and that the five short waves are a tutorial of their own. How that works in detail is the agents' choice, and he hasn't played it yet.

## In short

With this switched on, a brand new save gets:

1. **A question on the first press of Play: the tutorial, or straight on to the maps?** It comes once. The tutorial is five waves on the coast that end with the surf van, about 7 minutes with building.
2. **The same start either way:** 200 garage points and the first new tower, for playing the tutorial or for skipping it.
3. **Something new after each of the first two rounds,** also when they're lost.
4. **New towers a few at a time.** At most two towers or tower spots after one round, and the rest after the next rounds, instead of four to seven things on one screen.
5. **A tip that Easy is one click away,** for somebody who keeps losing on Medium or Hard.

**A map always starts with all of its waves,** for everybody, whatever this save has done before.

**It's one switch, and it's on:** `FirstHour` in `data/rules.csv`, or the first line of the F1 page **First hour**. The tutorial itself is in the main menu for every save, with the switch on or off.

**Only an empty save changes.** A save counts as a new start if nothing was ever played, earned, bought or opened in it while the switch was on. Every other save, the owner's included, plays exactly as before. Nobody ever loses a tower, a spot or a car they have.

## What was already there

**The maps propose Medium, and the tutorial is on Easy** (28 December). Until then an empty save had Easy picked. The tutorial leaves that pick alone, so the button after it started the whole map on Easy, and the word was easy to miss. Now Medium is proposed until somebody picks another one, the page after the tutorial has **Pick a map** as its third button with the current difficulty in focus, and the difficulty stands on the start button, under **Continue**, on the pause page and on the result. A test holds it. A save that already has a pick keeps it.

## What a new player notices

**Measured before 27 December.** The short round in these tables is today's tutorial. It pays 200 now, on every difficulty, instead of 180 on Easy and 270 on Medium, and somebody who skips it has the same 200 and the Decoy at 0:00.

On Easy, with the times the harness measured. The short round's time is the fighting plus an estimate for building and picking.

| Time | Today | With the switch on |
|---|---|---|
| 0:07 | In the middle of the first round | **The short round is won:** 180 points, enough for four garage levels, and the Decoy tower |
| 0:24 | First win: 610 points, the Decoy and the race | |
| 0:31 | | First win on the whole coast: 610 points, the race and the ramp tower |
| 0:40 | After the race: Redwater | After the race: Redwater. 1,070 to 1,110 points before stickers or spending |
| 1:04 | Redwater won: two towers and the next race | Redwater won: one tower and the next race. 1,680 to 1,720 points before stickers or spending, **enough for the motorcycle and about eight garage levels** |
| First car | 1,800 points for the monster truck. About 1:15 for somebody who never buys a garage level, 2:40 otherwise | The same prices. The motorcycle comes first at 1,200 |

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
- That holds from the moment the switch is on, also when the F1 menu turns it on after the save was read. The PC found the map's card saying 30 waves before a short round that way, on 25 December, and a test holds it now (`switched_in_f1`).
- A save that isn't empty never becomes one. Its file gets nothing new in it.
- **Switched off again,** a new start plays as always: the stars open everything at once, and it keeps what it was given early. If it finishes a round that way, it's a save like any other from then on, also when the switch comes back.

### The tutorial

- **Where it starts:** the question on the first Play, the plank **Tutorial** in the main menu, or F1. No map leads into it. **Try again** after losing it plays it again.
- **The question comes once,** and only while nothing waits under Continue. The tutorial's button is chosen, so Enter or A plays it, and one step to the right skips it. Esc or B puts the question away without an answer, so it comes again with the next Play.
- **It brings its own picks:** the coast, Easy, the buggy, Nana and the first four towers. What the player has picked for the maps stays as it is. The garage's levels for the buggy count. It starts with the squirt gun.
- **Its waves** are the list `First` in `data/waves.csv` and `data/wave_scaling.csv`: 40, 56, 76, 98 and 114 surfers, a second road from wave 3, six kite surfers in wave 4, and the map's halfway boss in wave 5 with less health than usual. On Easy about half of them come.
- **Chests** come from marked surfers on waves 1, 2 and 4, and from the boss on wave 5. Waves 3 and 5 have a map chest too. The first pickup tip appears once a chest lands, even before ten wipeouts.
- **Tips while driving:** one line at the bottom, with the player's own button, and only while it helps. The first sign tells you to defend the tank and shows how to start the wave early. Ram surfers first. Building can wait until you’ve hit some or the wave ends. A chest takes priority as soon as it lands. The signs for upgrading, boost, flips, repairs, tower goals and the last wave follow as needed. Each goes away when done or after 7 to 14 seconds. In the building view that view's own words lead on.
- **What it pays:** `FirstHourPoints`, 200, and the next tower in line, all of it at once and once in a save. It comes when the tutorial ends, won or lost, when it's left after its first wave began, or when it's skipped. Somebody who quits it in the first wave and never comes back gets it with their first whole round. After that the tutorial pays nothing, however often it's played, and it doesn't count as one of the two rounds that always bring something.
- **It's no win on the map:** no star, no record, no race and no endless. After it the first card starts the player's own map, and says that this is a new round with new towers. The second leads to the garage. After the first payout, leaving that garage takes you to the maps, where you can choose Easy and swap in the new tower. On replays the garage still leads to the title. The First hour page in F1 can try the first route again without another payout.
- **Leaving it:** its pause page says **Skip tutorial** where other rounds have Save and leave. Closing the game keeps it under Continue all the same.

**All its words are in `Tutorial.cpp`.** Two of them depend on rules that may change: the upgrade tip and the one about goals on how upgrades are paid (since 27 December the tower's savings pay first, see [tower-goals.md](tower-goals.md)), and the boost tip on how boost fills. The chest tip doesn't say where chests come from, and the first tip fits every weapon that shoots by itself.

**Saves from before 27 December:**

| Save | What happens |
|---|---|
| Never played | Asked like a new one |
| In the middle of the short round | It waits as "Tutorial, wave 3" and goes on where it was. Its end pays the 200. New round doesn't ask about the tutorial, and starting a map says what stays |
| Lost the short round once | Asked, because nobody has asked before. It keeps what it got, and the 200 and the next tower come too |
| Won it, or lost it twice | Nothing changes, and nobody asks |

**What the harness says,** 16 rounds each with a new buggy ([first-hour.txt](../harness/scenarios/first-hour.txt)). The tutorial is always on Easy now:

| Player | Won | Minutes of fighting | Tank lost, of 1,000 |
|---|---:|---:|---:|
| Easy, beginner | 16 of 16 | 4.0 | 1 |
| Easy, average | 16 of 16 | 3.7 | 1 |
| Easy, only drives, never builds | 16 of 16 | 5.8 | 58 |
| Easy, does nothing | 0 of 16 | | 1,000 |
| Medium, beginner | 16 of 16 | 5.8 | 105 |
| Medium, average | 16 of 16 | 5.3 | 82 |

**Not built from [first-round.md](first-round.md):** going straight from Play to driving, the glowing square, the planned first chest, waves that start partway down the road, and the tank that can't fall below 30%. The owner hasn't decided on that plan, and the menus stay as they are.

### After a win on a whole map

The result's two cards say what happens to the car and the towers. **Go on in Endless** says that car, weapons and all towers stay. The card for the next round says that it's a new one with new towers.

### New things a few at a time

- For a new start, towers and tower spots don't follow the stars directly. After each round the game hands over what the stars have earned, in the order of their stars, **two at most** (`FirstHourMostPerRound`). What's left comes after the next rounds, won or lost.
- **The first two rounds always bring one** (`FirstHourGiftRounds`), and the tutorial counts as one of them, played or skipped: if nothing was earned, the next tower in line comes early.
- **A race that opens never waits,** because it's the way to the next map. It comes on top of the two. With `FirstHourRaceCounts` at 1 it's one of the two instead. That's off because somebody who wins every round on Easy opens a race every round, and would then get one tower a round while earning more: by the eighth map five towers would be waiting.
- Extra waves after a win share the round's two with that win, even after closing the game and continuing later.
- The stars and the F1 actions "Stars" and "Win Sunbreak Cay" hand over everything at once, so trying things out doesn't wait.
- **Drivers aren't touched.** They come from what a player does, and have their own screen.
- On the map's card, "2 more for the Ramp tower" becomes "Next round: the Ramp tower" when it's earned and waiting. The locked tiles still say how many stars a tower takes.

### The tip that Easy is one click away

Added on the lead agent's word after the first hour was played before and after ([the numbers](#what-a-new-player-notices) are older): on Medium, a new buggy didn't win the coast once in 8 rounds, and after the two rounds that always bring something every loss was empty again.

- **Who gets it:** a new start that has just lost its second whole round in a row on Medium or Hard, and has never won a whole round. The tutorial doesn't count either way. A round on Easy starts the count again.
- **What it is:** on the page after the lost round, the box above the buttons says "Too hard? On Easy, surfers are fewer and much weaker." and has a button, **Try it on Easy**. One click starts the same map on Easy.
- **What it isn't:** nothing changes for somebody who doesn't take it. "Try again" is still the button Enter presses, and Medium stays picked.
- **How often:** at most twice in one save (`FirstHourEasyTips`), the second time after two more losses, and never after a first win. It only counts once the page has shown it, so a round that was left doesn't use one up.
- **Is the text true?** `data/difficulties.csv`: Easy has half the surfers of Medium (0.7 against 1.4), and each has about a fifth of the health and of the damage. The map and its 30 waves are the same. The difficulty page is always there. Against Hard it's 48% of the surfers (0.7 against 1.45), which is why the text says "fewer" and not "half as many". A test holds them against the table for Medium and for Hard. **What the text leaves out:** Easy pays a third fewer garage points than Medium (×1 against ×1.5), and a win on Easy is one star where Medium gives two.
- In the file it's `easyTips` and `lostInRow` inside `firstHour`, so only a new start's file ever has them.

### The tip to finish one weapon first

Added on the lead agent's word. In the test rounds on Medium an average player without a finished weapon won about half as often (3 of 48 against 7), whichever weapon it was.

- **Who gets it:** any save that has never won a whole round, also one from before this version, after a lost whole round where the car had three or more weapons, none of them on level 4 or higher, and enough levels together to have finished one.
- **What it is:** the box above the buttons says "Finish one weapon first. That wins more rounds than several weak ones.", with a picture of the weapon that got the farthest. It stands where the usual tip about the garage is, so there is nothing more to read. When the tip about Easy is due, that one comes first.
- **How often:** once in a save, and only once the page has shown it. In the file it's `finishTipSeen`, and only after it was seen.
- **The switch** is `FinishTip` in `data/rules.csv`, and works without the one for the gentler first hour.

### Lines about things that show up for the first time

These count for every save, also for old ones. Each comes until the save has seen it, and each has a switch in F1. What the save has seen is in `Newcomers.json` beside the profile (`Newcomers.h`).

- **New enemies:** a sign at the top says who is new and what helps, while the wave waits and for seven seconds once its own sign is gone. At most two in one wave. The others get theirs the next time they come. The lines are in `data/enemy_tips.csv`.
- **Chests:** the arrows and tags of the first four chests say "Chest" beside the seconds.
- **Hats:** as long as there's none, the garage says how to win one.

### The first car keeps its price

The first version of this gave a new start its first car at half price. That rule is gone, on the lead agent's word: the motorcycle comes into the garage soon at 1,200 points (the lawnmower at 1,500, the bumper car at 2,100), and with it a new start has a first car within 90 minutes anyway. One rule less, and the garage's prices stay honest.

Worked out with the rounds' pay and the times the report measured, for somebody who saves for it:

| Who | What they play | 1,200 points after |
|---|---|---|
| Easy, winning | The short round (180), the coast (610), the race (280 to 320), Redwater (610) | By 1:04, or at 0:40 with one 100-point sticker and at least eight style hits |
| Easy, winning, and about eight garage levels bought on the way | The same | 1:04 |
| Medium, every whole round lost at wave 23 | The short round (270) and three losses of 336 | 1:02 |
| Medium, two losses and then the win | The short round, two losses, a win of 915 | 1:27, because a round only pays when it ends |
| Easy, every whole round lost | The short round and losses of about 220 | Not within 90 minutes: about two hours. The harness's weakest drivers still win every round on Easy, so this is rare |

A test holds the first and the third line (`first_car_in_time`).

## The F1 page "First hour"

| Line | What it does |
|---|---|
| A gentler first hour, for saves that start empty | The switch |
| This save | Says whether this save is a new start, whether its first points came, and whether Play asks |
| Play the tutorial now, from any menu | Starts it on any save |
| Play on the title offers the tutorial once more, on any save | The question again. It only promises what this save hasn't had |
| Garage points a new save gets once, for the tutorial or for skipping it | 200 |
| Tips while driving in the tutorial | On |
| Show the next of those tips now, in any round | One after the other, eight seconds each |
| This round's waves | Which list this round has |
| New towers and tower spots after one round, at most | 2 |
| A race that opens is one of them | Off |
| First rounds that always bring something, also lost ones | 2 |
| The tip about Easy comes after rounds lost in a row | 2 rounds. 0 is never |
| The tip about Easy comes in one save, at most | 2 times |
| The next lost round shows the tip about Easy | Shows it once after the next lost round on Medium or Hard, on any save, without counting it. Also says how often this save has seen it |
| After a loss with several weak weapons: finish one first | The switch for that tip |
| The next loss like that shows it, on any save | Shows it once more, also on a save that has won. It still has to be true, and it isn't counted |

**To try all of it** without touching your own save, start the game with `-ProfileDir=` and an empty folder, and switch it on there.

## What was checked, and what wasn't

- **Tests:** `python3 harness/harness.py firsthour`, and GitHub's check runs them. They hold that a save which wasn't empty pays and opens exactly what it did, that its file is the same byte for byte after ten more steps with the switch on as with it off, that a first round is finished and paid when the switch is flipped in the middle of it, either way, that nothing is taken away when the switch goes off and on again, and everything in the lists above.
- **The same rounds:** with the switch off, 36 rounds of eight waves and 4 full rounds with fixed seeds came out the same, number for number, as on `next` without this.
- **The tutorial's menus** are tested with keys and with a gamepad in `python3 harness/harness.py saves`: the question, both answers, skipping it inside, playing it again, a round saved in the old short round, and a map's round that waits.
- **The tutorial's screens have never been drawn in Unreal.** `-MenuTest=firsthour` in [how-to-run.md](how-to-run.md) takes pictures of all of them.
- **The times in the tables** are put together from measured rounds, like in the report. Nobody has played an hour of it.

## For the owner to decide

1. Whether the tip about Easy should say that Easy pays fewer points.
