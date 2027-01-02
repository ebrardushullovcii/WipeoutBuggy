# Road Trip Job H: Secrets (`TripSecrets.cpp`)

- **Branch:** `trip-jobs/H-secrets`
- **Base commit:** `ec5d1c5fea045da8b843899ac1ecee624b446625` (`origin/claude/project-thread-9mcjwf`)
- **Files added or filled in:**
  - `Game/Source/WipeoutBuggy/TripSecrets.h` (new helper header for F1/tests)
  - `Game/Source/WipeoutBuggy/TripSecrets.cpp` (previously empty stub, now full `FTripSecrets`, `FSecretsPage`, and F1 page maker `Road Trip secrets`)
  - `data/trip_secrets.csv` (new table of all 8 land secrets and progressive 0/1/2/3 hints)
  - `data/trip_cards.csv` (appended 8 secret reward cards: 5 souvenirs and 3 rules, all gated behind `WasOpen=False` challenges)
  - `data/trip_goals.csv` (appended 12 secret challenges at the end of the table: 8 per-land hidden challenges + 4 milestone challenges)
  - `harness/TripSecretsTests.cpp` (new test suite, auto-registered via `FTripMore` as `play tripmore <repo> secrets`)
  - `docs/findings/trip-H-secrets.png` (rendered screenshot of the garage Secrets page)
- **Hands-off files touched:** None. `TripExtras` already routes `Start`, `Step`, `BossDown`, `End`, `Leave`, `Stats`, `Allows`, `Keep`, `Resume`, `Paint` (`TripHud.cpp:241`), and `Page(ETripShelf::Secrets)` (`TripScreens.cpp:98`) to `TheTripSecrets()`.

## What there is now

Every one of Road Trip's eight lands now hides one multi-step secret built around existing landmarks from `data/trip_places.csv` and `data/trip_scenery.csv`, existing sounds, and existing screen icons. No new art, models, currencies, or driving changes were added.

| Land | Secret | Existing place / sight used (and model) | Steps with the car | Sound cue | Reward opened for good |
|---|---|---|---|---|---|
| Sunburn Beach (`Coast`) | **Three Buoys** | `BoatPark` (`Rowing_boat_0`) / `Lighthouse` (`Map/Sunbreak_Light`) | Three blinking buoys ring the boats. Drive through 1, 2, 3 in order within 45 s (wrong buoy resets order) | `Trick`, `Denied` | Souvenir **Buoy bell** (`BuoyBell`): boost fills 10% faster, ramming hits 15% harder, plus a brass shockwave ring on boost start |
| Cheddar Moon (`Moon`) | **Lost Goose** | `LandingPad` (`Wayfinder_landing_pad`) / `CheesePeak` (`Cheese_peak_3`) | Find the honking golden goose 115 m from the pad, slow down beside it for 1 s so it follows, and escort it steadily onto the pad | `GooseHonk` | Souvenir **Moon cheese** (`MoonCheese`): 30% more air damage and 10% more luck |
| Redwater Canyon (`Redwater`) | **Dry Harbour** | `DryDock` (`Fishing_boat_Hope`) / `WhaleBones` (`Whale_skeleton`) | Drift inside the glowing 26 m ring around the stranded boat for 10 s total | `PersonalWave`, `Slide` | Souvenir **Canyon compass** (`CanyonCompass`): 6% faster car and 8% wider weapons |
| The Spillway (`Dam`) | **Ducks in a Row** | `Ducks` (`Drum_sign_ducks_only`) / `LakeGauge` (`Lake_Gauge+Lake_Gauge_Duck^17`) | Hit duck 1 to refill boost and start the run, then boost through ducks 2, 3, and 4 down the channel in order within 60 s | `DuckHop`, `Denied` | Rule **Sluice rush** (`SluiceRush`): weapons fire 35% faster and boost fills 25% faster, hits hurt 15% more |
| All Aboard (`Ship`) | **Captain's Rounds** | `Buffet` (`Drum_Buffet`) / `Funnel` (`Funnel_and_cap`) | Stop at the buffet station for 1.5 s, reverse into the lifeboat bay, then boost through the bridge ring | `GlareHorn`, `Trick` | Look **DeckCaptain** (golden wake rings while cruising; toggleable on the Secrets page) |
| Popcorn County (`Corn`) | **Crop Circle** | `ButterTarget` (`Butter_target`) / `Ufo` (`UFO+UFO_light`) | Orbit two full laps inside the glowing green ring without leaving it | `TsunamiCheer`, `Trick` | Souvenir **Butter charm** (`ButterCharm`): 10% more XP and 15% more gas money |
| Last Call (`Airport`) | **Last Free Space** | `Gate` (`Seat_row_float`) / `ControlTower` (`Control_tower`) | Pull into the blinking green bay, stop dead for 3 full seconds, then drive through the lit ticket gate within 25 s | `Arrive`, `Trick` | Look **RunwayLights** (amber landing lights at top speed or in the air; toggleable on the Secrets page) |
| Powder Pass (`Ski`) | **Alpine Run** | `Hockey` (`Hockey_goal`) / `Snowman` (`Snowman_body+...`) | Weave through three blue slalom gates in order, then boost or jump through the finish ring within 50 s | `KickerScore`, `Denied` | Rule **Black diamond** (`BlackDiamond`): 60% harder hits at top speed and 10% faster car with 15% less health |

Four milestone challenges in `data/trip_goals.csv` reward total secrets solved across lands:
- 2 lands (`SecretsTwo`): Souvenir **Folded map** (`SecretMap`: 8% more luck, 2 m wider star pickup)
- 4 lands (`SecretsFour`): Look **BrassCompass** (golden compass beam pointing toward unsolved land secrets)
- 6 lands (`SecretsSix`): Rule **Tourist trap** (`TouristTrap`: 25% more gas money and 15% more luck with 25% bigger crowds)
- All 8 lands (`SecretsAll`): Look **GrandExplorer** (golden ground glow while driving)

### Garage Secrets page, HUD, save/continue, and F1 menu

- **Garage Secrets page (`Collect -> Secrets`):** 4x2 grid of all 8 lands using existing icons (`tower-lighthouse`, `enemy-boss-big-brenda`, `tornado-drift`, `rubber-duck-army`, `driver-captain-crumbs`, `ufo`, `car-lost-luggage`, `car-snow-cat`), filters (`All`, `Still hidden`, `Found`), 3-step hint pips, and full mouse/keyboard/gamepad navigation via `FTripTilePage`. Hints grow clearer with each visit to a land (0 = unvisited gossip, 1 = odd landmark, 2 = what to do with the car, 3 = plain instructions). Once a Look secret is found, the tile toggles `Wear look` / `Take off`.
- **In-trip HUD:** `FTripSecrets::Paint` shows a compact status plate near the bottom center only while the car is within 65 m of the secret or mid-sequence (`Buoy 2 of 3`, `Lead goose to pad`, `Reverse into bay`, etc.).
- **Save and continue:** `FTripSecrets::Keep` and `Resume` persist the active zone, anchor, points, step index, progress meter, timer, and solved flag through `FTripSave`, so leaving a trip mid-secret resumes right where you stopped.
- **F1 menu (`Road Trip secrets`):** Enabled by default (`TripSecretsOn = 1`), with live distance slider (`TripSecretGuide`, default 220 m), live teleport (`Drive to this land's secret`), instant solve (`Finish this land's secret now`), visit increment (`Add one visit to every land`), and full reset (`Forget all secrets and hints`).

![Secrets page in the garage](trip-H-secrets.png)

## How it plays

On a fresh trip nothing pushes you toward a secret. Each land's clue stays vague until you have visited it a couple of times, and the markers only appear once you drive within 220 m of the landmark. Solving one asks for real driving choices (stopping dead in an airport bay while surfers close in, reversing into a deck station, weaving a slalom, holding a slow escort pace for a stubborn goose, or chaining boost down four spillway ducks) and rewards you immediately with confetti, full boost, a golden chest, a celebratory sound cue, and permanent progression in `FTripBook`.

## How it was proven

- `python3 harness/trip_tables.py`: `225 challenges: 69 Card, 29 Skill, 29 Skill3, 28 Ware, 26 Target, 14 Driver, 14 Car, 8 Local, 4 Look, 3 Money, 1 Feature` / `0 problems`.
- `python3 harness/names.py`: empty output (0 Windows path or casing issues).
- `./harness/build/play tripkeys .`: `0 failed` (starting pool unchanged at `9 9 4 8 3`, old hand `23 18 8 20 3`).
- `./harness/build/play foes .`: `0 failed`.
- `./harness/build/play tripfuzz . --regress`: `0 failed`.
- `./harness/build/play tripmore . secrets`: `0 failed` (23 of 23 checks passed):
  - All 8 lands place a valid secret cleanly on 12 different seeds (`96/96`).
  - Progressive hints grow clearer on visits `0, 1, 2, 3`.
  - Wrong Coast buoy order resets progress to step 0.
  - All 8 land secrets solved by real driving inside the 30 to 120 s target: Coast `67 s`, Moon `46 s`, Redwater `30 s`, Dam `62 s`, Ship `76 s`, Corn `48 s`, Airport `35 s`, Ski `41 s` (`8/8`).
  - Secret souvenirs (`BuoyBell`, `MoonCheese`, `CanyonCompass`, `ButterCharm`, `SecretMap`), rules (`SluiceRush`, `BlackDiamond`, `TouristTrap`), and looks open properly in `FTripBook`.
  - Garage Secrets page lists all 8 lands, filters (`All` / `Still hidden` / `Found`) work, `DeckCaptain` look toggles on and off, and keyboard navigation + `Escape` closing work cleanly.
  - Mid-secret progress (Coast after buoy 1) survives `FTripSave::Keep` and resuming a trip, then completes cleanly on buoys 2 and 3.
  - Clueless robot (`FTripBot`, `player`) finds `0/20` secrets across 20 trips (< 1 in 10).
- Rendered Secrets garage page inspected via `./harness/build/play tripscreens . /tmp/trip_screens` + headless Chrome (see screenshot above).
- Balance check (`trip_count.py`, `player` on Medium): running next and appended in the follow-up commit.

## Optional note for hands-off files

- `Game/Source/WipeoutBuggy/TripAlbum.cpp:173`: `TripAlbum::TileOf` currently has no dedicated `if (Kind == "Look")` branch, so Look rewards opened by challenges fall through to their title without a custom description line on the end-of-trip reveal card. Adding one line before line 173 (`if (Kind == "Look") { T.Icon = TEXT("star3d"); T.What = TEXT("A special look for your car. Toggle it on the Secrets page"); T.Color = Sign::Hex(0xD4A024); return T; }`) would polish the reveal card without changing any behavior.

## What stays unproven

- Visual readability of the world beams/discs and look effects inside real Unreal rendering (the harness runs all gameplay, physics, Slate painting, and `FTripSave` on its headless stand-in engine, and the Secrets garage page was verified via `play tripscreens` + headless Chrome).
- Real audio playback of the 11 verified cue names in Unreal.
- Interaction with other Third List pieces once merged, beyond the existing `tripmore`, `tripkeys`, `foes`, and `tripfuzz --regress` suites.

## Which three things I would throw out again

1. **The `GrandExplorer` golden ground glow look.** A plain golden disc pulsing under the car while moving is the weakest of the four looks and mostly visual noise next to real weapon rings; a distinctive horn sound or hood prop once art is ready would feel far more earned.
2. **The `TouristTrap` milestone rule (+25% money, +15% luck, +25% crowd).** While it works and plays cleanly, it is closer to a stat slider than a dramatic rule change like `SluiceRush` or `BlackDiamond`. Replacing it with a rule that makes every land's secret respawn as a repeatable bonus chest shrine would tie back into the Secrets loop much better.
3. **The fixed-time timer reset on `ShipDeck` steps 1 and 2.** Having to stop at the buffet, reverse into the bay, and boost through the bridge is already fun and tricky under crowd pressure; resetting the whole sequence after 45 s if a boss interrupts you between stations can feel punishing rather than playful.
