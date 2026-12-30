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

- **A game** is 20 waves on Easy, 30 on Medium and 40 on Hard, with a boss every tenth, and the rules can go on for ever after that. A new kind of surfer comes on its own first, and after a hard wave comes an easy one. All lives left give three stars, 10 or more two.
- **Twelve islands,** and each asks for another plan: long ones to learn on (Sunscreen Bay, Rubber Ring, Lazy River), crossings, two roads or a tide that picks the road every wave (Cactus Crossing, Flip-Flop, Twin Piers, Low Tide), little room or little time (Slippery Slope, Sandcastle, Rush Hour), and two for experts (Short Cut, Four Winds). The first seven are open from the start, the next three after two wins, the last two after five.
- **How hard it is,** counted over 24 games for each island and level: a bot that plans and finishes its upgrades wins 100, 93 and 67 of 100 on Easy, Medium and Hard, one that only looks for good places 98, 61 and 11, and one that builds anywhere 79, 25 and 2. A boss has less health on a short road, because there is less time to beat it. Count again after every change to towers or riders.
- **How many surfers one can still tell apart:** about 35 to 45 at 1080p. It isn't the number that hides them, it's the pile: where towers hold a crowd, only a third of 45 kites could be seen well. So surfers push apart, whoever is held or pushed for long gets stubborn, and waves are spread out so that few have more on the road at once.
- **Where it is in the code:** `TideDefense` holds the whole game and knows nothing of Unreal. `TideBoard` is input, saving and F1, `TidePaint` draws it. `GameModes` and [modes.csv](../data/modes.csv) are the one list of modes, for this one and every other.
- **Counting without Unreal:** `harness/tide/play.cpp` plays it with three bots: one builds anywhere, one looks for good places, one also plans and merges. Its first number is the games for each island, level and bot, then come other values for health, damage and XP, 0.8 for 80%, and a single island. `spots` says how much room each island has, `waves` how strong each wave is, and `scene` prints one moment for `harness/tide/draw.py`, which draws it with the game's pictures.

```sh
c++ -std=c++20 -O2 -pthread -I Game/Source/WipeoutBuggy harness/tide/play.cpp Game/Source/WipeoutBuggy/Tide{Defense,Islands,Riders,Towers,Attack,Rules}.cpp -o /tmp/tide
/tmp/tide 40
/tmp/tide scene 4 1 20 12 8119 | python3 harness/tide/draw.py island.png
```

- **Tests in the real game:** `Test-Menus.ps1 -Tests tide,tidewin,tidelose` builds and merges, wins a whole game with mouse and keys, and loses one.
