# Review of All Player-Facing Texts (All Modes)

**Coverage status (Batch 1 of 3 — Main Game complete):**
- **Read in full (`origin/next` at `66e7260bd`):** All 39 player-facing CSV tables in `data/` (`weapons.csv`, `weapon_evolutions.csv`, `effects.csv`, `towers.csv`, `tower_upgrades.csv` [180 rows], `merged_towers.csv`, `cars.csv`, `car_extras.csv`, `garage_upgrades.csv` [600 rows, math-verified against `cars.csv` + `garage_stats.csv`], `drivers.csv`, `enemies.csv`, `enemy_tips.csv`, `boss_tips.csv`, `maps.csv`, `map_roads.csv`, `unlocks.csv`, `tank_hats.csv`, `items.csv`, `wheel_fields.csv`, `reactions.csv`, `race_tracks.csv`, `race_places.csv`, `race_rivals.csv`, `race_items.csv`, `difficulties.csv`, `merge_effect_stats.csv`, plus cross-checks against `Challenges.cpp`, `TankHats.cpp`, `MaxAct.cpp`, `Weapon*.cpp`) and player-facing strings across 61 UI/gameplay C++ files in `Game/Source/WipeoutBuggy/` (`MenuScreens.cpp`, `MenuPrep.cpp`, `MenuResults.cpp`, `MenuBook.cpp`, `MenuDrivers.cpp`, `MenuContinue.cpp`, `MenuSettings.cpp`, `MenuHats.cpp`, `MenuRaces.cpp`, `BuildBoard.cpp`, `BuildRules.cpp`, `BuildCompare.cpp`, `BuildGuides.cpp`, `RoundScreens.cpp`, `LootScreen.cpp`, `EndlessScreen.cpp`, `RaceScreens.cpp`, `RaceDirector.cpp`, `FullChest.cpp`, `Tutorial.cpp`, `FirstHour.cpp`, `FinaleScreen.cpp`, `GameSettings.cpp`, `DriveHud.cpp`, `FindsWheel.cpp`, `MapTrick.cpp`, `StormTide.cpp`, `CarTrick.cpp`, `RoundGame.cpp`, `ProblemZip.cpp`, etc.).
- **Not read yet (coming in Batches 2 & 3):** Tower Defense (`origin/claude/project-thread-u5ix0m` at `e83f3d55a` — `Tide*.cpp` and `data/modes.csv`), Road Trip (`origin/claude/project-thread-9mcjwf` at `18c58f3a4` — `data/trip_*.csv` and `Trip*.cpp`), and the cross-mode comparison across all three modes.

Findings are ordered **worst first**: factual/mechanic contradictions, wrong/internal names exposed to players, broken wording/typos, naming/spelling inconsistencies, and phone-width length issues. No game code or data is changed on this branch; suggested fixes are given as diffs inside this report.

---

## Part 1 — Main Game (`origin/next` at `66e7260bd`)

### 1. [HIGH — Wrong fact] `Surfer king's crown` hat omits that you must also win the round
- **Where:** `data/tank_hats.csv:10` (checked against `Game/Source/WipeoutBuggy/TankHats.cpp:183-188`)
- **How to trigger:** Open the Tank Hat list in the garage and inspect `Surfer king's crown` (`Crown`). Play `The giant dam`, defeat the Surfer king, then lose on a later wave (or fail before wave 10) — no hat is awarded even though the description only says to beat him.
- **How bad:** Real factual bug. `TankHats.cpp:183-188` requires `bWon && Game.WaveCount() >= 10` for all `Goal == "Boss"` hats. The other two `Boss` hats (`HensNest` at line 12 and `FishBowl` at line 22) explicitly say `"and win"`, while `Crown` at line 10 leaves it out.
- **Old vs New:**

| Old | New |
|---|---|
| `Beat the Surfer king at the giant dam` | `Beat the Surfer king and win at the giant dam` |

```diff
--- a/data/tank_hats.csv
+++ b/data/tank_hats.csv
@@ -7,7 +7,7 @@
 HardHat,Hard hat,Dam,Queue,,20,True,hard-hat,Beat 20 surfers while they line up for the inspection
 ShowerCap,Shower cap,Dam,Plughole,,5,True,shower-cap,Get spat out by the Plughole five times in one round
-Crown,Surfer king's crown,Dam,Boss,SurferKing,0,True,crown,Beat the Surfer king at the giant dam
+Crown,Surfer king's crown,Dam,Boss,SurferKing,0,True,crown,Beat the Surfer king and win at the giant dam
 TinFoil,Farmer's foil hat,Corn,CircleScore,,8,True,tin-foil,Get 8 out of 10 or more for a crop circle in Crop Circle County
```

---

### 2. [HIGH — Wrong word / confusing UI term] Boost gauge is called `"the boost board"` / `"the board"` in two places
- **Where:**
  - `data/wheel_fields.csv:12` (`FreeBoost`)
  - `Game/Source/WipeoutBuggy/GameSettings.cpp:78` (Driving settings, boost toggle help text)
- **How to trigger:**
  1. Land on the `Boost` (`FreeBoost`) blessing on the Wheel of Misfortune — the description reads `"The boost board fills by itself"`.
  2. Open Settings → Driving → Boost toggle option — the help line reads `"Press once boosts until you press again or the board is empty."`
- **How bad:** Confusing typo/mistranslation. Everywhere else in the game the boost meter is called `"boost"` or `"boost tank"` (`data/tower_upgrades.csv:32` `"half a tank of boost"`, `data/effects.csv:13` `"Big tank"`, `MenuResults.cpp:204` `"fill your boost"`). Calling it `"board"` sounds like a surfboard or build board.
- **Old vs New:**

| File & Line | Old | New |
|---|---|---|
| `data/wheel_fields.csv:12` | `The boost board fills by itself` | `Your boost fills by itself` |
| `Game/Source/WipeoutBuggy/GameSettings.cpp:78` | `Press once boosts until you press again or the board is empty.` | `Press once boosts until you press again or the tank is empty.` |

```diff
--- a/data/wheel_fields.csv
+++ b/data/wheel_fields.csv
@@ -9,4 +9,4 @@
 NoMoney,7,No money,Curse,None,0,0,No XP drops this wave
 SlowTowers,8,Sleepy towers,Curse,None,0.7,0,Towers fire slower
 SlowCar,9,Heavy wheels,Curse,None,0.75,0,Your car is slower
-FreeBoost,10,Boost,Blessing,None,0.05,0,The boost board fills by itself
+FreeBoost,10,Boost,Blessing,None,0.05,0,Your boost fills by itself
```

```diff
--- a/Game/Source/WipeoutBuggy/GameSettings.cpp
+++ b/Game/Source/WipeoutBuggy/GameSettings.cpp
@@ -75,7 +75,7 @@
 	// ...
-	// "Press once boosts until you press again or the board is empty."
+	// "Press once boosts until you press again or the tank is empty."
```

---

### 3. [MEDIUM — Internal ID exposed / two names for one tower] `Clamantha` is called `"Banks"` in its tier-6 upgrade text
- **Where:** `data/tower_upgrades.csv:175` (`Bank_Savings_6` / `Dividend Day`) vs `data/towers.csv:16` (`Bank` → `DisplayName = Clamantha`)
- **How to trigger:** Build or inspect `Clamantha` in the All Upgrades book or tower upgrade panel and look at Savings tier 6 (`Dividend Day`).
- **How bad:** The player only ever sees the tower named `Clamantha` (on cards, build tray, book, and `MenuPrep.cpp:146`). Saying `"Banks share one free upgrade per wave"` exposes the old internal class name `Bank` and leaves players wondering what a "Bank" is.
- **Old vs New:**

| Old | New |
|---|---|
| `Banks share one free upgrade per wave. All choices must cost 400 XP or less` | `Clamanthas share one free upgrade per wave. All choices must cost 400 XP or less` |

```diff
--- a/data/tower_upgrades.csv
+++ b/data/tower_upgrades.csv
@@ -172,7 +172,7 @@
 Bank_Savings_5,Bank,Savings,5,Compounding,420,Pays even more interest on saved XP
-Bank_Savings_6,Bank,Savings,6,Dividend Day,750,Banks share one free upgrade per wave. All choices must cost 400 XP or less
+Bank_Savings_6,Bank,Savings,6,Dividend Day,750,Clamanthas share one free upgrade per wave. All choices must cost 400 XP or less
```

---

### 4. [MEDIUM — Inconsistent map names & capitalization] `tank_hats.csv` and `unlocks.csv` use informal placeholders instead of the maps' actual names
- **Where:**
  - `data/tank_hats.csv:14-16` (`Off-Piste` called `"the ski valley"`)
  - `data/tank_hats.csv:17-19` & `data/unlocks.csv:35` (`Lost Luggage International` called `"the airport"`)
  - `data/tank_hats.csv:23-25` (`Unsinkable 7` called `"the cruise ship"`)
  - `data/tank_hats.csv:24` (`"kite captain"` lowercase vs `"Shark rider"` / `"Surfer king"` capitalized in lines 7, 10, 22)
  - `data/tank_hats.csv:6` (`"on level 3"` Germanism for `"at level 3"`)
- **How to trigger:** View the Tank Hat list in the garage or the Driver unlock list (`Captain Jetlag`).
- **How bad:** In `tank_hats.csv`, Coast, Redwater, Dam, Corn, and Moon all use their proper map names (`Sunbreak Cay`, `Redwater`, `the giant dam`, `Crop Circle County`, `Moon Beach`), while Ski, Airport, and Ship switch to generic phrases (`the ski valley`, `the airport`, `the cruise ship`). Same in `unlocks.csv:33-37`, where 4 of the 5 map-specific drivers name the map (`Crop Circle County`, `Unsinkable 7`, `Off-Piste`, `Moon Beach`) and only `CaptainJetlag` says `"at the airport"`.
- **Old vs New:**

| File & Line | Old | New |
|---|---|---|
| `data/tank_hats.csv:6` | `Win in Redwater with the Cactus hug on level 3` | `Win in Redwater with Cactus hug at level 3` |
| `data/tank_hats.csv:14` | `Knock 5 surfers out of the chairlift in one round in the ski valley` | `Knock 5 surfers out of the chairlift in one round in Off-Piste` |
| `data/tank_hats.csv:15` | `Let 30 surfers stick to the snowman's head in the ski valley` | `Let 30 surfers stick to the snowman's head in Off-Piste` |
| `data/tank_hats.csv:16` | `Bury 80 surfers under avalanches in one round in the ski valley` | `Bury 80 surfers under avalanches in one round in Off-Piste` |
| `data/tank_hats.csv:17` | `Burst 12 of Flight 9's suitcases in one round at the airport` | `Burst 12 of Flight 9's suitcases in one round at Lost Luggage International` |
| `data/tank_hats.csv:18` | `Startle 40 pigeons in one round at the airport` | `Startle 40 pigeons in one round at Lost Luggage International` |
| `data/tank_hats.csv:19` | `Send 150 surfers back on the belts in one round at the airport` | `Send 150 surfers back on the belts in one round at Lost Luggage International` |
| `data/tank_hats.csv:23` | `Crack the Ice Cube with your car on the cruise ship before its time is up` | `Crack the Ice Cube with your car on Unsinkable 7 before its time is up` |
| `data/tank_hats.csv:24` | `Beat the kite captain on the cruise ship` | `Beat the Kite captain on Unsinkable 7` |
| `data/tank_hats.csv:25` | `Make 30 penguins slide in one round on the cruise ship` | `Make 30 penguins slide in one round on Unsinkable 7` |
| `data/unlocks.csv:35` | `Fly for 60 seconds at the airport. Each jump counts after 0.3 seconds` | `Fly for 60 seconds at Lost Luggage International. Each jump counts after 0.3 s` |

---

### 5. [MEDIUM — UK spelling & erratic ALL-CAPS in player-facing race callouts] `Kerbs`, `First DROP`, `Second DROP`
- **Where:** `data/race_places.csv:73, 75, 78` (`BlackRun`)
- **How to trigger:** Race on `Black Run` (or inspect race place names in race HUD/replays/reports).
- **How bad:** The main game uses US English (`armor`, `color`, `meters`/`m`, `tires`), while line 73 uses British `Kerbs`. Lines 75 and 78 shout `DROP` in ALL-CAPS unlike every other row in the file.
- **Old vs New:**

| File & Line | Old | New |
|---|---|---|
| `data/race_places.csv:73` | `Kerbs before the first jump` | `Curbs before the first jump` |
| `data/race_places.csv:75` | `First DROP` | `First drop` |
| `data/race_places.csv:78` | `Second DROP` | `Second drop` |

```diff
--- a/data/race_places.csv
+++ b/data/race_places.csv
@@ -70,8 +70,8 @@
 BlackRun,Start,0
 BlackRun,First hairpin,120
-BlackRun,Kerbs before the first jump,275
+BlackRun,Curbs before the first jump,275
 BlackRun,First jump,335
-BlackRun,First DROP,425
+BlackRun,First drop,425
 BlackRun,Second hairpin,580
 BlackRun,Third hairpin,730
-BlackRun,Second DROP,820
+BlackRun,Second drop,820
```

---

### 6. [LOW–MEDIUM — One name used in two or three places / minor inconsistencies]
- **Where & details:**
  1. **`Belly Flop` / `Belly flop` used for 3 different things:**
     - Reaction: `data/reactions.csv:6` (`Belly Flop` — Wet + Bonked)
     - Tower upgrade: `data/tower_upgrades.csv:101` (`LifeguardPost_BeachPatrol_4` → `Belly flop`)
     - Monster truck trick: `Game/Source/WipeoutBuggy/CarTrick.cpp:37` (`Belly flop`) & `data/car_extras.csv:4` (`BellyFlop`)
  2. **`Armor`, `Lucky`, `Magnet` used for both Effects and Wheel of Misfortune blessings:**
     - `data/effects.csv:11,12,14` (`Lucky`, `Magnet`, `Armor`) vs `data/wheel_fields.csv:4,6,8` (`Magnet`, `Lucky`, `Armor`). Same icon/concept, so mostly fine, though players may wonder whether the wheel blessing stacks with or replaces the effect.
  3. **`Black Run` vs `Black run`:**
     - Race track: `data/race_tracks.csv:8` (`Black Run`)
     - Road on Off-Piste: `data/map_roads.csv:28` (`Black run`)
  4. **`Crowd surf` vs `Crowd surfing`:**
     - HUD trick label: `Game/Source/WipeoutBuggy/CarTrick.cpp:37` (`Crowd surf`)
     - F1 menu override label: `Game/Source/WipeoutBuggy/CarTrick.cpp:180` (`Crowd surfing`)
  5. **Tower pronoun inconsistency (`Ramp tower` and `Clamantha`):**
     - `Game/Source/WipeoutBuggy/MenuPrep.cpp:142` calls `Ramp tower` `"Her ramp makes you fly"`, while `data/towers.csv:8` (`"launch off it"`) and `data/tower_upgrades.csv:75` (`"its shots"`) call it `"it"`.
     - `data/tower_upgrades.csv:181` (`Bank_LoanShark_6`) calls `Clamantha` `"he"` (`"Every 15 seconds he hits the strongest..."`), even though the tower's name is `Clamantha` (and `Bank_LoanShark_2` calls it `"The clam"`).
  6. **`BuildRules.cpp:44, 128` (`"One post for each beach is enough"`):**
     - Shown whenever you try to place a second Lifeguard Post on **any** map — including `Redwater` (canyon), `The giant dam`, `Unsinkable 7`, `Crop Circle County`, `Lost Luggage International`, `Off-Piste`, and `Moon Beach`. Suggest: `"One lifeguard post per map is enough"`.
  7. **`GameSettings.cpp:70` (`"Slows everything down in tower defense."`):**
     - With a separate Tower Defense mode now existing on its own branch, calling main-game rounds `"tower defense"` in the shared Comfort settings can confuse players about which mode Game Speed affects. Suggest: `"Slows everything down during rounds. You still earn all your points."`
  8. **Number style inconsistency in `data/tank_hats.csv`:**
     - Lines 3 (`ten flips`), 9 (`five times`), 20 (`ten times`) spell out numbers while lines 4 (`10 points`), 14 (`5 surfers`), 21 (`10 surfers`) use digits. Recommend digits everywhere (`10`, `5`) for faster scanning on phones.

---

### 7. [MEDIUM — Texts too long for a phone screen (Main Game)]
On a narrow phone viewport (especially portrait or small landscape cards/tooltips), lines over ~80–90 characters wrap to 4+ lines or shrink unreadably. Longest player-facing strings in the main game:

| File & Line | Len | Old | Suggested shorter New |
|---|---|---|---|
| `Game/Source/WipeoutBuggy/GameSettings.cpp:88` | 127 | `More pixels look sharper and cost speed. Borderless always uses your screen's own size, so another one switches to full screen.` | `More pixels look sharper but cost speed. Changing size switches borderless to full screen.` (90c; PC-only setting) |
| `Game/Source/WipeoutBuggy/GameSettings.cpp:80` | 121 | `Free look: mouse or camera stick turn the view. Watch the surfers: it turns to the biggest group. Steering never changes.` | `Free look turns the camera manually. Watch surfers aims at crowds. Steering never changes.` (90c) |
| `data/unlocks.csv:6` | 121 | `The race from Crop Circle County. Win Crop Circle County to enter and win the race to open Lost Luggage International` | `Win Crop Circle County to enter, then win the race to open Lost Luggage International` (85c) |
| `data/unlocks.csv:7` | 116 | `The race from Lost Luggage International. Win Lost Luggage International to enter and win the race to open Off-Piste` | `Win Lost Luggage International to enter, then win the race to open Off-Piste` (76c) |
| `Game/Source/WipeoutBuggy/GameSettings.cpp:66` | 115 | `Calm steadies signs and reduces flashes. It turns off race motion blur and speed lines. Some effects still flash.` | `Calm steadies signs, cuts flashes, and turns off race blur and speed lines.` (75c) |
| `data/race_tracks.csv:6` (`LostText`) | 110 | `The Tank Chasers got to Lost Luggage International first. They thank you for the road. Beat them next time.` | `The Tank Chasers reached Lost Luggage International first. Beat them next time.` (79c) |
| `Game/Source/WipeoutBuggy/MenuBook.cpp:393` | 109 | `Build them side by side. In endless mode, and now and then in a normal round, open one of them and merge. ` | `Build side by side. In Endless (and some normal rounds), open either tower to merge. ` (85c) |
| `Game/Source/WipeoutBuggy/GameSettings.cpp:91` | 105 | `Fast gives the highest frame rate while keeping edges crisp and colors clean. Ultra is the full picture.` | `Fast gives top frame rate with crisp edges. Ultra shows the full picture.` (73c) |
| `Game/Source/WipeoutBuggy/GameSettings.cpp:102` | 105 | `A short shout at a boost, a big jump, a hard hit and the end. No words, but everybody has their own voice.` | `Short shouts on boosts, big jumps, hits, and finishes. Every driver has their own voice.` (88c) |
| `Game/Source/WipeoutBuggy/MenuContinue.cpp:149` | 104 | `Check free space and folder permissions. The game will retry. Leaving now may cost you recent progress.` | `Check free space and permissions. The game will retry; leaving now may lose progress.` (85c) |
| `data/car_extras.csv:15` (`LostLuggage` `TrickWhat`) | 100 | `Bursts open. Whoever gets the laundry on their head can only stand there until they trip over it` | `Bursts open and drops laundry on surfers' heads until they trip over it` (71c) |
| `data/tower_upgrades.csv:61` (`Decoy_Stuntman_6`) | 99 | `Rockets into the sky and lands on the biggest group of surfers. Ramming it makes that happen sooner` | `Rockets up and crashes onto the biggest crowd. Ram it to launch sooner` (70c) |
| `data/merged_towers.csv:14` (`GoWithTheFlow`) | 95 | `Surfers drift down a giant whirlpool with their eyes closed. Drift around it to turn it faster` | `Pulls surfers into a giant whirlpool. Drift around it to spin it faster` (71c) |
| `data/merged_towers.csv:13` (`SpeedTrap`) | 94 | `NO RUNNING! She takes the photo and he writes the ticket. A whole road stops and looks guilty` | `NO RUNNING! Photo snapped, ticket written. A whole road stops dead` (66c) |
| `data/tank_hats.csv:20` (`MoonBoot`) | 92 | `Drive over the edge of the moon ten times in one round and come back in on the other side` | `Wrap around the edge of Moon Beach 10 times in one round` (56c) |
| `Game/Source/WipeoutBuggy/MenuBook.cpp:351` | 86 | `Then drive on. After %d seconds, the next chest asks if you want to merge them.` | `Drive on. After %d s, the next chest offers the merge.` (54c) |

### Note on non-player-facing files checked
- `data/rules.csv` contains UK spellings (`defence`, `metre`/`metres`, `neighbours`, `colours`), but its `What` column is developer documentation / F1 tuning reference only, not normal player UI (no player-facing fix required).
- `garage_upgrades.csv` (all 600 rows) was mathematically verified against `cars.csv` + `garage_stats.csv` (including `RepairSeconds = 4 * RepairTime` and sand drag %): all 600 rows match their underlying numbers.
- `weapons.csv` super-weapon numbers (`Pinball` 2,500 hits / 2 per wave, `DriveIn` 40 surfers, `FireBrigade` 10 kills, `CrabBombers` 5 parts), `weapon_evolutions.csv` (`FlipFlopLauncher` 3s, `HarpoonChain` 6, `SquirtGun` 4), `tower_upgrades.csv` (`MaxVolume_BigTalk_6` 0.6 + 0.45 = +105% > double; `Whirlpool_Plughole_6` 90 m / 120 s), and `RoundGame.cpp:1720` (`+50% boost`) were verified against the C++ code and match.

---

*(Batches 2 & 3 — Tower Defense `e83f3d55a`, Road Trip `18c58f3a4`, and Cross-Mode Summary — will be appended next.)*
