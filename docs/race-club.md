# The Race club

The owner decided on 2 January 2027 that races leave the main game and become a mode of their own. What the club holds and its numbers are the agents' choices, and can be changed in the tables below.

**Maps open without a race.** The first win on a map opens the next one. Races are driven in the Race club: its sign hangs on the title below the other modes, on the iPhone beside them. The gates on the maps still lead to the course behind them. What players had earned stays: points, race wins, best times, and every map that a race had opened.

## What there is to do

| Part | How it works |
|---|---|
| **Cups** | Three to seven races in a row against the same seven rivals. Places bring 10, 8, 6, 5, 4, 3, 2 and 1 points. The best three get a trophy, one for each of the three classes. A cup has two second tries: driving a race again costs one, and so does leaving it through the menu after GO. With none left, leaving counts as last place. A crash or a closed game costs nothing. A cup waits in the save for as long as you like |
| **Time trials** | Alone, in a fully upgraded car, with the ghost of your best time. Medals on the longer courses |
| **Duels** | The seven rivals one by one, each on their own course. Beating one opens the next |
| **Race of the day** | The same course, rules and rivals for everybody, by the date on your own clock. The first finish of the day pays more |
| **Your race** | Any open course with any rules, class and number of rivals, and the whole race as one line of text that a friend can use |
| **Your card** | A ribbon for every trophy step, medal and duel, and seven ranks with a prize each |

Courses open with their map, or once you have raced there. The first one is open from the start, and a cup brings all of its courses along. On the first visit a sign explains all this once.

## Who earns what

- A race pays as before: `RaceFinish`, style hits, `RaceWin`, and `RaceFirstWin` once for each course. Only plain races count for the first win and the course's record: classic rules, seven rivals, your own car, and at least the class Salty.
- A cup pays for its trophy once. A better trophy later pays the difference, and another gold pays `Again`.
- Opening a map pays `NewMap`, 250 points. That is what the race on the way there used to bring, so nobody has less for skipping the club.

## The tables

`race_cups`, `race_duels`, `race_modes` (rules), `race_classes`, `race_medals` and `race_ranks`, all in [data](../data/README.md). A new cup or rule is one new row. Rules can change what the item boxes hold, everybody's health, how angry and how fast rivals are, how fast boost comes back, and how often the last one has to go.

The numbers come from robots on the longer courses, 2 January 2027:

- **Medals:** the good robot in the full buggy needs 174 to 193 s, the average one 184 to 197 s. Gold is near the good robot's usual time, silver 7% and bronze 16% slower.
- **Classes:** on Salty a good driver in a new car wins about half or more. On Beach Day nearly always. On Storm Warning 5 of 16.
- **Duels:** Lime, Plum and Soda are nearly always beaten, Squall and Ria about half the time or less.

These are small samples, and nobody has played it on a PC yet.

## In the code

| File | What's in it |
|---|---|
| `RaceSetup` | One race as plain values: course, length, rivals, seed, rules, class, car. `ToText` and `FromText` make it one line. The race director gets its own copy and never asks the save for it, so a race with friends starts from the same line, see [online-races.md](online-races.md) |
| `RaceClub` | Cups, duels, the race of the day, ribbons, and what a race brings. `FRaceClub::Next` goes from the menus to the race's level, `Now` is the one that runs |
| `RaceClubDirector` | The rules during a race |
| `RaceClubGhost` | Writes down your car ten times a second and shows the best drive. One file for each course, `ghost-<record>.json` beside the save |
| `MenuRaceClub`, `RaceClubSigns`, `RaceClubScreens` | The page in the menus, the trophies, and the signs during and after a race |
| `MenuRaceClubPhone` | The same page for fingers, laid out for 820 units of height instead of 1080, so its letters are as big as on the phone's other pages. A change on the page belongs in both files |
| `MenuWayRaces` | Its sign and postcard on the title |
| `RaceClubPage` | The F1 page **Race club** |

The save has one new part, `raceClub`: `marks` (trophies as `cup.<Cup>.<Class>`, medals, duels, counts), `trials` (best times), and `cup` while one is on.

**To check it:** `python3 harness/race_club_screens.py <maps folder> <out folder>` drives a whole cup, a time trial, a duel and Last One Swims in one save, checks every payout, and makes pictures of all pages. `CLUB_MENUS=1` stops after the menus, `CLUB_PHONE=1` shows them as on an iPhone. `harness/build/play raceclubdrives` counts races of any setup. In Unreal: `-MenuTest=races`, and `-RaceClub=Trial:SaltRush` for one race without the menus ([how-to-run.md](how-to-run.md)).

## Open

- Robots have driven a time trial and Last One Swims in Unreal on Salt Rush, with pictures of the ghost, the swim and a phone's signs. No person has played it yet, and the other six courses were only driven outside Unreal.
- The gates on the maps still offer the course behind them between waves. They save the round first.
