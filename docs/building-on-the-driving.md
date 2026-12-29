# Building on the driving

For whoever adds waves, towers and weapons. How to build and run is in [how-to-run.md](how-to-run.md).

## Where things are

Everything is C++ in `Game/Source/WipeoutBuggy`. There are no Blueprints, and the level holds no hand-placed work.

| File | Job |
|---|---|
| `BuggySim` | The driving physics. Runs on the physics thread at 120 steps a second. |
| `BuggyPawn` | The car: input, camera, tricks, recovery, effects and sound. |
| `BuggyTuning` + `Config/DefaultBuggy.ini` | Every driving number, in metres and seconds. |
| `MapActors` | `ADriveMap` (bounds, water level, start, recovery points), `AGeyser`, `AArtInstances`. |
| `DriveGameMode`, `DriveHud` | Starts the drive. The HUD is simple Slate, waiting to be replaced by the approved screens in the `art` folder. |
| `PuffField` | Dust, spray and flames in one draw call. |
| `Sea` + `Tools/shaders/sea_*.hlsl` | All water: colors, swell, foam, rivers, wakes, spray and waterfall mist. |
| `Birds` | The seagulls. |
| `Leaves` | Leaves and petals that fly up when a car drives through plants or bumps into a tree. |
| `DriveTest` + `Tests/drives.json` | Test drives, frame-by-frame logs, pictures and video. |
| `Loadout` | What the car carries, what a chest may offer, and merging. Only rules, no pictures. |
| `Arsenal`, `ArsenalWeapons` | Fires the weapons, moves what they throw, and bolts their parts onto the car. |
| `LootField`, `LootScreen` | Chests on the map, the pick of 1 of 3, and the 12 slots. |
| `PropArt` | Shows the animated weapon models as instances. |
| `TowerActor`, `StormTowers` | All towers: health, upgrades, parts and tiers, and how the first four fight. |
| `TowerAct`, `KickerAct` | Towers with a character of their own. Moves come from `TowerMoves`, which reads what the art wrote. |
| `MergedTowers`, `MergedArt`, `MergedShows`, `MergedCrowds` | Two finished towers that become one, see [merged-towers.md](merged-towers.md). |
| `TowerTest` | Tries out one tower: squares it fits on, a picture of every tier, test drives over Kicker's ramp. Its options are at the top of the header. |
| `WeaponTest` | Films every weapon in a crowd and measures the frame rate. Its options are at the top of the header. |
| `Tools/Import-Weapons.ps1` | Exports, bakes and imports the weapon models. |
| `Tools/join_paints.py` | Puts the painted and the glowing part of a weapon under one material, so each costs one draw order instead of two. Runs by itself after `bake_props.py`. |
| `Tools/build_content.py` | Imports the art and builds the whole level. |


## What sits on the car or comes out of it

**Ask `ABuggyPawn::Drawn()`, never the actor's transform.** The picture leans into turns, does wheelies and stunts, grows in Giant mode and rides on a crowd, and the actor knows nothing about any of it. `OnDrawn` takes a place on the car at rest and gives the place in the world, `DrawnWay` does the same for a direction, and `WheelGround` says where a wheel you see touches the ground. `ARaceRival::Drawn()` is the same for the rivals. The harness test `fire_stays_on_the_drawn_car` checks every vehicle, and `-MenuTest=fire -ViewCars=all` shows them, including the shopping cart. Add `-BoostSize=1.8` to try them as giants.

For a point on a moving part, `Drawn("Engine")` or `Drawn("Tail")` takes the same coordinates as `Drawn()`. The mount’s rest position and rotation come off before its current movement goes on. The motorcycle uses its steering mesh for the lamps and its rolling wheel meshes for the saws, with the tire spin removed. The harness test `moving_weapon_parts` checks these and the choice of both wave taps.

## Hooks that are ready

- **The car's state:** `ABuggyPawn::GetState()` gives speed, air time, boost, drifting, ground type and wheel contacts. That covers weapons like fire trail, tornado drift and speed is power.
- **Landings:** `OnLanded` fires with air time, impact, flips, spins and the boost earned. Meteor landing can start from it.
- **Pushing the car:** use `LaunchFrom`, `PlaceAt`, `AddBoost` and `Recover`. Don't set the car's velocity directly.
- **Named map points:** every gameplay marker except recovery points and road curves is a `TargetPoint` in the level. Its label is the marker's name and its tag is the part before the underscore: `Spawn`, `Attack`, `TowerSquare`, `TowerGroup`, `Loot`, `Tank`, `Garage`, `RaceGate`. They face the way of travel.
- **The race gate:** the barrier is its own movable actor, `LOCK_rising_barrier`. `MapGate.cpp` raises it 6.2 m when the map is won and keeps it up through the endless waves. On the ship, the dam and the moon it hangs open from the start, because a race arrives there. After the win, between two waves, a small sign offers the race to a car within 30 m of the open gate. Its key saves the round and leads to driver and car (`SMenuScreens::TakeRace`).

## Around the round

| File | Job |
|---|---|
| `Profile` | Points, garage, unlocks, records and the last picks. `UProfile::Get(anything)` gets it |
| `SafeFile` | Writes both files so that a crash or a broken file never costs everything |
| `GameSettings` | All settings and buttons. Read them from `FGameSettings::Live`, and key hints from `Hint(EAct::...)` |
| `MenuScreens` | The menu widget: title, questions, sound and keys. `MenuPrep`, `MenuRaces`, `MenuSettings` and `MenuResults` hold the other pages |
| `MenuTest` + `Tools/Test-Menus.ps1` | Plays through the menus and takes pictures |
| `ProgressPage` | The F1 page for all of it |
| `Challenges` | Watches a round for the drivers' challenges and unlocks them. The words and numbers are in `data/drivers.csv` |
| `CarTrick` | The trick button: crowd surfing and the belly flop, and its F1 page. The driving stays as it is |
| `MenuDrivers`, `DriverPage` | A new driver's entrance and the notes while driving, and the F1 page |

- **A round from the menu** starts with `ARoundGame::UseSetup()`. Test rounds have no setup and no menu.
- **The race:** set `FMenuHooks::Race`. Then the map page and the end of a round offer it instead of "coming soon". When it's over, call `UProfile::FinishRace()` and `Menu()->Open(EMenu::Map)`.
- **Stars** are counted in `UProfile::StarsOn()` and open what `data/unlocks.csv` says. `ARoundGame::KeepGoing()` starts endless mode after a win.
- **A new car or map:** add its name in `UProfile::InGame()`. A driver is in as soon as the model is imported. Towers follow the `Ready` column of `towers.csv`.
- **A new setting:** a row in `GameSettings.cpp`, and what it does in `Apply()`.

## Water and birds

- **The sea needs nothing from the art except the ground.** When a level starts, `ASea` feels out the ground, piers and rocks. From that it knows the depth, the shoreline and how rivers run. A new map only needs `place_sea()` in `build_content.py`.
- **Make waves:** `ASea::Get(World)->Disturb(where, speed)` for anything moving through water, and `Splash(where, along, power, count)` for something falling in. `GroundAt` and `ShoreAt` tell you the depth and the distance to the shore.
- **The swell is only for the eye.** Driving uses the flat `water_level_m`.
- **Waterfalls and pools** are found in the art by their materials. The export replaces each painted waterfall with one clean sheet, and leaves out painted foam, sea sheets and birds.
- **Gulls** pick their own places to sit. `ABirds::Scare(where, reach)` sends them up, for example for an explosion. Any pawn that comes close does it too.
- **Plants** come from the `art/plants` folder: one mesh each with three lighter versions for the distance, all in one material that sways in one breeze. Trees stop the car with their trunk only. A map places them by name, like `Palm_00_LOD0`.
- **What stops the car** is written on the pieces of the map as `solid`, 1 or 0. Things lower than `lowest_obstacle_m` never do.
- **Looks:** `water`, `gulls`, `wind` and `plants` in `map_settings.json`, then `Import-Art.ps1 -Only look`.

## Still to add

- **Surfer roads:** the four road curves are exported to `Game/ArtCache/map/layout.json` under `markers` > `SurferPath_01` to `04`, but not placed in the level yet. Add them in `make_map()`, for example as spline actors.
- **Marker details:** properties such as a square's route, group and size are in the same file and aren't copied to the level yet.
- **The tank:** it is imported as two joined meshes for driving. The game version, with damage states and moving doors, should come from the `water-tank` folder in the `art` folder and replace those.
- **New art:** add a stage to `export_art.py` and `build_content.py`. Never import by hand, because `Content` is rebuilt and isn't in Git.

## Adding a tower with a character

1. Its numbers are in `data/tower_stats.csv` and `data/tower_upgrades.csv`, and how it behaves is in `sim/more-towers.mjs`.
2. Its art folder needs `parts.json` and `moves.json`. Add it to `when()` in `Tools/export_round.py`, to `TOWERS` in `Tools/build_round.py` and to the list in `Import-Art.ps1`.
3. Write a class like `FKickerAct`, and add its line in `FTowerAct::For()`.
4. Its line in `TowerLooks.inl` and `MenuPrep.cpp`, its pictures from `art/icons/source/towers.py`, its sounds in `SoundBoard.cpp`, and its page in `TowersPage.cpp`.
5. Try it with `-TowerTest=tiers -Tower=Name`. When it looks good, set `Ready` to `True`.

**Surfers can gather around anything.** `ACrowd::Attract()` takes a place, which may move, and how far it reaches, how many fit and how long they stay. It can tell you when somebody arrives and who is there at the end. `StopAttracting()` ends it.

## Adding a weapon

1. Its numbers go into `data/weapons.csv` and `data/weapon_levels.csv`.
2. Its model goes into the lists in `Tools/export_weapons.py` and `Tools/bake_props.py`, then run `Import-Weapons.ps1`. Its place on the car comes from `places.json` in the art.
3. In `ArsenalWeapons.cpp` write a `Fire`, a `Move` and a part of `DrawWeapons`. Hit surfers with `Strike`, so that every effect counts.
4. Add a line in `ArsenalPage.cpp` for the F1 menu, and its sounds in `SoundBoard.cpp`.
5. Film it with `-WeaponTest=NewWeapon5`. When it looks good, set `Ready` to `True` in the data, and chests will offer it.

## Rules that will save you time

- **Axes:** Blender (x, y, z) in metres becomes Unreal (x, −y, z) × 100. The car art faces +Y in Unreal and is turned −90° in `BuggyPawn`.
- **Threads:** `BuggySim` runs off the game thread. Only touch it while holding `Guard`, and only through `BuggyPawn`.
- **Crowds:** hundreds of surfers shouldn't be physics bodies or full characters. Move them in one system, draw them as instances, and test them against the car with simple distance checks. Ramming should take speed from the car through a new call in `BuggySim`.
- **Cost now:** the graphics card needs about 6 ms a frame at 1080p on the RTX 4060. The render thread, at about 8 ms, is the limit, so watch the number of separate objects.
- **Compile time:** `WipeoutBuggyPCH.h` holds the engine headers that nearly every file needs, so they are only read once. A normal change compiles in under a minute that way. If a new engine header is slow and several files need it, add it there. Never put one of our own headers in it, because every change to that one would compile everything again.
- **Memory:** this PC has 16 GB. Keep the compile jobs in `Build.ps1` low, and don't open the editor while another heavy job runs.
- **After any driving change:** run `Tools/Test-Drive.ps1` and compare. Every route should finish.
- **A constructor in C++ can't set a body's mass or centre of mass.** It works in the editor, but packaging then fails. Do it in `BeginPlay`.
- **Keep phones possible:** few buttons, crowd and effect counts as settings (`MaxPuffs` is one), and a HUD that scales.

## Cars

Every car drives with the same code. What makes them different is in two places:

- **`data/cars.csv` and `data/garage_stats.csv`:** speed, boost, health, ramming and everything the garage can upgrade.
- **`CarModels.cpp`:** the shape. Body, wheels, moving parts, seat, exhausts, size and weight, plus a short list called `Feel` for what upgrades never change, like how heavy the steering is.

**Switch the car:** `Buggy->DriveThis("MonsterTruck")`, with the name from cars.csv. It keeps the place and the speed. For garage levels, follow it with `Buggy->SetTuning([&](UBuggyTuning& T) { CarInfo.Drive(T); })`, where `CarInfo` comes from `FGameData::Get().Car(Name, Levels)`. `Buggy->Model()` tells you the size, for weapons and effects.

**Add a car:**

1. One line in `CARS` in `Tools/export_cars.py`: which meshes belong to it and which ones move.
2. The same car in `$cars` in `Tools/Import-Art.ps1`. Then run `.\Import-Art.ps1 -Only cars`.
3. A `Make...` function in `CarModels.cpp`. The export prints where every part sits at rest. Parts that already have code: axles, springs, shocks, forks, a swingarm, a floating weight, a jaw and exhaust lids. New kinds go into `ECarPart` and `ABuggyPawn::MoveParts`.
4. Its engine: a row in `art/sound/engines.csv` is enough.

The F1 menu and the photo tour find it by themselves.

**Look at it:** `-RoundTest=cars` takes pictures of every car from the side, in a turn, in the air and from the driver's seat. `-Vehicle=MonsterTruck` starts any test with that car.

