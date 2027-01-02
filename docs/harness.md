# Playing whole rounds without Unreal

**Built by agents, 23 December 2026.** The owner asked for a deep harness: place enemies and towers, simulate rounds, see what does more damage and how often you win.

It plays **the game's own C++** from `Game/Source`, with the real maps, physics and tables, on a small stand-in for Unreal in `harness/engine`. Nothing is rewritten, so new enemies, towers and weapons count as soon as their code is in the game. It runs on any Linux machine in the cloud and on a Mac with Apple's command line tools, never on the owner's PC. On a Mac the long play's memory numbers stay at 0.

## Start here

```
sudo apt-get install -y clang make xz-utils          only if clang is missing
python3 harness/harness.py run harness/scenarios/first-look.txt
```

**Edge arrows** have a small test of their own, `make -C harness -j1 arrows`, which GitHub runs after every build. It needs no map. The test builds a perspective matrix for the game's arrow code and independently projects points on the body to check the answer. It tries every degree around two chest sizes and two boss shapes at 13 distances from 5 to 250 m, 720p, 1080p and 1440p, HUD 80–120%, with the driving and rear cameras. It follows each turn to the first visible sample, checks placement and drives past targets. Somebody who sways behind the car mustn't make the arrow hop, and no picture may move an arrow by a whole step. Separate cases cover the edge of the frame, a sideways camera offset, crowded signs, two bosses and competing chests. It can't check the final rendered models, terrain or how readable the badges are.

**Older readers.** `python3 harness/exchange_round.py previous-play current-play harness/maps` passes generated checkpoints from each build to the other, saves again there and brings them back. Both binaries need the `exchange_round` test from this harness. They run normal and endless rounds on Coast with a tower, saved XP, a weapon, kills and a pending golden choice. No player files are used.

**Checkpoint cost.** `harness/build/play saves . harness/maps --case=checkpoint_cost` runs the real save writer and times only the call to keep a round. At each of 0, 300, 950 and 1,000 live survivors, it drops the first run and prints the median of five. The clock stops before waiting for the writer. The regular `checkpoint_work` case counts the JSON values created and serialized on the caller’s thread. It requires no serialization there, fewer than 1,000 values in this scene, and at most 64 more than the empty round regardless of crowd size. The tests also compare all bytes with the immediate encoder, start the next wave while a save waits, and check normal shutdown, crash handling and a forced close before writing.

**The minute after Continue.** With all eight defense maps exported, run `harness/build/play saves . harness/maps --case=continue_minute`. For a single map set `HARNESS_RESUME_MAP=Coast`. Two processes start with the same seed, build a water cannon on a special square and take the same inputs, including the same camera cut. One plays straight through, the other reloads a temporary round from disk. The test compares every field in the JSON snapshot plus live observations at the checkpoint, on the first frame and after 1, 5, 15, 30, 45 and 60 seconds. It reports the first different field for each map in normal and endless play. The defense maps job runs this check.

**During a fight** the game makes practice reports. Set `HARNESS_RESUME_FIGHTS=1` to test these instead, after 1, 7 and 20 seconds. Use `HARNESS_RESUME_AT=20` for one time, `HARNESS_RESUME_MODE=endless` or `normal` for one mode and `HARNESS_RESUME_DUMP` for an existing folder in which to keep both pictures up to the first difference. The usual physics view interpolates two past poses. A report has no renderer history, so in motion even a small difference can send later play in another direction. For a separate comparison at the actual physics step set `HARNESS_SYNC_PHYSICS=1` on both drives. GitHub checks all eight Endless fights at 20 seconds this way, separately from the ordinary checkpoint tests. All of these tests use made-up saves in temporary folders.

**The save files** have their own tests: `python3 harness/harness.py saves` loads and saves the profile, the round, the settings, the F1 file, the hats and the race times, healthy, damaged, cut short and with a full disk. Each test runs in its own process, so one crash doesn't stop the rest. Each one also runs a second time with a slow disk and a real thread that writes, and `beside_closed_in_the_middle` ends the game at 40 moments of one save. `beside_both_files_closed_in_the_middle` does it with the round and the profile in turn, and checks that neither file gets ahead of the other. GitHub's check runs them too. A fix for damaged files must leave a healthy one alone, and three of the tests hold a large healthy save against that.

**All eight defense maps run in GitHub checks.** The separate `saves` job exports and caches the maps, then runs `harness/build/play saves . harness/defense-maps --case=defense-maps`. It requires the other seven maps for their event, loot and building tests. Coast runs in the ordinary save suite. A missing defense map fails the check.

**Random building** is part of the save tests: `random_building_...` plays real waves with every kind of tower. In between somebody builds, buys, merges, sells and undoes at random, sets goals, and saves and continues. Every undo has to bring back exactly what stood there, a continued round has to be the same one, and nothing may stay for the next round. Each seed is always the same round, about three seconds. GitHub plays four on the Coast, and each other map has one that runs where the map is. For a long run on all maps: `HARNESS_BUILDING_SEEDS=25 harness/build/play saves . harness/maps --case=random_building_more`. It found the merged tower that came back on the wrong square.

**Which towers hit flyers** is checked twice: `python3 harness/flyer_check.py` plays every tower and tier against kite surfers and compares with `data/tower_flyers.csv`, and `python3 harness/harness.py flyers` tests the tip. See [flyers.md](flyers.md).

**The small signs on a chest's cards** are checked by `python3 harness/card_signs_check.py`: every weapon on a parked car, once against surfers on the ground and once against kite surfers, and every effect against kite surfers. A weapon that works by itself has to hurt somebody then. `--strength` plays every weapon alone and says which ones are strong from the start. `python3 harness/harness.py loot` tests the new roll, throwing out, and both through the save file.

**The line beside each upgrade path** is checked by `python3 harness/path_lines_check.py`, which needs no build: every tower has a line for both paths, and a line that names an amount ("a third more") or a tier has the stat behind it in its row of `data/path_lines.csv`, which must still fit `data/tower_stats.csv`.

**Bosses, special enemies and surprises** have three blocks in a round's results, written only when there was something: `bosses` (for each boss his wave, how long he lived, how he ended, how close he came to the tank, what the tank, the car and the towers lost while he lived, and each move with how often and how long), `specials` (how many of each kind came and what was true at each step of their job) and `surprises` (which small ones ran, and how often the chest ran and Dustin came). They only read, so a round plays the same with them. `harness/mixes.py` keeps `bosses`. `python3 harness/harness.py surprises` plays every surprise through four endings, and `python3 harness/harness.py specials` tests the lullaby singer beside the car and Excess Baggage's bite. What they found first is in [findings/bosses-specials-surprises-in-the-harness.md](findings/bosses-specials-surprises-in-the-harness.md).

**The heights suite** (`python3 harness/harness.py heights`) checks build-view map and ring framing, reachable bird stars, and the weapons' floor below every deck with room for a car, including escort sharks below bridges.

**The chests on the maps** have a test drive: `python3 harness/harness.py chests` drives a new buggy at every spot of `data/map_loot_spots.csv` from all sides, without boost and with it, and says which ones are out of reach, too close to the border or leave the car in trouble. `--find` looks for the nearest better place for each one that fails. It needs the maps' solid shapes and takes under a minute per map. **After moving a chest, or changing a map's ground, run it with `--write`.** It notes what passed in `data/loot-checked.json`, and `node sim/check-data.mjs`, which GitHub runs for all eight maps, fails for every chest that doesn't stand where it was driven at.

**The gentler first hour** has its own: `python3 harness/harness.py firsthour` checks that a save which wasn't empty never changes (down to the bytes of its file), that the switch can be flipped in the middle of a first round, what a new start gets, that skipping the tutorial leaves the same save as playing it, and which of its tips shows when. See [first-hour.md](first-hour.md).

**The zip a friend sends after F3** has its own too: `python3 harness/harness.py problemzip` lets the game pack logs, crashes and saves full of names and folder paths, and looks for them in the zip. It needs no map.

**GitHub's check** builds the harness once and then tests in parallel: `saves` (the other defense maps), `tests` (the save tests, the mechanics, the first hour, the risky systems and `first-look`), `smoke` (every tower, weapon, item and boss), and the two halves of `against-unreal` as `play (1)` and `play (2)`. `check` at the end is green only when all of them are, so it stays the one name to look at. A new test goes where it fits, or gets a job of its own in [build-check.yml](../.github/workflows/build-check.yml) when it takes more than a minute. `python3 harness/check_rounds.py out.json` is what fails a scenario there: a round that broke, got stuck or missed a piece of art.

The harness defaults to half the logical processors locally, with at least one worker and at most four. In CI (`CI=true` or `CI=1`), it defaults to all logical processors. Set `HARNESS_BUILD_JOBS` for compilation and `WORKERS` or `-j` for rounds. The separate driving simulation uses the same default and reads `DRIVE_WORKERS`.

The first start compiles the game, about two minutes. After a change in the game's code only that file and what includes it is compiled again. After that, four cores play 30 to 40 rounds of five to eight waves a minute, and 6 to 10 full rounds of 30 waves.

| Command | What you get |
|---|---|
| `run file.txt` | Plays it and prints the results. `-n 100` sets the rounds, `-w` adds every wave, `--json out.json` writes the numbers, `--part 2/4` plays only the second quarter of the variants, with the seeds they have in one piece |
| `show file.txt` | The same results again, without playing |
| `draw file.txt` | Pictures from above of the key moments, and a film page you can scrub through |
| `real file.txt` | The same starts as files for the real game, and later the comparison. `--together` plays all variants that share their tables in one start of the game. It says which commit the files fit, and `python3 harness/real.py <folder>` says later what a newer version misses in them |
| `random` | Plays seeded random rounds across maps and difficulties looking for crashes, stalls and impossible states |
| `names enemies` | What enemies, towers, weapons, cars and so on are called |

- **Same seed, same round.** Rounds you've played are kept, so asking for 100 after 40 plays only 60 more. New code or new tables play everything again.
- **The maps** are too big for Git. In a cloud thread they unpack themselves from the project's shared folder, `harness/maps`. When a map changes, export it again with `sim/drive/export_world.py`, which comes with the driving test's pull request, and point `HARNESS_MAPS` at the folder.
- **The maps that unpack themselves are from 23 December, and older than the art.** They stay as they are, so that balance counts keep comparing like with like. With them the test `every_map_stops_the_right_way` fails and names `Water_tank` and `Rock_arch_bridge`, whose closed parts were turned to face outward on 25 December. For that test and anything else that depends on today's shapes, unpack the shared folder's `harness/maps-pr521` into a folder of its own and point `HARNESS_MAPS` at it. Its README says what it holds: eight maps and two races, without the Dam's landing stages of 26 December.
- **The test says which maps it checked.** A map whose file isn't in the folder is skipped, and the test's first line names the checked and the skipped ones. GitHub's check has the Coast only, so green there says nothing about the other maps and races.
- **After an export, check that the tank stands on the ground.** The ship's files were a day behind its map: the tank, the garage and the guide logs hung 12.6 m above the deck, so the robot never reached the garage (0 repairs in every round) and the ship looked far harder than it is. A map where nobody ever repairs is the sign. The right ship is in the shared folder under `harness/next-maps/ship-tank-on-deck`.
- **Two versions of the game:** check out the other one next to yours and set `HARNESS_REPO`, `HARNESS_BUILD` and `HARNESS_RUNS` to folders of its own.

**Chest and boost comparison.** After the build, run `python3 harness/loot_drive.py Coast SaltRush PipeDream` with those three maps exported. The Coast run uses an expert with a full garage on Easy for 12 rounds at 30 FPS so the same seeds can reach all 30 waves. Weapon levels are the sum on the car at the last fighting frame of the wave. A merged weapon takes one slot and can lower that sum, so the report also counts evolved and merged weapons separately. Boost time counts only fighting. The two races each use 32 seeds with a good driver in a new buggy, once at the old 1.3 seconds of boost and once with the current tank.

On 27 December, across those 12 Coast rounds, chests appeared 50.67 times per round before the change and 42.58 after. The driver opened 41.58 and 38.92. Enemy drops went from 46.1% to 74.8%, of which 25 chests per round came from marked enemies in the new game. Boost was active for 16.84% and 21.98% of the fight.

| Wave | Weapon levels before → after | Evolved before → after | Merged before → after |
|---|---:|---:|---:|
| 10 | 8.83 → 12.67 | 0.33 → 1.58 | 0 → 0 |
| 20 | 17.50 → 18.17 | 2.58 → 2.67 | 0.50 → 1.17 |
| 30 | 23.67 → 20.58 | 4.17 → 3.17 | 1.58 → 2.17 |

Salt Rush averaged 168.66 → 169.81 seconds and 21 → 23 wins out of 32. Pipe Dream averaged 187.29 → 188.03 seconds and 19 → 16 wins out of 32. These runs test the first two tracks only.

## Road Trip

`harness/build/play trips . player 4 600` drives the endless mode four times for up to ten minutes and prints one JSON line for each trip: how long it lasted, the levels, the crowd, how often nobody was near the car, and how long the bosses lived. The drivers are `player`, `ram`, `shy`, `straight` and `still`, and `player` takes its upgrades at random. Three more differ in skill: `new` doesn't notice what lights up on the ground, `player` notices half of it, and `good` notices all of it, boosts through lines and shock waves and picks good cards. `TRIP_SHOP=1` in front gives them everything from the shop, and `TRIP_ENDLESS=1` lets `trip_builds.py` go on after a win. Behind them go the numbers from F1, like `-TripPair Density=1.5 BossTough=2`. A change to the crowd or the upgrades shows here in half a minute.

`harness/build/play surround .` puts 70 people around a car without weapons at six moments of a trip. It prints how long the car lasts standing still, how close they come, and what boosting out costs. Settings go at the end, such as `Keep=0`.

`harness/build/play bosses . player 1` lets every boss of Road Trip fight a car of the strength it usually has by then, and prints how long it took, how much he was in the picture, how often he was rammed and what it cost. Settings go at the end, such as `BossOpen=6`.

`harness/build/play foes .` sends every event, elite, theme and boss of Road Trip once at a car that can't break, and drives seven minutes into the endless part. Run it after a change to the enemies.

`harness/build/play feel . <maps folder>` drives the same way in a few rounds and in every land of Road Trip and compares speed, time in the air, hops and how much the car goes up and down. Run it after a change to the land or the car.

**Road Trip's land** has a test drive of its own: `harness/build/play land . 40 200` drives 40 cars for 200 seconds each, with sharp turns at full boost and jumps to other lands. It fails when a car gets below the ground, stands still for more than 6 seconds or finds a step between two pieces of land. It also checks the formula: the same seed is the same land, no cliffs, every land as common as the others and no two sights in each other's way. `LAND_FROM=100` starts at another seed. `node harness/web/zones.js <page.html> <folder>` takes pictures of all eight lands in the browser version.

`python3 harness/trip_builds.py all 6 720` plays Road Trip with ten plans, such as drifting, ramming, jumping or only weapons. Each plan drives its own way and takes the cards it likes. It says how often each one wins, what did the damage, and which cards help or never get taken. A few plans with commas between them work too, and `Name=value` changes a line of the F1 page.

`harness/build/play tripkeys .` presses the keys in Road Trip through the game's own controller: on the road, in the pause and at the cards. It shows whether held keys drive on after a page and whether Esc, looking behind and the cards work.

`build/play tidetape <repo> tape.txt [island] [level] [seed] [speed] [first wave] [last wave]` lets a bot play Tower Defense and writes down every sound, loop and part of the music. `python3 harness/sound_mix.py tape.txt out.wav` mixes them from the files in art/sound, and says how loud the whole is, how often each sound comes and how far it stands above the rest.
**What it sounds like, without speakers.** `harness/build/play tripsound .` asks for every sound of Road Trip once and says which ones nobody hears, whether a boss or one of his moves comes without a warning, and whether the crowd buries a hit on the car. `harness/build/play triptape . tape.txt [route] [seconds] [from] [bot] [seed]` lets a bot drive and writes down every sound, loop and layer of music, as far away as it is for the camera. `HARNESS_TAPE=tape.txt` does the same for a round of the main game. `python3 harness/sound_mix.py tape.txt out.wav` mixes the tape from the files in art/sound and says how loud it is, how often each sound comes and how far it stands above the rest. On 2 January a round came to -19 LUFS and a trip to between -20 and -18, before the game's own volume.

`python3 harness/trip_screens.py <folder>` makes pictures of every screen of Road Trip: driving, cards, pause, garage, challenges and end. The game's own code paints them and [SlateTape.cpp](../harness/engine/SlateTape.cpp) writes down every plate, picture and word, so they look like the game without Unreal. The pictures called `round-...` show the same moments of a normal round, to hold the two against each other. The world behind the signs is a still picture. It needs `pip install fonttools` and Playwright.

**The same mode in a browser.** Everything that happens is the game's own code. The page only draws it, plays its sounds and reads the keys, fingers and gamepad. `harness/web/out` holds what gets built and stays out of Git, except for the scenery.

1. `python harness/web/art/icons.py . harness/web/out` and `sounds.py` with the same two folders make the icons and sounds, and `screens.py` the pictures and fonts of the game's own screens. `cars.py . <name from data/cars.csv> harness/web/out` makes one car, and needs Blender's Python like `scenery.py`.
2. `models.py . <crowd> <weapons> harness/web/out` makes everybody and every weapon with their real movements. Its two folders come from the game's own importer: `bake_crowd.py`, `bake_reactions.py` and `bake_enemies.py` write the first, `bake_props.py` the second.
3. `make -C harness/web -j4` builds the game's code with Emscripten.
4. `python3 harness/web/pack.py <folder with three and esbuild>` puts it all into `harness/web/out/road-trip.html`, which opens with a double click. With `--site <folder>` it writes separate files for a web server.

With a keyboard the page shows the game's own screens: they paint as on the PC, and `screen.js` draws that again. Phones keep simple ones with big buttons, and so does `?simple`. Add `?auto` to the address and a test driver plays. `?seed=5` picks the trip, `?touch` shows the phone's buttons, and M opens the page's own things to try. `harness/web/shoot.js` takes pictures and films.

## The modes and the main game together

**`harness/build/play modes . <maps>`** plays Tower Defense in its own level and a trip, and then the same round and the same race before and after each of them. The state has to match to the last bit, so a mode can't leave anything behind that changes how the main game plays. One of `tide`, `trip`, `files`, `round` and `race` (needs `PipeDream`) at the end plays only that.

`files` saves into a folder of its own and then plays both modes: the player's points and a round left in the middle have to stay as they are, and what the modes write has to open again at the next start.

`statics` lists every variable of the whole program that a mode leaves changed, for everything that changes only looks or sound. It's a list to read and never fails.

**`python3 harness/same_as.py <other checkout> <scenario files>`** plays the same rounds with two builds and names the first step that differs, and what. Use it for a branch that must leave rounds and races alone.

## A scenario

A small text file. Every line is optional, `#` starts a comment.

```
name: Is the storm tower too strong late?
map: Coast
difficulty: Hard
waves: 8-15
player: mixed, skill 0.6
tower: LightningTower 0/4 on square 3
weapon: SharkPack 3
rounds: 100

[now]
[weaker]
set: tower_stats.LightningTower_*_Damage.Value = *0.8
```

**`[name]` starts a variant.** It has everything above it plus its own lines, and every variant is compared with the first one.
**`sweep: player = mixed | car | tower`** makes one variant for each value. It works for tables too: `sweep: enemies.Surfer.Health = *1 | *1.5 | *2`. Two sweeps play every mix.

### The round

| Line | Means |
|---|---|
| `waves: 8`, `5-15`, `all`, `endless 10`, `test`, `first` | Up to wave 8, from 5 to 15, all 15, ten endless waves after them, the short test list, or [the tutorial](first-hour.md#the-tutorial) |
| `map`, `difficulty`, `car`, `driver` | As in the tables. `garage: 0`, `1` or `2` is a new garage, about two thirds, or everything |
| `bring: WaterCannon Freezer` | The tower kinds for this round |
| `xp`, `tank`, `health` | What you start with. Tank and health in percent |
| `tower: WaterCannon 3/2 at 47 135` | Path a 3 and path b 2, anywhere on the map, or `on square 3`. The game's own rules decide whether it fits |
| `merge: 1 and 2`, `upgrade: 2 to 3/2`, `knock: 1` | With the first, second and so on tower of the file |
| `weapon: SharkPack 3`, `effect: MoreAtOnce 1`, `drop: name` | Weapons and effects with their level, and dropping one from the car. A car with no weapon left after the first steps gets its own starting weapon at level 1, as the real game does with such a start file, and the round has a note. For a standing car that should do nothing: `weapon: FireTrail`. `drop: SquirtGun, none instead` keeps the car bare, for scenes that measure something else. The real game can't play those, and the export says so |
| `item: Grandpa`, `item: Goat` | Let the harness throw that road item (`data/items.csv`) once per wave through `AItemThrower` |
| `loot: off` | Keep chests off the map so solo weapon/item runs are not altered by random chest pickups |
| `enemies: 30 Surfer on road 1 at 100` | 100 metres down that road, or `near 20 -40`. `health 50` at the end changes theirs |
| `place: 32 60 90` | The car at x, y, looking to 90 degrees |
| `wave 9: 60 Surfer in groups of 10 on road 1 from 0 over 10` | Your own wave. The first line for a wave throws out what was in it |
| `seconds: 60` | Stop then |
| `fps: 144` | Pictures a second (default 60; also `--fps` on the command line, or `HARNESS_FPS` for direct `play` runs) |
| `frames: jitter 8-25, spike 50-250 every 4, pause 3 at 15` | Seeded uneven frame times for rounds and races: `steady`, `jitter <lo>-<hi>` (ms), `spike <lo>-<hi> every <sec>`, `pause <sec> at <when>`, optional `unclamped` (disables Unreal's 0.4 s world-tick cap while keeping `MaxPhysicsDeltaTime=0.05` on physics; also `--frames` or `HARNESS_FRAMES`) |
| `checksum: 30` | Record a 64-bit state checksum every N simulation steps into each round's JSON (`checksums`, or `checksums.json` for direct race runs), to pinpoint the first step where two runs diverge (also `--checksum N`, `HARNESS_CHECKSUM=N`, `HARNESS_CHECKSUM_DETAIL=1` for per-subsystem hashes, and `HARNESS_NO_FORK=1` to run seeds sequentially in one process) |

### Different numbers

- `set: enemies.Surfer.Health = 50`, or `*1.5`, `+10`, `-10%`. `*` in a row's name means every row.
- `data: folder` takes a whole folder of changed tables, for example the ones from a pull request. The path starts at the scenario file.
- **The garage replaces numbers of the car.** `cars.Buggy.RamDamage` alone does nothing once `garage_stats` has a row for it. The results say so when a change did nothing at all.

### In the middle of a round

`before wave 5:`, `in wave 6 after 30:` or `after 120:`, then nearly any line from above: `in wave 6 after 30: set enemies.TowerBreaker.Speed = *1.5`. Also `f1` for a line of the F1 menu, `clear`, `player` and `photo name`. A timed `player` line changes how the robot shops and drives from then on, for example three towers until wave 12 and thirty after. `python3 harness/test_player_change.py` plays one.

### Who plays

It's the game's own test robot, and you can bend it.

| Player | What it does |
|---|---|
| `mixed`, `car`, `tower`, `idle` | The game's own four: a bit of everything, mostly weapons, mostly towers, nothing |
| `rammer`, `driver`, `builder` | Only rams, only drives and fights, only builds |
| `random`, `average`, `planner` | Everything by chance, the plan below, and somebody who looks at what comes next, builds where most enemies walk and takes cards that belong together |
| `beginner`, `expert` | Less and more skill. The beginner also builds and chooses carelessly |

**Special tower squares:** `special squares 1` takes them first, `special squares -1` never uses them, and without it the robot treats them like any other place. See [special-squares.md](special-squares.md).

**New cards from a chest** are off for all of them, so older counts stay comparable. `reroll: on` in a scenario, or `MIX_REROLL=1` in front of `mixes.py`, lets them roll once per wave when nothing fits their plan, and throw out one thing they don't want per round. `python3 harness/count.py play reroll` and `average-reroll` are the count's own versions with it.

**They play towards the owner's target** for the end of a map: about 30 towers, half of them fully upgraded and the rest about half, and on the car about 4 evolved weapons or 1 or 2 merged ones. `mixed` builds up to 30 towers over the round, brings all of them to half first and then finishes 15. It saves up for expensive upgrades, puts its cards into 4 weapons and takes the effects that evolve them. `tower` and `expert` do the same with 35 towers. `towers 24, towers per wave 1.5, full towers 8, weapons 3` changes the plan, and `weapons 0` leaves the shopping to the game's own robot. `car` and `beginner` have no plan and stop at 12 and 18 towers. `like the game's robot: yes` plays exactly like the robot in Unreal, which stops at 9.

Add numbers to any of them: `player: mixed, skill 0.4, fight 0.5, keep away 6, chests 0.3, careless 0.3`. `to crowd 1` sends the car to the biggest crowd on the map, like `-ToCrowd=1` in the real game. Or tastes: `likes SharkPack`, `avoids WhaleDrop`, `builds only Freezer GiantFan`, `path WaterCannon b`.

### Races

```
race: SaltRush
player: good
rounds: 40
```

`SaltRush` or `PipeDream`, against all seven rivals. The driver is the game's own stand-in for a player: `average`, `careful`, `good`, `steady` (just drives) or `none`. `speed: 0.79` is a slower car, like a new one without upgrades, and `rivals: 3` leaves some at home. `garage: new`, `full` or a number of points takes the buggy from the garage. **What if:** `crash: 0.7` wrecks the car once after 70% of the way, `stand: 0.5 25` stops it halfway for 25 seconds, `boost: full` or `none` and `rams: 0` to `1` change how the robot drives. `set`, `data`, variants and sweeps work as for rounds, for example with `race_rules` and `race_rivals`. You get wins, places, times, falls, shortcuts and the spots where cars get into trouble, and for each tenth of the way the place, the gap to the best rival, how fast the others go next to you, and how often whoever leads there wins. `races-who-wins.txt` and `races-what-if.txt` ask who wins and what a mistake costs. Nothing else from the lists above works in a race, and there are no pictures of it yet.

**Down the Drain.** Earlier headless counts missed the current because the F1 menu had no window and never called the flood update. The race now runs it once per frame. The push starts after jump one and ends before jump three. The raised shortcut gets no push. The road under the spray uses dirt grip. The test `flood_without_window` checks the player and the rivals, the speed limit, the off switch and leaving the race.

**Counting races here.** `python3 harness/race_fairness.py run --maps MAPS --out harness/runs/race-tracks.jsonl` plays races on the long tracks, carries on where it stopped, and can leave out items (`--variants no_items no_Banana no_boxes`). `summarize` turns the file into tables. The latest result: [findings/race-fairness.md](findings/race-fairness.md).

**Counting races on GitHub.** `.github/workflows/count-races.yml` plays 40 races for each track and car in `harness/race-count.json`, without Blender and without anybody's computer. Make a branch called `count/...`, change that file, push: every push that changes it on such a branch starts a count, and on no other branch. So merging `next` into your work never starts one.

- **`versions`** are what gets compared: a `name`, the `track`, its `file` in the draft release `race-films` (a packed folder with `layout.json` and the `.glb` files), and a `code`, a commit that gets merged into the branch first. Without `code` it's the branch as it is. `cars`, `races`, `first` (the first seed), `player` and `switches` can stand in one version or at the top for all.
- **`scenarios`** plays scenario files instead or as well: `{ "scenario": "harness/scenarios/races.txt", "tracks": { "SaltRush": "race_SaltRush.tar.gz" } }`.
- **The result** is on the run's page. The artifacts `races-<number>` hold every race as JSON, and `report` holds the numbers.
- **It counts** time, wins, places, falls, cars put back, landings beside the road for each jump, the metres to the rivals in each fifth of the way, and stretches of over 10 seconds in which nothing happens to the player.
- **A longer track** from `Game/Tools/stretch_race.py` works the same way. Faster cars switch themselves on there, as in the game. With `metres` and `route` (the track's `art/.../source/route.py`) GitHub makes the longer track itself from the usual file, with the script of the `code` that gets counted.
- **`race_track.py`** turns a packed track into what the harness reads. On all seven tracks it gave the same triangles as `export_world.py` on 30 December. Plants aren't in the packed files, so their trunks come from `race-trunks.json`. A new kind of plant with a trunk needs `race_track.py --trunks` once, or cars drive through it.
- **40 races are few.** A win rate can be 15 points off by chance. With 160 it's about 8.
- **Cars come apart again since 30 December.** Before, two cars that got inside each other stayed there and crawled along together, for up to two minutes. The wall a car came through pushed it further in. Contact is different in every race since then, so compare win rates only within the same version of the harness. On Salt Rush they moved by 3 points at most. The test is `cars_come_apart`.
- **How cars got inside each other** stands in the report too, and how long a rival that was put back could be driven through. Cars still overlap for 1 to 7 seconds after a bump or a landing, mostly one on top of the other, and then come apart.

## Thousands of mixes

```
python3 harness/harness.py mixes --name v42 --minutes 30
```

Plays as many full maps as fit into half an hour: every tower alone, every pair, random players, average ones, ones who plan well, and hundreds of mixes thrown together by chance. They differ in towers, how many, where, in which order they're upgraded, weapons, effects and how much the car does. Then it prints who wins how often on which difficulty, and what each choice is worth.

**There are two stages.** This one is rough: only numbers move, in steps of a quarter second, on the simple simulation in `sim/`. That makes hundreds of full maps a minute possible on four cores, where the game's own code manages about eight. The exact stage is the game's own code, like everywhere else on this page.

| Add this | What it does |
|---|---|
| nothing, the same line again | Goes on where it stopped and adds more rounds |
| `--data folder` | Other tables than the ones in `data/` |
| `--check 100` | Plays 100 of the rounds again exactly and says how well both stages agree |
| `--again 10` | Plays the 10 best and 10 worst mixes again exactly, more often |
| `--every 2` | Every tower, alone and beside three others, twice on every map, exactly. Also the six the rough stage doesn't know |
| `MIX_MAPS="Corn Moon"` or `MIX_HAS=Whirlpool` in front | Only these maps, or only mixes with this tower |
| `MIX_STEPS=1` in front | The exact rounds at 120 pictures a second instead of 60. `harness/count.py` does this by itself |

### The count that several machines share

`python3 harness/count.py list` names the versions of the game that the difficulty is counted for: the good setup, an average player, the robot that always drives into the crowd, hard, and one for each rule or number that is up for a decision. `python3 harness/count.py play good` plays one of them, 24 rounds on each of the eight maps at 120 pictures a second, with fixed seeds, and writes `harness/counts/good.jsonl`. `python3 harness/count.py show good hard` puts the numbers side by side, map by map. `python3 harness/count.py lost good hard` says what the lost rounds die of on each map: tank or car, in which waves, which wave cost the tank most, and which kind of surfer did it. One version takes about 40 minutes on four cores, so each machine takes one or two and sends its result file as a pull request. It needs all eight maps.
| `--only good,average --level Medium` | Only these players on this difficulty. With `--check 42` they're played exactly instead, 21 each |
| `--garage 1` | Exact rounds with a car that has about 60% of the garage upgrades. Without it the car is new |
| `--report` | Only counts what's there |
| `--part 2/4` | A quarter of them, for one of four computers |

- **Give each version of the numbers its own name.** The rounds stay in `mixes/<name>/rounds.jsonl` in the runs folder, one line each with the mix and what came of it, so a new question often needs no new rounds. `numbers.json` next to it has all the tables.
- **The owner's layout has its own players.** `good` shops and drives like an expert and puts slowing and burning towers in the first part of the road, with area damage and towers for big targets right behind them. `turned` builds the same the wrong way round, `anywhere` leaves the places to the robot. `lean` is good with only three towers in the first third and everything into finishing one of them, and `clam` builds Clamantha second (only exact).
- **Plans are made for 15 waves.** With 30 waves, a player builds half as much per wave. Tables with "early, middle and late" mean thirds of the round.
- **Compare a new balance with `good` and `average`:** first the fast stage with a few hundred rounds, then 40 or more exact ones for the version you want. If the fast stage is far off, only the exact one counts.
- **Points** say how much more often rounds with that choice were won than the same kind of rounds usually are. 5 points with ± 2 is something, 5 with ± 6 is nothing.
- **Six towers are missing in the rough stage,** because `sim/` doesn't know them: MaxVolume, UrchinNursery, HermitCrab, ShirtCannon, Signpost and Bank.
- **Surfers all stay on the road in the rough stage.** In the game and in the exact stage most leave it since 24 December (`LeaveRoadShare` in `rules.csv`), and later waves have a main road. The rough stage knows neither, so for anything about where surfers walk only the exact stage counts. `ROADS` in `harness/rough.mjs` can let them roam there.
- **Waves come by themselves in both,** as in the game. For the old way in the exact stage, set `HARNESS_SWITCHES=-OwnWaves`. The tables need the `Nonstop` rows in `rules.csv`.
- **`sim/` has to be one with `roam.mjs` and `dustin.mjs`.** If yours has none, point `HARNESS_REPO` at a copy of the game that does.
- **The health in `wave_scaling` doesn't reach everybody.** Surfers with `HealthGrows` off in `enemies.csv` always have the health written there. Those are nearly the whole crowd, so a wave barely gets harder from that number.
- **After a big change to the game,** run `--check` first. If the two stages no longer agree, adjust `harness/rough_strength.json`: how strong each tower and weapon is there, measured against the exact stage. 0.8 means the simple simulation thinks it's a quarter too strong.

**The words for the players** also work in a scenario: `player: random`, `player: average` and `player: planner`.

## Towers side by side

```
python3 harness/towers_together.py
```

Four short counts with the game's own code, on the Coast at 120 pictures a second. Together they take about eight minutes on four cores:

| Suite | What it plays |
|---|---|
| `pairs` | Every pair of finished towers against the same mixed crowd for 45 seconds, plus a few pairs on their other path |
| `merged` | Every merged tower against its two parts standing apart: the mixed crowd, bosses, the real waves 1 to 30 and wave 23 |
| `triples` | Chosen sets of three, against the mixed crowd and in the real waves |
| `reactions` | Every reaction between two elements, switched off and on |

`--suite merged,reactions` plays only some of them, and `--report` prints the tables again without playing. Rounds already played are kept under `towers-together` beside the other runs and aren't played twice, as long as the tables in `data/` stay the same.

It only measures. The tables say what did how much damage with which towers side by side; what that means for balance is not decided there.

## One save from zero

`python3 harness/journey.py --first-hour` plays one empty save to the end: every map on Easy, every race to the next one, then five endless waves and every map on Medium. `--no-first-hour` plays it with the gentler start switched off, and without either it's whatever `FirstHour` in `data/rules.csv` says. `--player good` takes the big count's good setup, which chooses four towers, and the good race driver. The average player brings every tower there is room for, in the table's order, and that loses far more often on Medium: 7 of 32 against 22 of 32 from the same save. `--shop cars` saves the garage points for cars instead of upgrades. A whole trip takes about ten minutes. `--from <folder> --medium 5` starts from a copy of the save in that folder and plays only what comes after the last map: every map on Medium, up to five tries each, and says how many it took. `--seed 100` gives other rounds. `--player average-four` is the big count's average player, who picks four towers by chance, and `--skip Ski` leaves a map out of that part.

- **Every round and every race is a start of its own on one save folder,** so the save is read from its files each time, like after closing the game. A round starts from the save the way `SMenuScreens::StartRound` does (garage, towers that are open, difficulty), is paid by the same calls as the menus, and is kept between waves by `FRoundSave::Watch`. Once, on Redwater, the game is closed between two waves and the round goes on from its file.
- **A race counts as the player's own,** like in the game's `-RaceTrip`: in the car from the garage, paid by the race itself, and it opens no map. After each new map the trip drives its course once. `-RacePays` after the race's name does that for any race started with `harness/build/play`.
- **It checks** that every map and race opens when it should, that a round is paid once and counted once, that the points on the results are the points in the save, that nothing is lost between two starts, that the towers and tower spots the stars owe are there, and that a race changes nothing but points, the race and the map it opens.
- **It reports** rounds, races, hours of play, the longest stretch with nothing new, and points against the prices of cars. `report.txt` and `steps.json` are in `harness/runs/journey` or the folder after `--out`.
- **It needs all eight maps and all seven races.** Export the ones that are missing with `sim/drive/export_world.py <name> <folder>` and point `HARNESS_MAPS` at the folder. The ship's race also needs `scipy`, Black Run `scikit-image`.
- **What it skips.** The trip skips menu navigation, travel between levels and the ending sequence. It now runs the driver challenge watcher during play and compares the drivers and hats before and after each restart. It checks that a race win leaves a time for the route actually driven. For long races, use `python3 harness/race_track.py <exported-long-folder> <base-track-name> <maps-folder>` for each track, keeping the short tracks in a different folder.

### Earning and keeping rewards

`python3 harness/harness.py saves` includes the cases below. Run one with `harness/build/play saves . harness/maps --case=driver_goals`. Each uses temporary test files, with both ordinary writes and a slow writer. A missing level is reported separately. Use the full set of exports to check every map and both sets of race courses.

- `campaign_from_empty` checks the order of the maps, gate conditions, star rewards, first wins and endless records. `whole_garage` spends income from specified results through the shop and checks the price, the stat change and the saved levels of every car. The [garage estimate](progression.md#garage-costs-in-the-game) gives the assumptions.
- `driver_goals` runs the watcher with car states, contacts, wave transitions, pickups and landings. `last_frame_drivers` closes between the last pickup and the results. `reward_restart` checks overlapping chest totals and two wins less than a second apart. `star_route` compares every unlock announcement with what is actually playable after loading.
- `all_stickers` makes each merge twice through chest choices or paid tower upgrades. `handbag_tiers` buys the relevant upgrades, throws the bag and continues the round. `all_hats` checks the goal thresholds and victory conditions, notifications, a blocked write, a fresh process and equipping. It supplies some event counts directly. `geyser_hat` checks actual launches and a near miss. A passing threshold test alone cannot establish how often the event occurs.
- `race_finish` and its six companion cases check the race director, scoreboard and both routes' records. `interrupted_record` checks a shutdown between the profile payout and the time file, including a faster time set by an older edition. These tests supply the order at the line. The trip above tests actual driving.

**Spoiler warning.** The cases beginning with `finds_` and `race_find` check the locations and saved rewards by placing a car along the route. The `after_win_` group covers the ending, including interrupted and repeated play. Their source and failure messages can reveal details.

## Two thumbs on a phone

`thumbs: normal` in a scenario lets two thumbs drive instead of keys, through the game's own `STouchControls`. They react late, slide, slip off and let go now and then. `good` and `clumsy` do that less and more. `python3 harness/thumb_bench.py` plays the same seeds with keys and with thumbs and compares them.

- **How clumsy a thumb is, was guessed.** Nobody has measured a real player yet, so a difference between keys and thumbs shows a direction and no exact number.
- **Don't count on Easy.** Both win nearly every round there: 99 and 100 of 100.
- **Boost and drift together** are one thumb sliding from one button to the other, as in the game.
- **`flips_attempted` also counts the thumb trembling in the air.** `flips_landed` is the one to compare.

## Random player

```
python3 harness/harness.py random --maps Coast,Redwater,Dam,Ship,Corn,Airport,Ski,Moon --difficulties Easy,Medium,Hard --modes normal,endless,own_waves --rounds 3 --seed 1000
```

Drives, brakes, pauses, builds (on squares and free spots), upgrades, repairs, merges, sells, moves, picks chest cards, throws items, uses car tricks and swaps endless weapons/effects at random across maps, difficulties and modes. Every step checks for crashes, negative XP or garage points (accounting for Clamantha's credit), waves that never end, stuck pauses and out-of-bounds or NaN actors.

- `--replay --map Airport --difficulty Medium --mode own_waves --seed 3011` replays one seed and records its action trace.
- `--shrink --map Airport --difficulty Medium --mode own_waves --seed 3011` shrinks a failing seed's action trace to the shortest sequence that reproduces the finding.
- `--from-wave N`, `--start-xp N`, `--seconds N`, `--real-seconds N`, `--endless-waves N`, `--steps N` and `-j N` control starting state, limits and parallelism.

## Reading the results

- **The range is what counts.** "Won 9 of 12" can mean anything from 47% to 91%. Telling 50% from 60% takes about 400 rounds for each side.
- **"Not chance"** means 95% sure. With many variants and many numbers, one in twenty looks sure by accident, so play a surprise again with `--seed 1000`.
- With fewer than 8 rounds everything is called a hint.
- **`-w` shows every wave:** who got to the tank on which road, what the tank lost to whom, and how many fell in the last fifth of their road. If nobody gets that far, the tank isn't in danger.
- **"Against the target"** shows how close the end of the round is to what the owner wants (see "Who plays"). Full means a path at 6, half at least 3 upgrades, low fewer. The line below it compares what the towers are worth with what the target costs at these prices. `-w` shows how it grows from wave to wave. A weapon counts as evolved once it's at its last level with the right effect, also while its new trick isn't switched on in the game.
- **`around` in a round's numbers** says how much went on near the car, one line for each wave: the wave, its seconds, how many surfers were within 40 m of the car on average, the share of the time with fewer than 10 of them, everybody on the map, the biggest crowd anywhere in a square of 60 m, how far the car was from that one, the most within 40 m at one moment and the longest uninterrupted time in that wave with fewer than 10 nearby, in seconds. Samples are about half a second apart. The robot looks after the tank first, so it meets fewer than a person who drives for the crowds would.
- **`tank_half_seconds` in a round's numbers** is the shortest time in which half a full tank went, measured twice a second while a wave is on. 0 means the tank never lost that much. It says whether a player who sees the tank going down still has time to drive back. `harness.py mixes` keeps it for every round.
- **Damage for each XP a tower is worth** also depends on where it stands and what else shoots there. For a fair duel, use a fixed crowd as in `tower-duel.txt`.

## Is it the real game?

| | Harness | Real game |
|---|---|---|
| Surfers beaten, Medium and Hard | 784 and 862 | 784 and 862 |
| All damage together, Medium | 111,712 | 111,712 |
| XP, seconds, speed, drift, air, what tank and car lost | | all in the same range |

That's 40 rounds here against the 8 comparable rounds that exist from Unreal, on an earlier version of 23 December. **Eight are few,** so win rates aren't proven to be equal yet. The two sides can't match shot by shot, because Unreal's physics rounds differently.

**To compare again** on the Mac, or on the PC while the owner isn't playing: `harness.py real harness/scenarios/against-unreal.txt` writes the starts and prints the Unreal command for each variant. Put the reports next to it and run the same line with `--results report-1.json report-2.json ...`.

**Scenes made for this comparison** are in [real-game-scenes.md](real-game-scenes.md): ten weapons and every tower by itself, a boss wave and a wave of special enemies, with the harness's numbers. A start file carries towers, weapons and, with a `place:` line, the car's place. `seconds:` becomes `-RoundSeconds=`. Enemies only reach the real game as a `wave` line, not as `enemies:` or anything in the middle of a round, and the tool says so.

## Covered

- **Coast, Redwater and the dam**, all waves, bosses included, and endless
- **All 26 enemies, 15 towers and 41 weapons** were each tried once, also those that aren't switched on in the game yet
- Levels and paths, merged towers, effects, evolutions, merged weapons, chests, choices, repairs, building on slopes
- The three cars whose code is in the game, all drivers' bonuses, garage levels
- Starting at any wave, changing anything halfway
- Both races with all rivals, items, shortcuts and falling bridges
- **The ground of a map stops only from the side a face looks to,** as in Unreal. A car on the road drives up through a floor that hangs over it, and a ray from below goes through. Things with their own shape, like a tower or a rock, stop from every side. The mechanics test `ground_stops_from_its_face_only` holds this
- **Which side stops is checked on every map file that is there,** by the mechanics test `every_map_stops_the_right_way`: a ray from above lands on the same ground on every point of every surfer path as it did when triangles stopped from both sides, every closed part of a solid piece faces outward, and every hull and trunk stops a ray from inside and from outside. In Unreal a plant's hull and a palm's trunk are real shapes that stop from every side, so the harness's "trunk" pieces do too. Ground, solid pieces, the tank and the gate are triangles in Unreal (`build_content.py` sets "complex as simple" for them) and stop from their front only. GitHub's check has only the coast's file, so the other maps are checked where their files are: `python3 harness/harness.py mechanics` in a cloud thread. No piece is inside out since 25 December. An export from before that still has up to three of them, so export it again if the test names one: [findings/inside-out.md](findings/inside-out.md).
- **The water tank's smooth, invisible walls,** which only cars feel (`TankGuards.cpp`). They are `PhysicsOnly`, so no trace finds them and the car bumps into them all the same, as in Unreal. The mechanics test `tank_walls_hold_cars` drives 40 runs a map into the gate's edges, the door posts, the side rooms and the walls outside, and then tries gas, back and steering for three seconds each: the car has to be 2 m away, and never in a side room. It also holds that the walls stand at the tank, which they only do when a component's `Bounds` are right
- **Every invisible wall for cars.** Besides the tank's, the game has them between the houses of the dam's town (`TownGuards.cpp`), in the coast's creek (`CreekGuards.cpp`) and wherever `data/map_guards.csv` says (`MapGuards.cpp`). The mechanics test `every_invisible_wall_stands` opens each of the eight maps and holds that every shape pushes a car's body, that each lake house has its box at its place, that something closes the gap under the town's roof bridge, and that a map has as many walls from the table as the table has rows for it. On 26 December that was 44 shapes at every tank, 19 in the dam's town, 8 in the creek, 14 on Redwater and 6 on the Ship. The harness's boxes are shells: a car that is put inside one drives around in it, where Unreal presses it out.
- **Stuck at the same place again.** A car that is put back for being stuck lands on the good spot from a moment ago, and the second time at the same place farther away (`PutBack::FTroubles`, used by `ABuggyPawn::Recover`). The mechanics test `stuck_again_lands_farther_away` drives the same short stretch on the Coast and has the car put back ten times: farther away the second, third and fourth time, on the closest marked spot that is far enough when no good spot is, never more than three times the distance, the usual spot again for water, for the R key, at another place and with the F1 line at zero.
- **Running along a tower while steering at it.** A car that noses into something slides round it (`FBuggySim`, "Nosing into a tree or rock"), and the steering chooses which way. For a car that already runs along a tower and steers toward it, that chooses the way back, the nose never gets round against the tower, and the car crawls there. In rounds, the steering only chooses when the hit is nearly head-on (`FBuggySim::HeadOn`, starts at 15 degrees; 90 is always). The mechanics test `cars_get_round_towers` builds a tower on the Coast, passes it 64 times on every side, close enough to touch, and steers at its middle from then on, checking that 15 degrees stays on by default for rounds (and 90 for races) and cuts time below 2 m/s to less than four tenths of 90 degrees.
- **Where no car can drive out.** Two places are closed all round: the space between the tank's body and its invisible walls, under its belly and about 5 m wide on each long side, and the inside of each town house on the coast, which is a box without a door. Nobody drives in, but a car that is set down there drives up and down fast enough for the game to keep the place as a good spot. So the first put-back used to set it down in there again, and only the second, which lands 25 m away, got it out. `ShutIn::At` says where these places are, the tank's from the same numbers as its walls (`ATankGuards::Behind`) and the houses' from the pieces in the level, and `ABuggyPawn::WatchForTrouble` keeps no good spot there. Two mechanics tests hold it. `put_back_never_lands_behind_the_tanks_walls` sets a car down on both sides of the tank on every map it finds, holds the gas for 30 seconds, and fails when the first put-back lands behind the walls or the car is behind them again afterwards. `put_back_never_lands_inside_a_town_house` drives a few metres inside one house of each kind and puts the car back: with the F1 line off it must land inside, as it used to, and with the line on outside. In the harness a house's walls only stop a car from outside, so that test brakes before the far wall, and it says nothing about how a car in a house behaves in Unreal.

- **Cars weigh, turn and are seen as in Unreal.** Two things were wrong until 30 December. The harness made every car far too easy to swing round: Unreal scales a car's size with `InertiaTensorScale` and not its inertia, and the roof has a weight of its own. And the harness's game saw a car the moment it had moved. Unreal's async physics hands places and speeds back two steps late, 0.017 s, so a driver there steers a little less exactly. The mechanics test `cars_weigh_as_in_unreal` compares both with numbers that Unreal printed. A race test prints the weights in Unreal too: look for `weighs` in the log.
- **Races against the real game.** Compared on 30 December with the Mac's races in Unreal, average driver. The buggy's middle times and wins on the longer tracks, Unreal from 40 races each and the harness from 160: Salt Rush new 257 s and 52% against 252 s and 56%, upgraded 211 s and 58% against 210 s and 71%, Pipe Dream new 252 s and 38% on both sides, upgraded 213 s on both sides and 55% against 50%. On the longer Final Boarding Call the average speed of 13 of 15 new cars was within 3%, the lost luggage and the swan boat were 5 to 6% too fast. The upgraded dragster needs 208 s on the longer Salt Rush and 213 s in Unreal. Race counts from before that day used the old cars. The buggy was close by luck, the dragster and the motorcycle were far too slow.

## Not covered yet

- **Players don't merge towers** on their own, so win rates leave out merged towers. A scenario can merge two with `merge`
- **A whole playthrough** from the first round to the last map, with the garage growing on the way
- **Sound, pictures and speed.** Nothing is drawn, so it can't say how something looks or how fast it runs
- **The towers' solid shape:** the car only bumps into the five kinds that bring their own shape for it, and drives through the others
- **A person.** The robot doesn't get scared, distracted or better. It shows what's stronger, not what's fun
- **Finales and boss moves** play, but nobody has compared them with the real game
- Fire trail, lightning link and tornado drift did nothing in the one-by-one test, because they need boost, a tower or a drift

## After the art of a tower has changed

`python3 harness/towers.py` reads out of the Blender files how the towers are put together and when something happens in their moves, and writes both into `harness/art`. It needs Blender as a Python module (`pip install bpy`) and takes 15 seconds.

**The weapons have the same kind of files.** `props.json` (how long each clip takes and where named places are) and `weapon_places.json` are small copies of the finished game's own from `Content/Data`. Without them every clip took one second, and the evolved octopus did no damage at all. After new weapon models, copy both again.

**This matters for the results.** Many towers only shoot when their animation says so. Until 24 December the harness had no animations, so the ramp tower never fired a shot in it. Other towers that wait for theirs may have been affected too: lifeguards, nursery, hermit crab and speaker. So play rounds from before then again if they had one of these towers.

## When it stops compiling

New game code sometimes uses a part of Unreal for the first time. `harness.py build` then names it, and the small engine has to learn it:

| Where | What |
|---|---|
| `engine/Core.h`, `CoreMath.h`, `Files.h` | Strings, lists, JSON, vectors, files |
| `engine/Engine.h` | Actors, components, world, timers |
| `engine/Physics.h` | Rigid bodies, rays and sweeps against the map's triangles |
| `engine/Slate.h` | Screens, which do nothing |
| `engine/Early.h`, `Later.h` | What the speed and look code asks of Unreal: drawing, loading, the console, the list of the game's files. None of it does anything, because the harness draws and loads nothing. `Early.h` holds what classes in `Engine.h` mention, `Later.h` the rest |
| `Plants.cpp`, `Films.cpp` | Stand in for the game's `PlantDraw.cpp` and `FilmTape.cpp`, which only talk to the graphics card. The `Makefile` leaves those two out. A new file of that kind is quicker to leave out the same way than to teach the engine everything it asks for |
| `Stage.cpp` | Puts a map together like the level in the game |
| `Rounds.cpp` | Plays one job and writes what happened |
| `scenario.py`, `results.py`, `draw.py`, `real.py` | Scenario files, statistics, pictures, the comparison |

**Give the stand-in the same behaviour as Unreal, or let it fail loudly.** A quiet wrong answer costs more than a missing function.

**Stand-ins must offer nothing that Unreal 5.9 lacks.** Match Unreal's types, signatures and explicitness (for example `UE::FSharedString` for `FJsonObject::Values` keys, no `operator bool` on `TWeakObjectPtr`, no extra members or implicit conversions) and keep harness-only helpers private so code that would fail in Unreal fails in the harness too.

**Stand-ins give the types Unreal gives, and the build checks it.** On 26 December `next` didn't compile on the PC: a line put a random stream's `FRandRange` into a float's braces. In Unreal that function gives a double, which MSVC refuses there (C2397). The harness's stand-in gave a float, so nothing here saw it, and Unreal's own clang build lets such a line pass too. Since then:

- `engine/UnrealTypeRows.h` lists 1,712 expressions with the type the real Unreal 5.9 gives for each, or that Unreal doesn't compile it: maths with every mix of float, double and whole numbers, random streams, vectors, rotators, transforms, colours, boxes, times, JSON, and what the world, actors, components and Slate give back.
- `engine/UnrealTypes.cpp` holds the small engine against that list at every build. A stand-in with another type than Unreal's stops the build with the row, and so does a stand-in that accepts what Unreal refuses. Rows the small engine has nothing for wait until it has, so a new stand-in is checked from its first build.
- The game's code is then built with `-Werror=c++11-narrowing`, which finds what MSVC's C2397 finds.

When you add a stand-in that isn't in the list, add its rows and let the real Unreal fill in the letters: `python3 harness/unreal_types.py probe` writes a file into the game's source folder, one build of the game with clang and `-ferror-limit=0` fails on purpose with one error for each row, and `python3 harness/unreal_types.py read <what the build printed>` writes the letters and takes the file away again. Until then the harness doesn't build either, because it compiles everything in that folder. Don't type a letter from memory: 73 of the first 1,712 rows were wrong in the small engine, and each had looked right to whoever wrote it.

**After a big merge, check all files at once.** On 24 December `next` took in the speed and look work, and 258 of 308 files stopped compiling, most of them over a handful of missing names. `clang++ -fsyntax-only -ferror-limit=40` with the build's own options and its `game.pch` goes through every file in under two minutes on four cores, where a real build stops at the first few. Fix the names that show up most often first, because they hide the others.

**Then play a round before trusting it.** A file that compiles can still stop the first round: the new shadow code asked every object for its package, and the stand-in gave it nothing. `gdb -batch -ex run -ex bt --args build/play job ...` with the line `harness.py` prints names the place.

## Looking for memory mistakes

`make -C harness -j4 SAN=address,undefined` builds a second harness in `build-san-address-undefined/` that stops nothing and writes down every read outside of memory, every use of something already gone and every number that overflows, with file and line. `SAN=thread` does the same for threads. On Ubuntu it needs `libclang-rt-18-dev`. Start it with `ASAN_OPTIONS=detect_leaks=0:halt_on_error=0`, because the small engine never cleans up its objects. Null pointers in `SignKit.cpp` in risk tests that draw signs are false alarms: the small engine has no renderer. What was found so far: [findings/sanitizers.md](findings/sanitizers.md).

## One slow step in a late fight

Build with `python3 harness/harness.py build`. With the exported Coast, Dam and Ship maps, run these from the repo root, rebuilding after the change.

```
python3 harness/step_cost.py notes/before --seeds 1 2
python3 harness/step_cost.py notes/after --seeds 1 2 --against notes/before
```

Each run needs a fresh output folder. It plays one round at a time, with the full drawing code that the harness supports. The [stress scenario](../harness/scenarios/late-crowd.txt) starts at wave 30, places 35 towers and six weapons including Ghost Cars, puts 800 extra surfers on four roads and lets the landing queue fill the beach. It raises the alive limit to 1,000 and increases health to keep them there. Groups can take the crowd a little over the limit. This is a load test, so it stops after 49 seconds.

The CSV beside each round measures just the world step. On Apple Silicon it counts process instructions. On Linux it measures process CPU nanoseconds, so run on a quiet machine. The counter includes the harness engine and synchronous substitutes for Unreal tasks. It excludes the harness observer, scripted actions, writing the row and checking the state. The first steps include setup such as finding paths on the Dam. Filter by wave and alive count to separate those from combat. The boss column means at least one boss is alive. Opened counts chests and merged counts weapons spent on merges. A rise marks a step to inspect, not the cost of the event alone.

The comparison checks the harness state hash every step and all reported fields except elapsed time. It can't compare rendered pixels, GPU cost or Unreal's scheduling. For other defense scenarios use `--scenario`, and for a saved executable use `--play`.
