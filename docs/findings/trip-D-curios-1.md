# Road Trip Job D: New souvenirs, first half (`TripCurios.cpp`)

- **Branch:** `trip-jobs/D-curios-1`
- **Started from:** `origin/claude/project-thread-9mcjwf` at `b337c44d78a7ffbf3e025188c30377c3b8e29b76`
- **Files added/changed:**
  - `Game/Source/WipeoutBuggy/TripCurios.h` (new: F1 settings, test hooks, curio list)
  - `Game/Source/WipeoutBuggy/TripCurios.cpp` (filled in: 20 visible-moment souvenirs, `TripSave` persistence, HUD callouts, F1 page `"Road Trip curios"`)
  - `data/trip_cards.csv` (+20 `Souvenir` rows)
  - `data/trip_sets.csv` (all 20 added across the 8 existing sets, 2 to 3 per set)
  - `data/trip_goals.csv` (+20 challenges appended at the end, all `WasOpen=False`)
  - `harness/TripCuriosTests.cpp` (new: `FTripMore` test `"curios"`, run via `./build/play tripmore .. curios`)

## What there is now

20 new souvenirs that create visible, audible moments rather than plain stat percentages. Every one stacks with diminishing returns (`StackScale`), belongs to one of the 8 sets in `data/trip_sets.csv`, starts closed behind a challenge in `data/trip_goals.csv`, survives leaving and continuing a trip via `TripSave`, and can be tuned or triggered on the F1 page **Road Trip curios**.

| Card | Title | Set | Rarity | Moment | Existing FX and sound used | Challenge (`data/trip_goals.csv`) |
|---|---|---|---|---|---|---|
| `PicnicBox` | Picnic box | Water | 0 | Park beside a roadside sight to repair steadily | `Ring`, `Puff`, `RepairDone` | `CurioPicnicBox` (12 sights) |
| `DashCam` | Dashboard camera | Speed | 1 | Every 5 close shaves trigger a slow second and flash burst | `Burst`, `Trip.Moment.SlowLeft`, `DecoyFlash` | `CurioDashCam` (20 shaves in one trip) |
| `BowlingBall` | Bowling ball | Ram | 0 | Brake hard to roll 1 to 3 heavy bowling balls off the hood | `FTripPush::FRoll`, `Burst`, `StrikePin` | `CurioBowlingBall` (90 rams in one trip) |
| `LostSock` | Lost sock | Weird | 0 | 1 in 50 nearby surfers slips and slides away | `Crowd.KnockDown`, `Puff`, `Slide` | `CurioLostSock` (25 chests) |
| `BeachUmbrella` | Beach umbrella | Air | 0 | Jump landings pop a chilly gust that shoves and chills | `Stunts.Bang`, `Crowd.Chill`, `Splash(Water)`, `ParasolOpens` | `CurioBeachUmbrella` (20s air in one trip) |
| `RubberChicken` | Rubber chicken | Animals | 0 | Taking a hit honks and makes nearby surfers stop and laugh | `Ring`, `Burst`, `ESurferClip::Cheer`, `GooseHonk` | `CurioRubberChicken` (350 damage in one trip) |
| `ThermosFlask` | Hot thermos | Fire | 0 | Ending a drift spills a hot coffee puddle that burns | `FTripPush::FPool`, `Splash(Heat)`, `SaucerSpill` | `CurioThermosFlask` (25s drift in one trip) |
| `Kazoo` | Party kazoo | Party | 0 | Every 25 stars blast confetti ahead and make surfers dance | `Stunts.Bang`, `Confetti`, `PianoHighNote` | `CurioKazoo` (250 stars in one trip) |
| `BeachTowel` | Wet towel | Water | 0 | Ending a boost snaps soaking towel lanes to both sides | `Stunts.Lane`, `Band`, `Splash(Water)`, `PersonalWave` | `CurioBeachTowel` (150 boost rams) |
| `SpareBattery` | Car battery | Speed | 1 | Holding top speed arcs lightning to nearby surfers and refills boost | `Bolt`, `Car.AddBoost`, `Lightning` | `CurioSpareBattery` (45s top speed in one trip) |
| `PlasticFlamingo` | Lawn flamingo | Animals | 0 | Spinning a doughnut drops a pink pulling whirl in the middle | `FTripPush::FWhirl`, `Ring`, `BalloonPop` | `CurioPlasticFlamingo` (15 doughnuts) |
| `DiscoKeychain` | Disco keychain | Party | 1 | Every level up flashes a disco beam, makes surfers dance, and fires all weapons | `LightBeam`, `Confetti`, `Arms()->FireNow()`, `DiscoStart` | `CurioDiscoKeychain` (reach level 18) |
| `RustyAnchor` | Rusty anchor | Water | 1 | Landing a flip drops 1 to 3 heavy anchor splashes ahead | `FTripPush::FLater(bFalls)`, `CannonSplash` | `CurioRustyAnchor` (25 flips) |
| `CampfireMarshmallow` | Toasted marshmallow | Fire | 0 | Every 40 knockouts lob a blazing fireball down the road | `Throw(Heat)`, `FTripPush::FLater`, `FireStart` | `CurioMarshmallow` (800 knockouts in one trip) |
| `SqueakyHorn` | Clown horn | Ram | 1 | 8 quick rams release a honking shockwave and small repair | `Stunts.Bang`, `HealCar`, `VanHorn` | `CurioSqueakyHorn` (450 total rams) |
| `PaperAirplane` | Paper airplane | Air | 1 | Flying launches swooping paper darts at toughest surfers below | `Throw(Snow)`, `Stunts.Hit`, `BoardThrow` | `CurioPaperAirplane` (2.5s single jump) |
| `CrystalBall` | Crystal ball | Weird | 2 | Marks a glowing violet omen beam ahead; drive in for blast, boost, and stars | `Disc`, `LightBeam`, `Burst`, `DropXp`, `LootRare` | `CurioCrystalBall` (5 lands in one trip) |
| `Pinata` | Paper donkey | Party | 2 | Every boss or 150 knockouts bursts confetti and a star shower | `DropXp`, `Confetti`, `Burst`, `PinballBumper` | `CurioPinata` (12 bosses) |
| `MagnetBell` | Cowbell | Weird | 1 | Stopping briefly rings a bell to yank nearby stars in and clear your bumper | `FXpDrop` pull, `Stunts.Bang`, `OuchBell` | `CurioMagnetBell` (1500 total stars) |
| `NitroSticker` | Flame decal | Speed | 2 | Holding top speed for 4s ignites an afterburner trail and boosts fire rate | `Puff`, burn trail, `Stats("FireRate")`, `ParasolBlast` | `CurioNitroSticker` (300s total top speed) |

## How it plays

- **Driving decisions change:** `PicnicBox` makes roadside sights an active pit-stop heal; `BowlingBall` turns hard braking into an offensive bowling lane; `CrystalBall` puts a live beacon ahead on the road to steer into; `ThermosFlask`, `BeachTowel`, `PlasticFlamingo`, `BeachUmbrella`, and `RustyAnchor` turn drifts, boost releases, doughnuts, jumps, and flips into distinct visual payoffs; `DashCam` rewards threading crowds for a dramatic slow-motion camera flash; `LostSock` adds dry slapstick as random surfers near the buggy trip and slide out of the way.
- **No new art required:** Cards use the existing medallion + star fallback in `TripTiles.cpp` and `TripSigns.h`; every effect and sound cue comes from `AFxField`, `FTripPush`, and `SoundBoard.cpp`.
- **HUD and F1:** `FTripCurios::Paint` renders compact right-side callout pills above `TripLadders` (`Y = H - 376`) via `TripExtras::Paint` (no changes to `TripHud.cpp`). The F1 page **Road Trip curios** lets players scale strength (`0%` to `300%`), toggle HUD signs, give any single curio, give all 20 at once, and read live trigger counts.

### Screen previews (`tripscreens`)

Chest drop showing **Dashboard camera** and **Car battery** with `Lead foot` set tags:

![Chest drop with new souvenirs](trip-D-curios-1-chest.jpg)

Driving HUD showing the live **Dashboard camera! Slow second** pill on the right:

![Driving HUD callout pill](trip-D-curios-1-hud.jpg)

Challenges screen showing **Folded wings**, **Honk if you ram**, and **Missing pair** with live progress bars:

![Challenges page with new curio goals](trip-D-curios-1-goals.jpg)

## How it was proven

1. **Table and name checks:**
   - `python3 harness/trip_tables.py` -> `254 challenges ... 0 problems`
   - `python3 harness/names.py` -> no output (exit 0, no MSVC C4458/C4459 member or namespace shadowing)
2. **Harness build and full test suites:**
   - `make -C harness -j4 GAME=../Game/Source/WipeoutBuggy OUT=build` -> clean build under `-Werror=shadow ...`
   - `./build/play tripmore .. curios` -> `0 failed` (verifies all 20 in `trip_cards.csv`, `trip_sets.csv`, and locked behind `trip_goals.csv`; all 8 sets gain members; all 20 souvenirs fire in play; `PicnicBox` heals; `DashCam` slows time; `NitroSticker` boosts `FireRate` and scales sensibly when stacked; end-to-end `FTripSave::Keep` + `GoOnNext` + reopen preserves lasting state; `Leave` clears all state cleanly)
   - `./build/play tripkeys ..` -> `0 failed`
   - `./build/play foes ..` -> `0 failed`
   - `./build/play tripmore ..` -> `0 failed`
   - `./build/play tripfuzz .. --regress` -> `0 failed`
3. **Balance and trip runs:**
   - `[PENDING]` `python3 trip_count.py player 24 Medium route=WorldTour`
   - `[PENDING]` Paired Medium CoastRoad comparison (`player`, Medium, Buggy without shop, `Challenges=0`, same seeds before vs after)

## What stays unproven

- Visual timing and feel in the full Unreal Editor / packaged Windows build (only verified in the Linux harness + `tripscreens` renderer).
- Gamepad navigation on the F1 page inside Unreal (uses standard `FTunePageMaker` controls, same as `TripMetaPage.cpp`).
- Interaction with future Job E souvenirs and boss rules (`TripCurios2.cpp`), which live on a separate branch.

## Which three things I would throw out again

1. **Paper airplane (`PaperAirplane`):** Overlaps with `BeachUmbrella` and `RustyAnchor` on airborne/jump triggers, and small darts fired mid-jump are harder to read visually than a landing gust or falling anchor.
2. **Party kazoo (`Kazoo`):** Shares the same confetti-plus-dance visual beat as `DiscoKeychain`, `Pinata`, and the Party set bonus, and triggering every 25 stars fires passively while looting instead of rewarding a deliberate move.
3. **Cowbell (`MagnetBell`):** Stopping briefly to pull stars overlaps with both `PicnicBox` (stopping beside sights) and the existing `VacuumCleaner` (automatic XP pull every 25 seconds), making it redundant once a player finds `VacuumCleaner`.
