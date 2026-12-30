# Tower defense

**Being built by agents since 30 December 2026. Hidden until it's worth showing.** A mode of its own in the same game: a small island from above, no car, and surfers who follow one path to the tank. It uses the game's towers, surfers, bosses and merged towers, with its own prices and numbers. The usual rounds and races know nothing of it.

**To play it:** F1, page **Game modes**, switch on "The menu also shows game modes that aren't finished". Then **Other ways to play** stands on the title.

| | Mouse and keyboard | Gamepad |
|---|---|---|
| Pick a tower | Click it on the right, or Q and E | LB, RB |
| Place it, or choose one that stands | Click | Left stick or D-pad, then A |
| Upgrade left, right | 1, 2 | X, Y |
| Merge, sell | M, Delete | LT, right stick pressed |
| Start a wave, pause | Space | Menu |
| Backwash, once 30 surfers are down | F | RT |
| Speed, next wave by itself | Tab, R | Left stick pressed, View |
| Back | Esc | B |

- **A game** is 12 waves. The tank has 20 lives. All 20 left give three stars, 10 or more two. A win opens the next island.
- **Where it is in the code:** `TideDefense` holds the whole game and knows nothing of Unreal. `TideBoard` is input, saving and F1, `TidePaint` draws it. `GameModes` and [modes.csv](../data/modes.csv) are the one list of modes, for this one and every other.
- **Counting without Unreal:** `harness/tide/play.cpp` plays it with three bots, a thousand games in about ten seconds. Its first number is the games for each island, level and bot, its second tries another health for all surfers, 0.8 for 80%.

```sh
c++ -std=c++20 -O2 -I Game/Source/WipeoutBuggy harness/tide/play.cpp Game/Source/WipeoutBuggy/Tide{Defense,Towers,Riders,Islands}.cpp -o /tmp/tide
/tmp/tide 40
```

- **Tests in the real game:** `Test-Menus.ps1 -Tests tide,tidewin,tidelose` builds and merges, wins a whole game with mouse and keys, and loses one.
