# Review of All Player-Facing Texts (All Modes)

**Coverage status (Complete — all 3 modes read in full):**
- **Main Game (`origin/next` at `66e7260bd`):** Read all 39 player-facing CSV tables in `data/` (including all 180 rows of `tower_upgrades.csv` and all 600 rows of `garage_upgrades.csv` math-verified against `cars.csv` + `garage_stats.csv`) and player-facing strings across 61 UI/gameplay C++ files in `Game/Source/WipeoutBuggy/`.
- **Tower Defense (`origin/claude/project-thread-u5ix0m` at `e83f3d55a`):** Read `data/modes.csv` and all player-facing strings across the 94 `Tide*` files, with numeric/mechanic verification against `TideDefense.cpp`, `TideAttack.cpp`, `TideCurses.cpp`, `TideRules.cpp`, `TideBag.cpp`, `TideCareer.cpp`, `TideLegends.cpp`, `TideTalents.cpp`, `TideHeroes.cpp`, and `TideWeek.cpp`.
- **Road Trip (`origin/claude/project-thread-9mcjwf` at `18c58f3a4`):** Read all 35 `data/trip_*.csv` tables and all `Game/Source/WipeoutBuggy/Trip*.cpp` UI/gameplay files, with line-by-line numeric verification against `Trip*.cpp`, `RoadTrip.cpp`, `Loadout.cpp`, and `Arsenal.cpp`.
- **What wasn't done:** No live Unreal Engine / iPhone pixel rendering was run (machine time is reserved for reading); phone-length findings are based on string character counts and UI box widths in C++ (`Fitted`/`Wrapped`/`Fit`/`Block`), and are flagged as layout-risk recommendations rather than pixel-measured clips. No game code or data was modified on this branch.

Findings are ordered **worst first** within each section, with old and new text side by side and suggested diffs where certain. Any unverified speculation is explicitly marked as a **Guess**.

### Worst-First Highlights Across All Modes
1. **Broken promises / dead rewards (Road Trip `18c58f3a4`):** `GoldenTicket` card promises `+1 roll` but `TripMeta.cpp:559` only checks `SpareKey` (grants **0 rolls**); two dare trophies (`Everything`, `TheyAreHere`) grant `ExtraHits 0.05`, which `Loadout.cpp:91` rounds to **0** (both trophies do nothing).
2. **Wrong mechanic / missing condition (all 3 modes):**
   - **Main Game:** `data/tank_hats.csv:10` (`Surfer king's crown`) omits `"and win"`, yet `TankHats.cpp:183-188` requires winning the round.
   - **Tower Defense:** `TideTalents.cpp:128` (`Hard landing`) says `"doubles bosses"` (reads like duplicating bosses) when `TideTalents.cpp:684-689` deals heavy bonus damage to bosses.
   - **Road Trip:** `TripBook.cpp:575,589` shows `8/8` locked on `WorldTour` (there are 9 lands); `trip_cards.csv:57` (`GlassDuck`) hides its `-25%` damage penalty; `trip_laps.csv:10` (`LastCallLap`) claims armor-piercing instead of `+35%` damage taken / `-25%` repairs; `trip_shop.csv:40` (`LunchBox`) says `"from the last one"` when it gives a random souvenir; `trip_features.csv:23` (`DealGrace`) says `Extra minutes` when it adds **6 seconds**; `trip_meetings.csv:8` (`Penguin`) phrases `-10%` health cost as a bonus; `trip_dares.csv:34` (`Everything`) omits double enemy damage and 8 free levels.
3. **Raw internal IDs / broken runtime text:**
   - **Road Trip:** `TripSecrets.cpp:125` prints raw CamelCase `DeckCaptain` / `RunwayLights`; `TripAlbum.cpp:182-191` has unreachable duplicate `if` branches and broken Ware icons; `TripDaily.cpp:204,206,249` prints `"starts with the couch surfing"`, `"1 bosses"`, `"1 medals"`; `TripStop.cpp:229,298,425` hardcodes `Six` / `20`, calls weekly/surprise trips `"every day"`, and prints `?.`/`!.`.
   - **Main Game:** `data/tower_upgrades.csv:175` calls `Clamantha` by its internal ID `"Banks"`; `data/wheel_fields.csv:12` and `GameSettings.cpp:78` call the boost gauge `"the boost board"` / `"the board"`.
4. **Wrong input prompts & British slang on phones (Tower Defense):** `TideMakerShow.cpp:837` labels the eraser `"Rubber"` (British slang); `TideSchool.cpp`, `TideBoard.cpp:440`, `TideCard.cpp:460`, and `TideMakerShow.cpp` tell phone/gamepad users to `"Click"` / `"Draw with the mouse"`.
5. **Cross-mode dialect & naming split:** Main Game and Road Trip use US English (`Worried mom`, `armor`, `color`, `Cotton candy`), while Tower Defense uses British English in **45+ player-facing strings** (`Worried mum`, `armour` ×23, `neighbours` ×4, `Coloured`, `Harbour`, `Snow plough`, `Candy floss`, `Centre`, `favourite`, `Full car park`, `Sledge`, `holiday`). Plus 60+ duplicate titles across and within modes, and strings up to **210 characters** on phone cards.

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

## Part 2 — Tower Defense (`origin/claude/project-thread-u5ix0m` at `e83f3d55a`)

### 1. [HIGH — Misleading wording / reads like the opposite effect] Auntie Gravity's `Hard landing` talent says `"doubles bosses"`
- **Where:** `Game/Source/WipeoutBuggy/TideTalents.cpp:128` (code at `TideTalents.cpp:684-689`, base ability at `TideHeroes.cpp:756`)
- **How to trigger:** Level Auntie Gravity to level 9 in Tower Defense and read the second talent choice (`Hard landing`).
- **How bad:** `"doubles bosses"` reads as if casting Zero Gravity duplicates every boss or doubles their health/strength. In reality (`TideTalents.cpp:684-689`), it halves armor (`U->Armour *= .5f`), breaks boss wind-ups (`if (U->Boss() && U->Plan) Break(*U)`), and deals bonus damage to bosses (`if (U->Boss()) Hurt(&T, *U, Blow, 40 * M)`). Also `"breaks stunts"` is vague compared to `"breaks boss wind-ups"` used on lines 82 and 112, and uses British `armour`.
- **Old vs New:**

| Old | New |
|---|---|
| `Zero gravity halves armour, breaks stunts and doubles bosses.` | `Zero gravity halves armor, breaks boss wind-ups and hits bosses much harder.` |

```diff
--- a/Game/Source/WipeoutBuggy/TideTalents.cpp
+++ b/Game/Source/WipeoutBuggy/TideTalents.cpp
@@ -125,7 +125,7 @@
 		{
 			{ "Lead boots", "big-boot", "Heavy feet holds surfers still and cools down sooner." },
-			{ "Hard landing", "meteor-landing", "Zero gravity halves armour, breaks stunts and doubles bosses." }
+			{ "Hard landing", "meteor-landing", "Zero gravity halves armor, breaks boss wind-ups and hits bosses much harder." }
 		}
```

---

### 2. [HIGH — Wrong platform/input hints on phones & gamepads] Hardcoded `"Click"` / `"mouse"` prompts in TD tutorial, tower cards, crates, and Island Maker
- **Where:**
  - `Game/Source/WipeoutBuggy/TideSchool.cpp:14, 21, 22, 23` (only line 16 has a touch/gamepad override at `TideSchool.cpp:151`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:440` (`"A crate! Click it, and your driver gets it"`)
  - `Game/Source/WipeoutBuggy/TideCard.cpp:460` (`"Click: save up for %d"` — compare line 542 right below it, which checks `bTouch ? "Tap the ground..." : "Right click..."`)
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:107, 638, 810, 838, 839, 1052` (`"Draw with the mouse"`, `"Click to give it a name."`, `"The right button rubs out."`, `"Click for a pond"`, `"The right mouse button always does."`, `"Click to send somebody else."`)
- **How to trigger:** Play Tower Defense on a phone (touch) or gamepad. Open the first tutorial wave, let a crate drop, select a tower card to set a savings goal, or open the Island Maker.
- **How bad:** Players on iPhone/touch or gamepad are told to `"Click"` or `"Draw with the mouse"` / use `"The right mouse button"`.
- **Old vs New:**

| File & Line | Old | New (when `bTouch` / device-neutral) |
|---|---|---|
| `TideSchool.cpp:14` | `Click the one with the ring, there's enough XP` | `Pick the one with the ring, there's enough XP` (or `bTouch ? "Tap..." : "Click..."`) |
| `TideSchool.cpp:21` | `Click one and press Merge. It shows what they become` | `Pick one and choose Merge. It shows what they become` |
| `TideSchool.cpp:22` | `Click it, or take the wheel. It doesn't stay for long` | `Tap it, or take the wheel...` (`bTouch`) / `Pick it, or take the wheel...` |
| `TideSchool.cpp:23` | `Click a later number on its card, and it buys every step on the way` | `Pick a later step on its card, and it saves up automatically` |
| `TideBoard.cpp:440` | `A crate! Click it, and your driver gets it` | `bTouch ? "A crate! Tap it, and your driver gets it" : "A crate! Click it, and your driver gets it"` |
| `TideCard.cpp:460` | `Click: save up for %d` | `bTouch ? "Tap: save up for %d" : "Click: save up for %d"` |
| `TideMakerShow.cpp:107` | `Draw with the mouse, right on the island. Start in the sea, end where the tank goes.` | `Draw right on the island, from the sea to where the tank goes.` |
| `TideMakerShow.cpp:638` | `Click to give it a name.` | `Select to give it a name.` (or `bTouch ? "Tap..." : "Click..."`) |
| `TideMakerShow.cpp:838` | `Click for a pond, pull for a river. A road over it gets a bridge.` | `Tap or click for a pond, drag for a river. A road over it gets a bridge.` |
| `TideMakerShow.cpp:1052` | `%s. Click to send somebody else.` | `%s. Pick to send somebody else.` |

---

### 3. [HIGH — Awkward British slang in US-English game] Island Maker's eraser tool is labeled `"Rubber"` (`"Rubs out"`)
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:798, 810, 837, 839`
- **How to trigger:** Open Tower Defense → Your islands → New island → Draw tab, and read the 5th tool button and its help lines.
- **How bad:** `"Rubber"` is British school slang for an eraser, and in American English (the game's primary spelling dialect) `"Rubber"` means something completely different (and also collides with the `"Rubber"` surfer enemy in `TideRiders.cpp:14`!).
- **Old vs New:**

| File & Line | Old | New |
|---|---|---|
| `TideMakerShow.cpp:798` | `rub out` | `erase` |
| `TideMakerShow.cpp:810` | `Draw on the island. The right button rubs out.` | `Draw on the island. Right-click erases.` |
| `TideMakerShow.cpp:837` | `Rubber` | `Eraser` |
| `TideMakerShow.cpp:839` | `Rubs out water, squares and corners. The right mouse button always does.` | `Erases water, squares and corners. Right-click always erases.` |

```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -834,9 +834,9 @@
-	// 'Draw a road' | 'Bend it' | 'Water' | 'Special squares' | 'Rubber'
+	// 'Draw a road' | 'Bend it' | 'Water' | 'Special squares' | 'Eraser'
-	// 'Rubs out water, squares and corners. The right mouse button always does.'
+	// 'Erases water, squares and corners. Right-click always erases.'
```

---

### 4. [HIGH — Systematic British English vs Main Game's US English (45+ player-facing strings)]
- **Where:** Throughout `Tide*.cpp`, conflicting directly with the Main Game's US English (`armor`, `color`, `Worried mom`, `favorite`, `parking`, `snowplow`, `sled`, `vacation`).
- **How to trigger:** Play Tower Defense — visible immediately in the tutorial (`Coloured places`), the Book (`Worried mum`, `armour`), wave banners (`Mum brought snacks`, `Everyone's favourite boss`, `Full car park`, `Sledge race`, `Candy floss`), Curses (`armour`), Talents (`armour`, `neighbours`, `Harbour raid`, `Snowplough`), Prizes (`Snow plough`, `Good neighbours`), Towers (`armour`, `Nosy neighbours`), Legends (`armour`, `armoured`), and Island Maker (`holiday`).
- **How bad:** Same enemy is **`Worried mom`** in Main Game & Road Trip (`data/enemies.csv:15`) and **`Worried mum`** in Tower Defense (`TideRiders.cpp:16`, `TideWaves.cpp:27`). `armour` appears **23 times** in player-facing TD strings vs `armor` in Main Game (`data/enemies.csv`, `data/effects.csv`, `data/wheel_fields.csv`). Even within TD, `Snow plough` (`TideRules.cpp:51`) and `Snowplough` (`TideTalents.cpp:89`) disagree on spacing!
- **Old vs New (complete list of player-facing occurrences):**

| Category | Places (File:Line) | Old | New |
|---|---|---|---|
| Enemy name | `TideRiders.cpp:16`, `TideWaves.cpp:27` | `Worried mum` / `Mum brought snacks` | `Worried mom` / `Mom brought snacks` |
| `armour` / `armoured` (23 places) | `TideBook.cpp:162` (×2), `TideCurses.cpp:20` (×3), `TideHeroes.cpp:17`, `TideLegends.cpp:38,43,48`, `TideRiders.cpp:12,19`, `TideTalents.cpp:18,48,64,74,79,94,108,128`, `TideTowers.cpp:20,56,83,103,116,131` | `armour` / `Armour` / `armoured` | `armor` / `Armor` / `armored` |
| `neighbours` (4 places) | `TideHeroes.cpp:24`, `TideRules.cpp:62`, `TideTalents.cpp:83`, `TideTowers.cpp:86` | `neighbours` | `neighbors` |
| `Coloured` | `TideSchool.cpp:18` | `Coloured places help a tower` | `Colored spots help a tower` |
| `Harbour` | `TideTalents.cpp:53` | `Harbour raid` | `Harbor raid` |
| `Snow plough` / `Snowplough` | `TideRules.cpp:51`, `TideTalents.cpp:89` | `Snow plough` / `Snowplough` | `Snowplow` (and rename one of the two to avoid collision!) |
| `Centre` | `TideMoreIslands.cpp:113` | `Centre lane` | `Center lane` |
| `favourite` | `TideWaves.cpp:58` | `Everyone's favourite boss` | `Everyone's favorite boss` |
| British idioms (5 places) | `TideFarIslands.cpp:184` (`Candy floss`), `TideWaves.cpp:84` (`Full car park`), `TideWaves.cpp:110` (`Sledge race`), `TideMaker.cpp:274` (`that much holiday`) | `Candy floss` / `Full car park` / `Sledge race` / `holiday` | `Cotton candy` / `Full parking lot` / `Sled race` / `vacation` |

*(Note: `TideCrew.cpp:1684,1687,1689`, `TideMarks.cpp:420,423`, and `TideWorld.cpp:664-665` also use `colour`/`armour`/`metres`, though those are F1 menu lines.)*

---

### 5. [MEDIUM — Cryptic developer shorthand & missing mechanic nuance]
1. **Kevin's `Shadowing` talent (`TideTalents.cpp:135`):**
   - **Old:** `Parked beside a tower, copies sight and air and helps it.`
   - **Why it confuses players:** `"copies sight and air"` mirrors the internal booleans `T.Sight` and `T.High`. Players don't know what `"air"` means on its own.
   - **New:** `Parked beside a tower, copies its camo sight and anti-air, and boosts it.`
2. **`Ice bucket` Beach Bag helper (`TideBag.cpp:12` vs `TideBag.cpp:48`):**
   - **Old:** `Everybody on the island freezes for 4 seconds.`
   - **What code does (`L48`):** `U.Held = std::max(U.Held, U.Boss() ? 1.2f : 4.f);` — bosses only freeze for 1.2 seconds.
   - **New:** `Freezes every surfer for 4 seconds (bosses briefly).`
3. **Inconsistent capitalization of `Backwash` (`TideMakerShow.cpp:653, 1105`):**
   - **Old:** `No crates, no backwash, no selling` (`L653`), `No crates, no backwash, no selling and no lives back.` (`L1105`)
   - **Everywhere else** (`TideBoard.cpp:444,744`, `TideRules.cpp:27,40,55,70`, `TideBag.cpp:14`, `TideSchool.cpp:19`, `TidePaint.cpp:754`): capitalized `Backwash`.
   - **New:** `No crates, no Backwash, no selling` / `No crates, no Backwash, no selling and no lives back.`
4. **Singular/plural edge case in `TidePages.cpp:259` and `TideShelf.cpp:198` (low-probability edge cases):**
   - `TidePages.cpp:259`: `FString::Printf(TEXT("%s held for %d waves"), ..., FMath::Max(Game.Wave-1, 0))` — only shown when `Game.Endless` is true, where `Wave - 1 >= 10` on normal islands, though a custom 1-wave island continuing to Endless could display `1 waves`.
   - `TideShelf.cpp:198`: `FString::Printf(TEXT("%d waves held!"), ...)` — triggered on prize waves (wave 5, 10, ...) normally, or on wave 1 if forced via F1 menu (`Pick a prize now`).
   - `TideWeekShow.cpp:232`: `FString::Printf(TEXT("Slurp! %d lives!"), C.Sip)` — normally `Sip >= 2`, only hits `1 lives!` if F1 `Tune.Thirst` is lowered.
5. **Unused/mismatched difficulty array (`TidePaint.cpp:193` vs `194`):**
   - `TidePaint.cpp:193` defines `Tiers[] = { "Easy", "Medium", "Hard", "Expert" }` right above `Titles[] = { "Easy", "Medium", "Hard", "Storm" }` (`L194`), while every other file (`TideMakerShow.cpp:20`, `TideShelf.cpp:11`, `TideWeekShow.cpp:18`, `TidePages.cpp:15`) calls the 4th level `Storm`. Worth cleaning up if `Tiers` is displayed anywhere or dead.

---

### 6. [MEDIUM — One name used in two places inside Tower Defense (15 collisions)]
Players see the exact same title for two unrelated things within Tower Defense:

| Duplicate Name | Place 1 | Place 2 |
|---|---|---|
| `Snow plough` / `Snowplough` | `TideRules.cpp:51` (Prize) | `TideTalents.cpp:89` (Brrnard Talent) |
| `King Tide` / `King tide` | `TideLegends.cpp:38` (Water Cannon Legend) | `TideEvents.cpp:23` (Island Event) |
| `Sandcastle` | `TideIslands.cpp:80` (Island) | `TideRiders.cpp:31` (Enemy) |
| `Rush Hour` / `Rush hour` | `TideIslands.cpp:86` (Island) | `TideTowers.cpp:23, 98` (Norbert path & tier 6) |
| `Roundabout` | `TideMoreIslands.cpp:22` (Island) | `TideTowers.cpp:95` (Norbert tier 3) |
| `Encore` | `TideHeroes.cpp:13` (DJ Coconut ability) | `TideEvents.cpp:35` (The King's Stage Event) |
| `Thin ice` | `TideRules.cpp:67` (Prize) | `TideFarIslands.cpp:271` (Iceberg Job) |
| `Snowball fight` | `TideTalents.cpp:98` (Brrnard Talent) | `TideWaves.cpp:111` (Wave name) |
| `Coffee run` | `TideTalents.cpp:134` (Kevin Talent) | `TideCourses.cpp:176` (Race course) |
| `Scenic route` | `TideTowers.cpp:23` (Norbert path) | `TideCourses.cpp:178` (Race course) |
| `Royal Flush` / `Royal flush` | `TideTowers.cpp:58` (Whirlpool tier 6) | `TideCareer.cpp:24` (The King's Stage Job) |
| `Night shift` | `TideFarIslands.cpp:204` (Extension Cord Wave) | `TideFarIslands.cpp:272` (Lighthouse Point Job) |
| `Balloon seller` | `TideRiders.cpp:22` (Enemy) | `TideFarIslands.cpp:185` (Carousel Wave) |
| `Demolition derby` | `TideWaves.cpp:54` (Wave name) | `TideCareer.cpp:16` (Low Tide Job) |
| `Minimalist` / `Smugglers` | `TideCareer.cpp:13` / `TideWaves.cpp:122` | `TideFarIslands.cpp:270` / `TideFarIslands.cpp:228` |

---

### 7. [MEDIUM — Texts too long for a phone screen (Tower Defense)]

| File & Line | Len | Old | Suggested shorter New |
|---|---|---|---|
| `Game/Source/WipeoutBuggy/TideBook.cpp:170` | 210 | `Unless a boss walks past. Those are too small, so he throws them back into the sea: the whole way once more, with a third less health. Then he needs three waves of rest. He's free, and sits down once in a game.` | `Until a boss passes. Too small, he says, and tosses them back to the start with a third less health, then rests 3 waves. Free, once per game.` (141c) |
| `Game/Source/WipeoutBuggy/TideBook.cpp:99` | 184 | `Late in a game, one tower of each kind can become a legend. It takes a tower with six steps on one path, and two more of its kind with five steps on the other. Those two are gone then.` | `One tower per kind can become a legend: one at tier 6 plus two of the same kind at tier 5 on the other path (consumed).` (119c) |
| `Game/Source/WipeoutBuggy/TideWeekShow.cpp:433` | 113 | `A giant that drinks at the tank and comes round again until it's beaten. Every sixth wave it's back, and tougher.` | `Drinks at the tank and loops until beaten. Returns tougher every 6 waves.` (73c) |
| `Game/Source/WipeoutBuggy/TideWeekShow.cpp:456` | 100 | `Send the next wave as soon as you dare. The clock waits between waves. A lost life costs %d seconds.` | `Send waves as fast as you dare. The clock pauses between waves; each lost life adds %d s.` (89c) |
| `Game/Source/WipeoutBuggy/TideRiders.cpp:10` | 93 | `Hits bounce off the swim rings. They slip off a third of the way along, or when the car hits.` | `Swim rings block hits until a third of the road, or until your car rams them.` (77c) |
| `Game/Source/WipeoutBuggy/TideRiders.cpp:37` | 93 | `Push him often enough and he lands on his back. Surfers race over his butter, and slip on it.` | `Push him enough to flip him on his back. Surfers speed up and slip on his butter.` (81c) |
| `Game/Source/WipeoutBuggy/TideRiders.cpp:41` | 89 | `Every hit breaks one thing in her ring. She eats surfers to mend it, unless you stop her.` | `Every hit breaks a piece of her ring. Stop her before she eats surfers to rebuild it.` (85c) |
| `Game/Source/WipeoutBuggy/TideRiders.cpp:42` | 89 | `His wave rolls ahead of him and puts towers out of action. Hit him hard while he plunges.` | `His wave knocks out towers ahead of him. Hit him hard while he plunges.` (71c) |

### Note on verified TD numbers
All numeric claims in `TideCurses.cpp` (all 15 curses × 3 ranks), `TideRules.cpp` (all 12 rules, 12 souvenirs, 24 prizes), `TideCareer.cpp` (all 12 workshop gains), `TideTowers.cpp` (Max Volume 15/22/28/40/52/66/85% & Audiobook 20/35/45/60%, Clamantha 20/26/30+45/44 XP, 15% discount, 700 XP free upgrade, 150/700 credit, 1/3 & 1/10 takeover), `TideHeroes.cpp` (Nana 6s, Crumbs 10s/+1 XP, Puddle 10 targets, Pinchy 20 pinches), `TideLegends.cpp` (Central Bank dividend/discount/free upgrade), and `TideWeek.h` (`GiantEvery = 6`, `TrialFine = 3`) were checked against the C++ implementation and match.

---

## Part 3 — Road Trip (`origin/claude/project-thread-9mcjwf` at `18c58f3a4`)

*(Note: Non-reserved C++ bug fixes below were already implemented and regression-tested separately on branch `trip-jobs/4-9-new-words`; this review documents `origin/claude/project-thread-9mcjwf` at `18c58f3a4` as it currently stands, without changing any code or data here.)*

### 1. [CRITICAL / HIGH — Proven code bugs where code breaks its own text]

#### 1.1 `GoldenTicket` card grants **0 rolls** despite promising `+1 roll`
- **Where:** `Game/Source/WipeoutBuggy/TripMeta.cpp:559` & `data/trip_cards.csv:107`
- **How to trigger:** Pick up `Golden ticket` (`Stat=Luck 0.12`, `Stat2=Rolls 1`) during a Road Trip and check your card-roll count on the next level-up.
- **How bad:** `FTripMeta::Give` only grants rolls when `Name == "SpareKey"`. For `GoldenTicket`, `"Rolls"` is silently placed in `Sums`, which nothing reads — players get **0 rolls**.
```diff
--- a/Game/Source/WipeoutBuggy/TripMeta.cpp
+++ b/Game/Source/WipeoutBuggy/TripMeta.cpp
@@ -556,7 +556,8 @@
 	if (P->Stat == "Money") { Money += int32(P->Value) * Many; return; }
-	if (Name == "SpareKey") { Rolls += int32(P->Value) * Many; return; }
+	if (P->Stat == "Rolls") { Rolls += int32(P->Value) * Many; if (P->Stat2.IsNone()) return; }
+	if (P->Stat2 == "Rolls") Rolls += int32(P->Value2) * Many;
```

#### 1.2 Two dare trophies (`Everything`, `TheyAreHere`) round to **0** and do nothing
- **Where:** `data/trip_dares.csv:34, 38` & `Game/Source/WipeoutBuggy/Loadout.cpp:91`
- **How to trigger:** Win the `Everything` and/or `They are here` dares — both award `Prize=ExtraHits, Value=0.05` (`"A little more goes through on every trip"`).
- **How bad:** `Loadout.cpp:91` computes `Power.ExtraHits += FMath::RoundToInt(V)`. Even winning **both** dares totals `0.10`, which rounds to **0**. Neither trophy has any gameplay effect.
- **Proposed fix:** Change `Prize` in `data/trip_dares.csv:34,38` to a float stat (e.g., `Damage,0.02` → `"Weapons hit 2% harder on every trip"`), or store fractional pierce chance in `Loadout.cpp`.

#### 1.3 `Around the world` (`WorldTour`) unlock shows **8 / 8** while still locked (9 lands exist)
- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:575, 589-590`
- **How to trigger:** Drive through 8 of the 9 lands in `data/trip_zones.csv` (`Park` / `Lunatic Park` was added as the 9th), then open the Route book on `Around the world`.
- **How bad:** `IsRouteOpen` requires all 9 lands, while the book text says `"Drive through all eight lands"` with `Need = 8.f` — the progress bar shows `8 / 8` on a locked route!
- **Old vs New:** `"Drive through all eight lands"` → `FString::Printf(TEXT("Drive through all %d lands"), TripTables::Lands().Num())` (with `Need = float(TripTables::Lands().Num())`).

#### 1.4 Raw CamelCase internal IDs shown on screen for secret Looks, and hardcoded `8` lands
- **Where:** `Game/Source/WipeoutBuggy/TripSecrets.cpp:125, 965`
- **How to trigger:** Complete a land secret that unlocks a Look (`ShipDeck`, `AirportRunway`, `CoastBuoys`, `ParkPinball`) — the popup prints `"Look: DeckCaptain. ..."`, `"Look: RunwayLights. ..."`, etc. F1 menu line 965 prints `"%d of 8 found"` despite 9 secrets.
- **Old vs New:** Map `D.Reward` to friendly titles (`Deck captain`, `Runway lights`, `Brass compass`, `Grand explorer`) and use `AllDefs().Num()` at line 965.

#### 1.5 Unreachable duplicate `if` branches, wrong Ware icon, wrong text in `TripAlbum.cpp`
- **Where:** `Game/Source/WipeoutBuggy/TripAlbum.cpp:19, 163, 182-191`
- **How to trigger:** Open the Road Trip Album: inspect any entry seen once (`"1 times so far"`), read the Home page (`"8 of a kind always do"` when `Least()` at line 117 is **3** for Stunts/Rules), inspect a Target unlock (`"Everything hits 10% harder"` when `RoadTrip.cpp:435` only boosts **weapons**), or reveal a shop Ware (fabricates `"shop-" + FLootScreen::Icon(Name)` instead of reading `Icon` from `trip_shop.csv`). Lines 187–191 are unreachable dead duplicates of lines 182–186.

#### 1.6 Broken runtime phrasing & singular/plural bugs in `TripDaily.cpp`, `TripStop.cpp`, `TripShop.cpp`, `TripVacation.cpp`, `TripHud.cpp`, `TripCurios2.cpp`, `TripMeta.cpp`
- **Where & Old vs New:**

| File & Line | Trigger | Old | New |
|---|---|---|---|
| `TripDaily.cpp:204` | Daily/weekly starting with phrase weapon (`Couch surfing`, `Hold the line`) | `" and starts with the " + Title.ToLower()` → `"starts with the couch surfing"` | `" and starts with " + Title` |
| `TripDaily.cpp:206` | Best daily/weekly record = 1 boss | `"Your best: 1 bosses"` | `"Your best: 1 boss"` |
| `TripDaily.cpp:249` | 1 daily medal earned | `"1 medals on 1 day"` | `"1 medal on 1 day"` |
| `TripStop.cpp:229` | Pause menu with modified `TripSettings` | `"Six of them and 20 minutes win the trip."` (hardcoded) | Read `TripSettings::BossGoal` and `TripSettings::GoalSeconds / 60` |
| `TripStop.cpp:298` | Win a Weekly or Surprise trip | `". There is a new one every day"` (checks `Dare.bDay`, true for weekly/surprise too) | Branch by daily / weekly / surprise |
| `TripStop.cpp:425`, `TripMeta.cpp:276` | Goal title ending in `!` or `?` (`Stop thief!`, `Are we there yet?`) | `"Almost: Stop thief!. ..."` / `"Are we there yet?!"` | Omit trailing `.` or `!` when title already ends in `!` or `?` |
| `TripShop.cpp:80` | 1 gas money short of shop item | `", and 1 are still missing"` (plural bug + Germanism *fehlen noch*) | `", you need 1 more"` |
| `TripVacation.cpp:256` | Any 60 s vacation stop | `"1 minutes"` | `"1 minute"` |
| `TripHud.cpp:325` | Final second of a roadside job | `"1 seconds"` | `"1 second"` |
| `TripCurios2.cpp:234` | Loan shark takes payment | `"The shark takes his rate"` (Germanism *Rate*) | `"The shark takes his cut"` |

---

### 2. [HIGH — Wrong facts & missing numbers across Road Trip CSVs (Old vs New)]

| File:Line (ID) | Verified Code Reality | Old | New |
|---|---|---|---|
| `trip_features.csv:23` (`DealGrace`) | `TripDeals.cpp:324` adds **6 seconds**, NOT minutes | `Extra minutes` | `Extra seconds` (or `Borrowed time`) |
| `trip_shop.csv:40` (`LunchBox`) | `TripMeta.cpp:73` gives a **random** souvenir, not from last trip | `Every trip starts with a souvenir from the last one. One more with every level` | `Every trip starts with a random souvenir. One more with every level` |
| `trip_cards.csv:57` (`GlassDuck`) | `TripCurios2.cpp:661` applies **−25% damage** during the 18 s mend | `Weapons hit 45% harder until the car gets hit. Then it bursts, and takes 18 seconds to mend` | `Weapons hit 45% harder until hit. Then it bursts: 25% softer for 18 s while mending` |
| `trip_laps.csv:10` (`LastCallLap`) | `TripLaps.cpp:299`: `+35% DamageTaken`, `-25% Repairs` (does NOT pierce armor) | `Bosses come back sooner and hit right through half your armor` | `Bosses return sooner, hits hurt 35% more and repairs heal 25% less` |
| `trip_meetings.csv:8` (`Penguin`) | `GetA = Hurt .1\|Spare 1` — `-10%` health is a **cost**, not a gift! | `One more spare day and a tenth of the car's health` | `One more spare day for a tenth of the car's health` |
| `trip_meetings.csv:7,9,11,13,15` | `Wedding`/`Photographer`/`Crab`/`Parking`/`Dog` hide `-12%` to `-18%` HP costs or `+15%` repair | e.g. `Two chests and your patience` / `Two levels. He was faster` | State the exact HP cost/repair (e.g. `Two chests for 12% health (and your patience)`) |
| `trip_dares.csv:34` (`Everything`) | `Crowd .8` (+80%, not double), `FoeHits 1` (double enemy damage!), `Levels 8` | `Double the crowd and new weapons every 15 seconds. Last 8 minutes` | `80% more surfers, double enemy hits, 8 levels and new weapons every 15 s. Last 8 minutes` |
| `trip_dares.csv:32` (`CloseCalls`) | `Gentle .01` costs 1% HP per ram, does NOT fail the dare | `Drive past 60 surfers by a hair in 5 minutes and into none of them` | `Close-shave 60 surfers in 5 minutes. Every bumper hit costs health` |
| `trip_dares.csv:21` (`PocketSize`) | `CarSize -.55`, `Ram -.3`, `FoeHits .8` (+80% enemy hits) | `The car is half as big and ramming hurts more than it helps. Last 8 minutes` | `Nearly half-sized car, weaker ram, and surfers hit 80% harder. Last 8 minutes` |
| `trip_dares.csv:40,25,41,35,36,2,20,27` | Omit major active modifiers (e.g. `GlassKing` 30% HP & 20 levels; `CheeseRush` 4× boss HP & 16 levels; `StraightToTheKing` 4.5× boss HP) | e.g. `Hardly any health and a boss every minute. Beat 3 in 7 minutes` | State exact HP %, starting levels, and boss health multipliers |
| `trip_cards.csv:29` (`SpeedTicket`) | `TripStunts.cpp:162`: `10%` on surfers, only **`1.2%`** on bosses (which it targets!) | `At top speed the biggest one near you gets fined 10% health every 3 seconds` | `At top speed the toughest surfer nearby loses 10% health every 3 s (1.2% on bosses)` |
| `trip_cards.csv:51` (`WaspNest`) | `TripCurios2.cpp:132-138`: stings **twice as fast** after hit, not harder | `Wasps sting everybody near the car, and harder after it gets hit. Then they sting you too` | `Wasps sting everybody nearby, twice as fast after you're hit. Then they sting you too` |
| `trip_cards.csv:79` (`BuoyBell`) | `TripSecrets.cpp:488-496`: also fires a 14 m shockwave every 4 s on boost start | `Boost fills 10% faster and ramming hits 15% harder` | `Boost fills 10% faster, ramming hits 15% harder, and boosting rings a shockwave` |
| `trip_cards.csv:27,55,98` | `SnowGlobe` doesn't freeze bosses; `SundaeDash` fades 50%→5%→-20%; `DiscoKeychain` also bursts & heals 4% | *(see old texts)* | Clarify boss immunity, fade, and heal/burst |
| `trip_features.csv:27,35,36` | `"every other trip"` means alternating trips in English; code runs on **every normal trip** | `...on every other trip` | `...on every normal trip` |
| `trip_features.csv:18` (`LapVeto`) | `TripLaps.cpp:260`: adds normal card roll & throw-out, does not toss a lap prize | `Toss a lap prize` / `Every new endless lap gives an extra swap and toss` | `Fresh lap hand` / `Every new endless lap gives one more card roll and throw-out` |
| `trip_features.csv:39` (`SideTrip`) | `TripVacation.cpp:376,439,617`: 4 choices only after driving stops, not Shop/Meeting | `One more keepsake to choose from after every stop` | `One more keepsake to choose from after every driving stop` |
| `trip_goals.csv:271-272` | Both read `DayMedals` (daily + weekly + surprise); L271 omits surprise, L272 omits weekly! | `trips of the day or of the week` / `trips of the day or surprise trips` | `daily, weekly or surprise trips` (both lines) |
| `trip_goals.csv:283` & `trip_challenges.csv:29` | 10 routes and 9 lands exist now (not 9 routes / 8 lands) | `Win all ten steps on nine routes` / `See all 8 kinds of land in one trip` | `Win 90 detour steps in total` / `See 8 kinds of land in one trip` |
| `trip_goals.csv:63`, `trip_challenges.csv:6-7`, `trip_awards.csv:2-7` | `Count=Wins`: wrecking does not count, only winning does | `Finish 8 trips` / `Finish {T}` | `Win 8 trips` / `Win {T}` |
| `trip_shop.csv:11,16,17,47` | `SparkPlugs` & `Wax` boost weapons+rams+stunts; `RacingFuel` & `Wings` boost **weapons only** | `Everything hits...` (`RacingFuel`/`Wings`/`Wax`), `Weapons hit...` (`SparkPlugs`) | Match exact scope (`Weapons and rams` vs `Weapons`) |
| `trip_luggage.csv:2` (`TourBus`) | `Crowd .35` (+35%, not 1/3) | `A third more people on the road` | `35% more people on the road` |
| `trip_ranks.csv:31,101,85,115,243` | `MonsterTruck10` omits ram/armor; `StretchLimo10` omits +1.5% XP; 3 rows omit `0.3 s` | *(omits stats)* | Add exact bonuses (`0.3 s`, ram/armor, +1.5% XP) |
| `trip_ranks.csv:158-256` (15 Driver S7 rows) | `TripDriverRanks.cpp:39` copies `"A second special to choose: ..."` verbatim into live HUD tips | `A second special to choose: <desc>` | Strip prefix in HUD tips (show only in garage ladder) |
| `trip_laps.csv:15,16,21`, `trip_deals.csv:2,6`, `trip_keepsakes.csv:7` | Omit secondary stat bonuses (`+20% MaxHealth`, `+50% AirDamage`/`+25% Stunts`, `+20% TopSpeed`, `+10% FoeHealth`/`-12% Repairs`, `+12% FireRate`, `Regen 0.2`) | *(secondary stats omitted)* | Mention all active modifiers |

---

### 3. [MEDIUM — UK spelling leaks, grammar, collisions & phone-long lines (Road Trip)]
- **UK spelling leaks in US-English Road Trip:**
  - `data/trip_secrets.csv:4`: `Dry Harbour` → `Dry harbor` (plus all 9 rows `trip_secrets.csv:2-10` use Title Case instead of sentence case)
  - `data/trip_laps.csv:11`: `Chequered flag` → `Checkered flag`
  - `data/trip_meetings.csv:13`: `apologise` → `apologize`
  - `data/trip_shop.csv:35`: `almost a metre` → `0.8 m` (or `meter`)
  - `data/trip_vacations.csv:6`: `Ski holiday` → `Ski vacation` (or `Ski trip`, matching `"vacation money"` everywhere)
  - `data/trip_arms.csv:3,13`, `data/trip_arm_evolutions.csv:3`: `phone box` (UK) → `phone booth`
- **Inconsistent terms within Road Trip:** `roll`/`throw out` vs `swap and toss`; `teach a weapon its trick` vs `Evolve 40 weapons`; `doughnuts` vs `full circles` vs `circles`; `close shaves` vs `near misses` vs `by a hair`; `km`/`m` vs `mile`/`miles` (`trip_features.csv:8`, `TripLadders.cpp:139`); `Hold your ground at N sights` vs `Visit 30 sights`; `critical hits` vs `chance to hit much harder`.
- **Grammar:** `trip_cards.csv:88,94,100` plural verbs after singular `"Every..."` (`slow`→`flash bright and slow`, `blast`→`burst`, `lob`→`launch`); `trip_dares.csv:12` `"none of them is fit"` → `"half as sturdy"`; `trip_awards.csv:3-5` lowercase `medium`/`hard`/`wipeout` vs capitalized difficulty labels.
- **Name collisions within Road Trip (30+ distinct duplicate titles):** `Last call` / `Last Call` (Route vs Airport land), `Are we there yet?` / `Are we there yet` (two goals in the same list!), `Rush hour` (4 different things), `Running on fumes` (3 things), `Lost property` (3 things), `Lost and found` (3 things), `Crosswind`, `Holiday traffic`, `Hot sauce`, `Barbecue`, `No brakes`, `Thin ice`, `Odd jobs`, `Crop circle`, `Tourist trap`, `Honeymoon`, `Guest list`, `Red carpet`, `Growth spurt`, `Full house`, `Pull the plug`, `Night shift`, `Down the drain`, `Garage sale`, `Petting zoo`, `Two for one`, `Heavy traffic`, `Open road`, `Back seat` vs `Folding back seat`.
- **Phone-long strings in Road Trip (>90 chars):**
  - `TripBook.cpp:515`: `"Every trip starts with one of this set. With two: %s. With four: %s. With six: %s"` expands to **260+ characters** in one paragraph — split with `\n` per tier.
  - `TripVacation.cpp:731` (117c), `TripVacation.cpp:728` (104c)
  - `trip_ranks.csv:214` (116c), `L11` (111c), `L91` (109c), `L179` (107c), `L207` (105c)
  - `trip_secrets.csv:9` (111c), `L6` (107c)
  - `trip_letters.csv:45` (110c), `L24` (104c), `L38` (103c)
  - `trip_arms.csv:23` (`PawnShop`, 101c), `L14` (`PyramidScheme`, 98c), `L13` (`ConferenceCall`, 90c)
  - `trip_cards.csv:52` (`PaperCrown`, 94c), `L60` (`BlackCat`, 92c); `trip_features.csv:27` (`Breakfast`, 93c).

---

## Part 4 — Cross-Mode Consistency & Phone Readiness Summary

### 1. US vs British English Split (Biggest Cross-Mode Tone/Spelling Issue)
- **Main Game (`origin/next`):** US English (`armor`, `color`, `Worried mom`, `tires`, `favorite`, `parking`), with 1 player-facing UK leak (`Kerbs` in `data/race_places.csv:73`).
- **Road Trip (`18c58f3a4`):** US English (`armor`, `tire`, `Cotton candy`, `vacation`, `license`, `traveler`), with 6 player-facing UK leaks (`Dry Harbour`, `Chequered flag`, `apologise`, `metre`, `Ski holiday`, `phone box`).
- **Tower Defense (`e83f3d55a`):** Heavily British English across **45+ player-facing strings** (`Worried mum` / `Mum`, `armour`/`armoured` ×23, `neighbours` ×4, `Coloured`, `Harbour`, `Snow plough`/`Snowplough`, `Centre`, `favourite`, `Candy floss`, `Full car park`, `Sledge race`, `holiday`, and **`Rubber`** for eraser).
- **Recommendation:** Standardize all three modes on **US English** (matching Main Game & Road Trip).

### 2. Same Game Entities Named or Pronounced Differently Across Modes

| Entity | Main Game (`origin/next`) | Tower Defense (`e83f3d55a`) | Road Trip (`18c58f3a4`) | Recommendation |
|---|---|---|---|---|
| Worried Mom enemy | `Worried mom` (`enemies.csv:15`) | `Worried mum` (`TideRiders.cpp:16`, `TideWaves.cpp:27`) | `Worried mom` (shared `enemies.csv`) | Unify on **`Worried mom`** |
| Surfer Leader enemy | `Surfer leader` (`enemies.csv`) | `Loudmouth` (`TideRiders.cpp:15`) | `Surfer leader` | Keep short TD nickname only if intentional, otherwise unify |
| Kitchen Armor enemy | `Surfer in kitchen armor` | `Pots and pans` (`TideRiders.cpp:19`) | `Surfer in kitchen armor` | Same as above (note `armour` → `armor` in TD blurb) |
| Small Surfer enemy | `Small surfer` (`enemies.csv:3`) | `Nipper` (`TideRiders.cpp:11`) | `Small surfer` | Same as above |
| Lightning Tower | `Lightning tower` (`towers.csv:5`) | `Lightning` (`TideTowers.cpp:13`), but `lightning tower` (`TidePaint.cpp:589`) | — | Unify on **`Lightning tower`** (or keep short card label consistent) |
| Lifeguard Post | `Lifeguard post` (`towers.csv:10`) | `Lifeguard` (`TideTowers.cpp:18`) | — | Unify on **`Lifeguard post`** |
| Clamantha tower | `Clamantha` (`towers.csv:16`), `"Banks"` (`tower_upgrades.csv:175`), `"he"` (`L181`) | `Clamantha`, `"she"`/`"her"` (`TideTowers.cpp:101-102`, `TideCard.cpp:111`) | — | Fix `"Banks"` → `"Clamanthas"` and unify pronoun to **`she`/`her`** |
| Surf Van boss | `Surf van` (`it`) | `Surf van` (`Its` — `TideRiders.cpp:33`) | `Surf van` (`He` — `trip_bosses.csv:2`) | Unify pronoun (`It`/`Its`) |
| Cotton Candy | — | `Candy floss` (`TideFarIslands.cpp:184`) | `Cotton candy` (`trip_jobs.csv:22`) | Unify on **`Cotton candy`** |
| Boost meter | `"boost"` / `"boost tank"`, `"boost board"` (`wheel_fields.csv:12`, `GameSettings.cpp:78`) | `"boost"` | `"boost"` / `"tank"` | Replace `"board"` with **`boost`** / **`tank`** |

### 3. Names Reused Across Multiple Modes (Top Offenders)
- **`Rush hour`** — 6 different meanings across TD & Road Trip (TD Island, TD Norbert path & tier 6, RT Challenge, RT Daily, RT Minute, RT Vacation Stop).
- **`Thin ice`** — 4 different meanings (TD Prize, TD Job, RT Dare, RT Daily).
- **`Night shift`** — 4 different meanings (TD Wave, TD Job, RT Route, RT Motel choice).
- **`Belly flop`** — 4 different meanings (MG Reaction, MG/TD Lifeguard tier 4, MG Monster Truck trick, TD Boss move).
- **`Night bus`** — 3 different meanings (TD Beach Bag helper, TD Weekly Boss, RT Merged Weapon).
- **`Demolition derby`** — 3 different meanings (TD Wave, TD Job, RT Ram Set).
- **`Short Cut`**, **`Snow Globe`**, **`Wet socks`**, **`Flying circus`**, **`Crowd surf`**, **`Blockbuster`**, **`Loan shark`**, **`Second helping`**, **`Housewarming`**, **`Everything Must Go`** — each appears in 2 modes with different mechanics.

### 4. Phone Screen Priority List (Top 10 Longest Player-Facing Texts Across All Modes)
*(Layout risk assessed from character count + C++ UI box widths; **not** pixel-tested on an iPhone screen.)*
1. `TripBook.cpp:515` (Road Trip, ~260+ chars expanded) — single-line set summary; split with `\n`.
2. `TideBook.cpp:170` (TD, 210 chars) — Gnorman book entry; trim to ~140 chars.
3. `TideBook.cpp:99` (TD, 184 chars) — Legends explanation; trim to ~119 chars.
4. `GameSettings.cpp:88` (Main, 127 chars) & `GameSettings.cpp:80` (121 chars) — Settings help text; trim to ≤90 chars.
5. `data/unlocks.csv:6` (Main, 121 chars) & `L7` (116 chars) — Race unlock text; trim to ≤85 chars.
6. `TripVacation.cpp:731` (Road Trip, 117 chars) & `trip_ranks.csv:214` (116 chars) — Vacation end & driver rank text.
7. `GameSettings.cpp:66` (Main, 115 chars) & `TideWeekShow.cpp:433` (TD, 113 chars) — Motion setting & Boss of the Week blurb.
8. `data/race_tracks.csv:6` (Main, 110 chars) & `trip_letters.csv:45` (Road Trip, 110 chars) — Race loss text & driver letter.
9. `trip_arms.csv:23` (Road Trip, 101 chars) & `data/car_extras.csv:15` (Main, 100 chars) — Weapon & car trick cards.
10. `TideWeekShow.cpp:456` (TD, 100 chars) & `data/tower_upgrades.csv:61` (Main, 99 chars) — Time trial blurb & Decoy tier-6 card.


