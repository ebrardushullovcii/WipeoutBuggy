# Review of All Player-Facing Texts (All Modes)

**Coverage status (Batch 2 of 3 — Main Game & Tower Defense complete):**
- **Read in full — Main Game (`origin/next` at `66e7260bd`):** All 39 player-facing CSV tables in `data/` (`weapons.csv`, `weapon_evolutions.csv`, `effects.csv`, `towers.csv`, `tower_upgrades.csv` [180 rows], `merged_towers.csv`, `cars.csv`, `car_extras.csv`, `garage_upgrades.csv` [600 rows, math-verified against `cars.csv` + `garage_stats.csv`], `drivers.csv`, `enemies.csv`, `enemy_tips.csv`, `boss_tips.csv`, `maps.csv`, `map_roads.csv`, `unlocks.csv`, `tank_hats.csv`, `items.csv`, `wheel_fields.csv`, `reactions.csv`, `race_tracks.csv`, `race_places.csv`, `race_rivals.csv`, `race_items.csv`, `difficulties.csv`, `merge_effect_stats.csv`, plus cross-checks against `Challenges.cpp`, `TankHats.cpp`, `MaxAct.cpp`, `Weapon*.cpp`) and player-facing strings across 61 UI/gameplay C++ files in `Game/Source/WipeoutBuggy/`.
- **Read in full — Tower Defense (`origin/claude/project-thread-u5ix0m` at `e83f3d55a`):** `data/modes.csv` and all player-facing strings across the 94 `Tide*` files (including `TideTowers.cpp`, `TideHeroes.cpp`, `TideRiders.cpp`, `TideCurses.cpp`, `TideLegends.cpp`, `TideTalents.cpp`, `TideRules.cpp`, `TideWaves.cpp`, `TideIslands.cpp`, `TideMoreIslands.cpp`, `TideFarIslands.cpp`, `TideBag.cpp`, `TideCareer.cpp`, `TideEvents.cpp`, `TideBook.cpp`, `TideCard.cpp`, `TideBoard.cpp`, `TideClub.cpp`, `TideCurseShow.cpp`, `TideMaker.cpp`, `TideMakerShow.cpp`, `TidePaint.cpp`, `TidePages.cpp`, `TideQuirkShow.cpp`, `TideRace.cpp`, `TideRaceShow.cpp`, `TideSchool.cpp`, `TideShelf.cpp`, `TideWeek.cpp`, `TideWeekShow.cpp`, `TideWheel.cpp`), with numeric/mechanic cross-checks against `TideDefense.cpp`, `TideAttack.cpp`, `TideCurses.cpp`, `TideRules.cpp`, `TideBag.cpp`, `TideCareer.cpp`, `TideLegends.cpp`, `TideTalents.cpp`, `TideHeroes.cpp`, and `TideWeek.cpp`.
- **Not read yet (coming in Batch 3):** Road Trip (`origin/claude/project-thread-9mcjwf` at `18c58f3a4` — `data/trip_*.csv` and `Trip*.cpp`) and the unified Cross-Mode Summary.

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

*(Batch 3 — Road Trip `18c58f3a4` and Cross-Mode Summary — will be appended next.)*

