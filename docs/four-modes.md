# Upgrades and achievements across the four modes

**A suggestion by agents, 2 January 2027. The owner has been asked and hasn't decided yet.** Only the passport's counting is built so far. Everything under "Waits for the owner" is on paper.

The four modes are Wipeout (the usual rounds), Survival (Road Trip in the code), Tower Defense and Races (the Race club).

## The design

1. **Money and strength stay inside each mode.** No shared currency and no shared level that makes anybody stronger. Races share the garage and its points with Wipeout, because they are the same cars.
2. **One passport for all modes.** Whatever somebody plays fills it with stamps. Ten stamps are a page, and a full page brings a gift, one of three to pick: something to see or hear, never strength. 48 gifts, then golden pages without one.
3. **Nobody pays twice for the same thing.** Cars and drivers from Wipeout are there in Survival too, without their garage upgrades. A car or driver at the top step in Survival becomes the player's in Wipeout and Races. A challenge that opens something already owned pays money instead. Gnorman counts everywhere once he's found anywhere.
4. **Barefoot,** one switch before any game in any mode: everything bought stays at home, and a win leaves a footprint on that map, route, island or cup. 8 maps, 9 routes, 14 islands and 5 cups are 36 places.
5. **One page for today** with the daily and weekly games of all modes. The first one finished on a day brings two stamps. Days are added up and never counted in a row. Wipeout gets a Round of the week.
6. **A race pays about twice as much,** see below.
7. **94 achievements,** and every one is a stamp or more. 6 of Apple's 100 stay free for later maps.

### What brings a stamp

The numbers are in `data/passport.csv`.

| What | Stamps |
|---|---|
| Ten minutes of play in any mode | 1 |
| An achievement with up to 5, 10, 20 or more points | 1, 2, 3, 4 |
| The first game of the day or week finished on a day | 2 |

Time only counts once the game moves on: surfers beaten, a new wave, fifty metres of a race. A game left standing brings three minutes at most, and rounds with changed F1 rules bring nothing.

### How full it is

From `node sim/passport.mjs`. The hours for each achievement are estimates, not measured on people.

| Plays | 5 hours | 20 hours | 50 hours |
|---|---|---|---|
| Only Wipeout | 5 gifts | 18 | 41 |
| Only Survival | 4 | 15 | 36 |
| Only Tower Defense | 4 | 15 | 35 |
| Only Races | 4 | 16 | 36 |
| A bit of everything | 6 | 19 | 42 |

Nobody has to play a mode they don't like, and trying all of them is worth a little more.

## Why no shared money

Every mode's own upgrades already take a player from about half to nearly always. Strength from a second mode on top would leave nothing to win.

| Where | New | With upgrades | Counted |
|---|---|---|---|
| Wipeout, dam, Medium | 43 % | 79 % | version 13, 26 of 40 upgrades |
| Survival, Medium | 5 of 12 | 8 of 8 | few trips, and it has been made harder since |
| Tower Defense, Hard: Sunscreen Bay | 56 % | 96 % | 2 January, 30 games each, middle bot |
| Flip-Flop | 53 % | 96 % | the same |
| Rush Hour | 53 % | 93 % | the same |

**Where money is out of step:** once its one-time prizes are won (about 11,000 points), racing brings 550 to 750 garage points an hour, and Wipeout about 1,300. Suggested: 50 instead of 20 for a win and 20 instead of 10 for a finish.

**Sharing cars is no shortcut:** the top step of a car in Survival takes about 1.9 hours. An average car costs 2,600 points, about two hours of Wipeout.

**The emptiest stretch:** Wipeout's last star reward comes at 14 of 32 stars, and after the last car there are only upgrades left for some 340 rounds. Footprints, gifts and the Round of the week go there.

## Achievements

| Mode | How many | Points | Changes |
|---|---|---|---|
| Wipeout | 46 | about 530 | Out: FirstTower, StarsHalf, Kills100k, CarsFive, HatsThree. Kills5M becomes 1,000,000 surfers, because five million are some 800 rounds |
| Survival | 18 | 155 | |
| Tower Defense | 16 | 130 | |
| Races | 12 | about 160 | FirstRace, RacesAll, RaceStyle, CartRace and LastPlace move here. New: first trophy, a cup, a cup on Storm Warning, The Whole Tank, all seven duels, a gold medal, a medal on every course |
| All modes | 2 | | One game in each mode, and a barefoot win |

Names can't be changed after the release, so the list has to be right before.

## What other games show

- **Fortnite, 2024:** a pass that [needed other modes](https://charlieintel.com/fortnite/fortnite-players-slam-battle-pass-that-forces-them-to-play-garbage-modes-323910) made players angry. Later [every mode filled every pass](https://www.fortnite.com/news/coming-soon-progress-your-fortnite-passes-by-playing-any-experience?lang=en-US).
- **Kirby Air Riders:** five modes with [150 goals each](https://www.videogameschronicle.com/review/kirby-air-riders-review/). The rewards are ["practically meaningless"](https://www.avclub.com/game-theory-kirby-air-riders) and people love collecting them.
- **Vampire Survivors:** [Adventures start from zero](https://poncle.games/adventures-faq) and only coins and relics come home.
- **Megabonk:** paying for what is unlocked already is ["just padding"](https://steamcommunity.com/app/3405340/discussions/0/600790307912700897/).
- **Bloons TD 6:** its hardest mode leaves the bought knowledge out, and [some feel it's thrown away](https://steamcommunity.com/app/960090/discussions/0/3275816362900140189/?ctp=2). That's why Barefoot is always a choice.
- **Daily rewards, a study with 178 players:** [streaks that reset and things that are missed annoy](https://research-portal.uu.nl/ws/files/140472596/3549489.pdf). Better: days that add up, events that come back, bonuses nobody needs.
- **Steam's numbers for 11 games like this one** (GetGlobalAchievementPercentages, 2 January 2027): half of the achievements are earned by about 20 % of players or more in the middle game of the list, from 8 % in Deep Rock Galactic: Survivor to 37 % in Megabonk. Almost none are below 1 %.
- **The stores:** Steam [starts every game with 100](https://partner.steamgames.com/doc/features/achievements) and lifts that later. Apple allows 100 achievements and 1,000 points, 100 for each at most.

## In the code

`Passport.h` and `Passport.cpp`. `Passport::Count()` works the stamps out each time from what `FTrophies` has counted, so the passport has no file of its own, two computers add up through the cloud, and achievements from before are in it. `Passport::Watch` notices by itself which mode is running. `Passport::DayDone` is called when a game of the day is finished. F1 has a page **Passport**. Test: `harness/build/play trophies . --case=the_passport`.

## Waits for the owner

- The passport's page and its gifts
- Cars, drivers and Gnorman in more than one mode
- Barefoot, and the Round of the week
- The page for today, and days that add up in Tower Defense instead of days in a row
- What a race pays
- The changed list of achievements. The Race club's stamps then get another name, because the passport has stamps too
