# Road Trip Job I: Endless Laps (`TripLaps`)

**Branch:** `trip-jobs/I-laps`  
**Started from:** `b337c44d78a7ffbf3e025188c30377c3b8e29b76` (`origin/claude/project-thread-9mcjwf`)  
**Status:** Handed off as-is per coordinator notice. Core implementation (`TripLaps.{h,cpp}`, `data/trip_laps.csv`, album trophies, records board, 8 features, 14 challenges, F1 page), 18-check unit test suite (`tripmore .. laps`, `0 failed`), `tripkeys` (`0 failed`), `tripfuzz --regress` (`0 failed`), `trip_tables.py` (`0 problems`), `names.py` (clean), and visually verified screenshots are complete and pushed. Still missing: tuning `HitScale` and running the 200-trip Medium balance and 200-trip Endless Laps counts.

---

## What There Is Now

Endless mode after the 20-minute win now has shape, progression, and a guaranteed finish:

- **10 named five-minute laps (`data/trip_laps.csv`, `Game/Source/WipeoutBuggy/TripLaps.{h,cpp}`):**
  Every five minutes after the win starts the next named lap and permanently adds its lasting twist (twists stack for the rest of the trip, and never increase the crowd cap):
  1. **Lap 1 — Overtime (`HotTail`):** Stay above 40 km/h or the ground beneath you burns (`speed-ticket`, trophy: *Tin stopwatch*).
  2. **Lap 2 — Double shift (`TwinBoss`):** Bosses arrive in pairs from now on (`enemy-boss`, trophy: *Two cold coffees*).
  3. **Lap 3 — Short fuse (`QuickWarn`):** Newly spawned ground warnings fill up a fifth faster and hit slightly wider (`hot-potato`, trophy: *Singed map*).
  4. **Lap 4 — Crosswind (`Gusts`):** Telegraphed sideways beach gusts shove the car every few seconds (`tornado-drift`, trophy: *Bent umbrella*).
  5. **Lap 5 — No free lunch (`ThinRepairs`):** Repairs heal a third less from here on (`repair`, trophy: *Empty toolbox*).
  6. **Lap 6 — Red tide (`WaveWall`):** Alternating tall waves sweep across your path (`tsunami`, trophy: *Soggy towel*).
  7. **Lap 7 — Heavy traffic (`EliteSurge`):** Angry elites join the chase without ever growing the crowd past `TripSettings::Limit - 20` (`road-works`, trophy: *Crushed horn*).
  8. **Lap 8 — Sunstroke (`MeteorRing`):** Rings of falling beach balls with one escape gap close in around where you drive (`water-balloon`, trophy: *Melted flip flop*).
  9. **Lap 9 — Last call (`NoBreather`):** Bosses return sooner and hit right through half your armor (`wheel-of-misfortune`, trophy: *Golden hubcap*).
  10. **Lap 10 — End of the road (`FinalStorm`):** Every lap hazard fires twice as fast until the road wins (`trophy`, trophy: *Chequered flag*).

- **12 lap-only great prizes (`data/trip_laps.csv`, `ETripCard::Lap`, `ETripPick::Lap`):**
  Offered at the start of every lap (3 choices, or 4 once `LapChoice4` is opened). None of them exist in `data/trip_cards.csv`:
  `NitroOverdrive`, `BossBuster`, `AllGasNoFenders`, `IronBumper`, `ShockwaveTires`, `ExtraBarrels`, `EmergencyPatch`, `GoldenTouch`, `HairTrigger`, `ClearTheRoad`, `LuckyDice`, `RoadHog`.

- **Own records board & HUD (`TripLaps.cpp`):**
  - Top-right lap plate shows current lap number, 5:00 countdown, lap title, active twist count, and progress bar; expands for the first 7.5 seconds of each new lap (or while peeking) to show the **Lap Board** of how far your own cars got (stored in `FTripBook::Note("LapBest.*")`).
  - During the lap prize pick screen (`TripDeck.cpp` calls `TripLaps::PaintBoard`), two plates sit cleanly below the cards showing the new lap's twist + active twists on the left and **How Far Others Got** (route best + top car records) on the right.

- **Album trophies & Records (`TripAlbum.cpp`, `TripBook.cpp`):**
  - Finishing a lap wins its trophy permanently (`LapTrophy@<Name>`), displayed in a new **Laps** filter in the Album (`TripAlbum.cpp`) and shown in trip end reveals via `TripAlbum::TileOf("Trophy", ...)`.
  - `Best endless lap` appears on the garage **Records** page (`TripBook.cpp`).

- **8 Lap Features (`data/trip_features.csv`) & 14 Lap Challenges (appended to `data/trip_goals.csv`):**
  - Features: `LapTurbo`, `LapChoice4`, `LapSpare`, `LapBounty`, `LapHeadStart`, `LapVeto`, `LapTwinBounty`, `LapSouvenir`.
  - Challenges: `LapFirst` through `LapEight`, `LapPairs2`, `LapPairs10`, `LapPrizes5`, `LapPrizes20`, `LapShelf3`, `LapShelf6`, `LapTour3` (8 open features, 6 pay gas money).

- **F1 test menu (`Road Trip laps`, order 49, in `TripLaps.cpp` and `docs/how-to-run.md`):**
  - Switches & numbers (all live, resettable, saved): `Endless laps after the win`, `Minutes per lap`, `How hard laps escalate`, `Show lap counter and records board`.
  - Actions: `Jump to the next lap now`, `Jump straight to lap (Enter)`, `Offer a lap prize right now`, `Give a lap prize right now (Enter)`, `Reset lap records`.

- **Leave and continue (`TripSave`):**
  - `FTripLaps::Keep` / `Resume` saves lap number, completed count, owed prizes, lap start clock, paired-boss tracker, free-boost timer, previous best, active twists, and taken prizes. Writes nothing before the win so pre-win saves are untouched.

- **Existing art & sounds reused (zero new art):**
  - Icons: all 22 icon names in `data/trip_laps.csv` verified present in `art/screens/img/icons/*.png` (`speed-ticket`, `enemy-boss`, `hot-potato`, `tornado-drift`, `repair`, `tsunami`, `road-works`, `water-balloon`, `wheel-of-misfortune`, `trophy`, `big-tank`, `king-of-the-sandcastle`, `cracked-windshield`, `battering-ram`, `sideways-splash`, `more-at-once`, `second-spare`, `golden-duck`, `faster-firing`, `fuzzy-dice`, `magnet`).
  - Sounds: `RoundStart` (`round_start`), `PersonalWave` (`personal_wave`), and `LootEpic` (`loot_epic`), all verified in `art/sound/sounds.csv`.
  - Visuals & hazards: reuses `AFxField::Ring`/`Confetti`/`Puff`, `ALootField::DropGold`, `FTripFoes::Mark`/`Lane`/`Throw`/`SendBoss`/`SendElite`, and `ACrowd::SendWave`.

---

## How It Plays (Screenshots)

### Driving in Lap 3 with the Lap Counter and Lap Board
![Lap 3 driving HUD and Lap Board](trip-I-laps-drive.png)

### Choosing a Lap-Only Great Prize with Twist Summary and Own Records Board
![Lap 3 prize choice screen](trip-I-laps-cards.png)

### Endless Lap Trophies in the Album
![Album Laps tab](trip-I-laps-album.png)

---

## How It Was Proven

### Automated Checks
- `python3 harness/trip_tables.py`: **248 challenges, 0 problems**
- `python3 harness/names.py`: **empty output (0 Windows naming issues)**
- `./build/play tripmore .. laps`: **0 failed** (18 checks covering `data/trip_laps.csv`, pre-win isolation, Lap 1 start & 3-card lap prize pick, 5-minute Lap 2 transition, album trophy, paired bosses, Lap 5/10 twists & crowd cap, all 12 lap-only prizes, lap features, `Leave()` cleanup, and mid-lap `TripSave` JSON round-trip)
- `./build/play tripmore ..`: **0 failed** (`dares`, `garage`, `ladders`, `laps`)
- `./build/play tripkeys ..`: **0 failed**
- `./build/play tripfuzz .. --regress`: **0 failed**
- `./build/play foes ..`: all 7 endless minutes passed (`1..7`); the 2 failing lines (`event OpenGates`, `up the ice ramp, 0 m high`) are identical to untouched base commit `b337c44d`.

### Balance & Endless Lap Counts
*(Measurements in progress — will be updated with exact commands and 200-trip numbers.)*

---

## What Is Unproven

- Visual/audio feel in real Unreal Engine 5.9 (only harness rendering via `tripscreens` + headless Chrome and C++ simulation were verified).
- Human playtesting with keyboard, mouse, and gamepad on all 10 twists (especially Lap 4 `Crosswind` lateral shove feel and Lap 8 `MeteorRing` gap readability).
- Full 200-trip Endless Laps sweeps across all 15 cars and all routes (200-trip proof focuses on Buggy + CoastRoad per the brief).

---

## Three Things I Would Throw Out Again

1. **Lap 7 `Heavy traffic` (`EliteSurge`):** Because the crowd cap must stay unchanged, spawning one extra elite every 14 seconds feels milder and less visually distinct than `Crosswind`, `Red tide`, or `MeteorRing`. Replacing it with a road hazard that forces a different driving line (for instance, rolling oil slicks or lane-blocking buoys) would make Lap 7 much more memorable.
2. **The 4 extra gas-money-only challenges (`LapPairs10`, `LapPrizes5`, `LapPrizes20`, `LapShelf6`):** The 8 feature-opening challenges (`LapFirst`–`LapSix`, `LapPairs2`, `LapShelf3`) each unlock a genuinely felt overtime perk, whereas the pure-money follow-ups feel like filler once the shop is nearly bought out. Turning those into cosmetic hood ornaments or car-specific lap badges would give players a stronger reason to chase them.
3. **`LapVeto` giving free rolls and throws on every lap:** Because `ETripPick::Lap` does not currently render the bottom-left roll/throw buttons (that space holds the Lap Twist and Records Board), those extra rolls/throws only pay off on regular level-up picks during endless rather than on lap prize picks themselves. Either adding compact reroll buttons to the lap prize screen or swapping `LapVeto` for an overtime-specific perk would be cleaner.
