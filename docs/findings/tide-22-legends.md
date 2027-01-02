# Tower Defense — Job 22: Legends

- **Branch:** `tide-jobs/22-legends-vm12`
- **Start commit:** `befa6b4a191a19e3554555e643a7f99d4d38531d` (`origin/claude/project-thread-u5ix0m`)
- **Commits on branch:**
  1. `512fcabe` — `Tide job 22: add TideLegends.h and TideLegends.cpp for 15 tower Legends` (all new files)
  2. `a2e0515e` — `Tide job 22: hook TideLegends into Match and update Tide build lines` (single minimal shared-file commit + all build lines in `docs/tower-defense.md` and `harness/tide/`)
  3. `b957d250` — `Tide job 22: tune Legend costs above Medium XP and balance all 15 attacks`
  4. `7502a57f` — `Tide job 22: add Legend checks, fuzzer invariants, and check.sh gate` (`harness/tide/legends.cpp`, `towers.cpp`, `fuzz.cpp`, `check.sh`)
  5. `026fc42e` — `Tide job 22: let careful and planning robots build Legends in Storm and Endless` (`harness/tide/play.cpp`)
  6. *(this summary follows in its own commit)*

---

## 1. What Was Built

### Core Ascension Rules (`TideLegends.h` / `TideLegends.cpp`)

- **Requirement:** Any plain (non-hero, non-merged, non-Legend) tower on **step 6 on one side** (`A == 6` or `B == 6`) can ascend to a **Legend** if **two other plain towers of the same kind** stand on the island with **step 5 or higher on the opposite side** (`B >= 5` when the host is `A == 6`, or `A >= 5` when the host is `B == 6`), and the player pays `LegendCost(Type)` (`3,800–4,200 XP`).
- **One Legend per kind and game:** `Match::Legends` tracks a 15-bit mask of kinds ascended in the current match. Selling a Legend does not clear its bit, so each kind can ascend at most once per game.
- **Deterministic sacrifice order (`Match::LegendSacrifices`):** Prefers step-5 peers over step-6 peers (so a spare step-6 is not consumed when step-5s are available), then lowest `Paid`, then earliest index.
- **Transfer on `Match::Ascend`:** Sums `Paid` (including the ceremony fee), `Kills`, `Dealt`, and `Under` special squares from both sacrificed towers onto the host; transfers active `Things` ownership (`Urchin`, `Sister`, `Cloud`, `Wave`, `Tornado`, `Bus`, `Snowman`); wakes the host and refreshes its ability; frees 2 board slots; preserves `700` credit on `Central Bank` (`Clamantha`) even when ascending from path A while in debt; and emits `Cue::Merge` from both sacrifices plus `Cue::Horn` at the host.
- **Post-ascension guards:** A Legend cannot upgrade further (`Structure::Next` returns empty `Offer`), cannot set a goal (`Match::Plan` returns `false`), and cannot merge (`Match::RecipeFor` returns `-1`).
- **Medium economy gate:** Total XP earned across all 30 waves on Medium (Sunscreen Bay) is **7,418 XP**. The cheapest Legend (1× step-6 + 2× step-5 opposite-side + 3× base cost + `3,800 XP` fee) exceeds **8,700 XP**, ensuring Medium is won without Legends while Storm (50 waves, ~18,000+ XP) and Endless (waves 51+) are built around 1–6 Legends.

### The 15 Legends

All names fit within the `Recipes` limit (`<= 21` chars; max here is 17) and all lines fit within the `Recipes` line limit (`<= 67` chars; max here is 66), in British English.

| # | Kind | Legend Name | Description | Fee (XP) | Cadence | Storm W50 Lab Gain (vs 3 source towers) | Signature New Legend Attack & Aura |
|---:|---|---|---|---:|---:|---:|---|
| 0 | Water cannon | **King Tide** | A scalding wall of water sweeps every road and strips all armour. | 3800 | 5.2 s | 7.29× | Scalding `Item::Wave` sweeps every active road; wets, reveals, strips armour, ignites, and deals `Water\|Heat` damage island-wide. |
| 1 | Freezer | **Glacier Express** | Drops a hailstorm on the biggest crowd and shatters frozen foes. | 3800 | 5.0 s | 6.07× | Hailstorm freezes & deeply chills the densest cluster (`Iced=2`), then shatters every slowed or frozen rider on the island. |
| 2 | Giant fan | **Eye of the Gale** | A roaring vortex grounds every flyer and flings crowds skyward. | 3800 | 5.0 s | 1.87× | Grounds every flyer on the island, launches twin giant `Item::Tornado` funnels per active road, pushes crowds back, and buffs nearby towers (`High`, `+25%` speed, `+15%` range, `Hurry`). |
| 3 | Lightning | **National Grid** | Chains ten thousand volts across every wet and heavy surfer. | 3900 | 4.6 s | 3.25× | Chains superbolts across the top 10 highest-health/wet targets island-wide, spawns a storm `Item::Cloud`, and gives nearby towers `+25%` speed. |
| 4 | Decoy | **Main Attraction** | Red-carpet stampede: the crowd piles in, burns and drops gold. | 3800 | 4.8 s | 4.04× | Pulls crowds into the focal cluster, holds, weakens (`+35%`), ignites, blasts (`Blow\|Heat`), and marks `+4` bonus XP on drop (when `Pay() > 0`). |
| 5 | Whirlpool | **Bermuda Plughole** | Opens a giant sinkhole that drags crowds down and strips armour. | 3900 | 5.2 s | 5.99× | Giant vortex pulls crowds in, strips armour, wets (`10s`), weakens (`+40%`), and drains non-bosses below `40%` HP in a geyser splash. |
| 6 | Ramp tower | **Grand Stunt Arena** | A squad of flaming buggies leaps the road and bowls the lot over. | 3800 | 4.4 s | 2.60× | Six flaming stunt landings cascade back down the busiest lane, dealing heavy `Blow\|Heat` damage (bonus vs large/bosses), burning, stunning, and pushing. |
| 7 | Lighthouse | **Solar Flare** | Blinds the whole island in white heat. Nowhere left to hide. | 3900 | 5.2 s | 3.44× | Island-wide solar pulse reveals all hidden/boxed riders, weakens (`+35%`), ignites, and scorches flyers/bosses; grants every tower `Sight`, `+20%` range, and `+15%` damage. |
| 8 | Lifeguard | **Coastguard HQ** | Sends out a rescue cutter that clears the lane and mends the tank. | 3800 | 4.8 s | 3.39× | Rescue cutter strikes the furthest-along group on any road (`185` px), throws non-bosses back `260` px, stuns & weakens bosses, grants island-wide `Steady`, and heals `+3` tank lives each evening. |
| 9 | Max Volume | **Festival Stage** | Turns the whole island up to eleven and rattles surfers loose. | 4200 | 5.5 s | 3.71× | Island-wide `+45%` damage, `+35%` speed, and `Steady` aura; periodic bass shockwave strips armour, stuns, weakens, pushes, and grants nearby `Hurry`. |
| 10 | Auntie Ouch | **Headmistress** | Blankets every road in giant armoured urchins that never miss. | 3800 | 4.4 s | 2.06× | Drops 3 supercharged `Item::Sister` urchins ahead of front threats on every active road and fires 10 armour-piercing `Spine` bolts that strip armour and chill. |
| 11 | Sublet | **Grand Landlord** | Collects rent from the biggest foes anywhere with a crushing snap. | 3900 | 4.4 s | 4.22× | Crushes the top 4 highest-health foes/bosses anywhere with `Blow\|Heat` + capped max-HP rent bite + burn + splash, collecting `+10 XP * Pay()` rent on boss hits. |
| 12 | Tank Topps | **World Cup XI** | Signs a whole squad at once, and their tackles hit like trucks. | 3800 | 5.2 s | 6.16× | Signs up to 6 non-bosses at once with full gear (`Team = 1\|2\|4`) and supercharged tackles, and red-cards every active boss (`Blow` + stun + weaken). |
| 13 | Norbert | **Motorway Network** | Sends a convoy of double-deckers roaring up every road at once. | 3800 | 4.6 s | 2.55× | Launches 3 heavy double-decker `Item::Bus` waves up every active road and weakens, chills, and pushes back runners past halfway. |
| 14 | Clamantha | **Central Bank** | Pays a hefty dividend, upgrades a tower free and taxes bosses. | 4000 | 5.5 s | 1.60× | Levies a Wealth Tax on the strongest foe/boss (strips armour, deals capped max-HP damage, adds `+12 XP * Pay()`), keeps `700` credit, gives island-wide `15%` upgrade discount, and pays `+180 XP * Pay()` + 1 free upgrade up to `1,200 XP` every evening. |

---

## 2. How It Was Proven

### 2.1 Zero-Impact Proof (200-Game Checksum Without Legends)

Games that do not build Legends produce **bit-for-bit identical** final states (Wave, State, Life, Coins, Popped, Saved, Charge, Sent, Time, Ledger, Prizes, every Tower's Pos/Type/A/B/Merge/Paid/Kills/Dealt) across 200 games spanning all 13 islands, all 4 difficulties, and bots 0/1/2:

- **Before (unmodified `befa6b4a`):** `200-game baseline checksum: be1ec1700b2b7c32 (wins=140/200)`
- **After (`026fc42e` with `TIDE_NO_LEGENDS=1`):** `200-game baseline checksum: be1ec1700b2b7c32 (wins=140/200)` (`diff -u` empty)

### 2.2 Compiler, Unity-Build Shadow, Rule Checks, and Sanitizer Fuzzing

- **Unity build (`clang++ -std=c++20 -fsyntax-only -Wshadow-all -Werror=shadow-all` across all 12 plain `Tide*.cpp` files):** PASS (0 warnings, MSVC C4456–C4459 clean).
- **`bash harness/tide/check.sh`:**
  ```text
  good  towers
  good  merges
  good  legends
  good  fuzz
  good  level 1: the average robot wins 80% (should be 68 to 92)
  good  level 2: the average robot wins 56% (should be 48 to 76)
  good  level 3: the average robot wins 18% (should be 4 to 30)
  ```
- **Dedicated Legend test suite (`harness/tide/legends.cpp`):** `all legend checks passed` (verifies all 15 metadata/British-spelling/length rules, Medium unaffordability, all negative ascension cases, sacrifice preference, state/Things transfer, 1-per-kind-per-game even after selling, Bank debt credit preservation, and every one of the 15 Legend attacks).
- **ASan + UBSan regression & random fuzz (`g++ -std=c++20 -O2 -g -fsanitize=address,undefined -fno-omit-frame-pointer -pthread -I$S harness/tide/fuzz.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends}.cpp -o /tmp/fuzz_san`):**
  - `/tmp/fuzz_san regress`: `PASS regress:all_15_legends_combat_invariants`, `Regression summary: 0 failures`.
  - `/tmp/fuzz_san 40 1`: `Fuzz summary: 40/40 games passed (10 determinism replays checked, 0 failures)`.

### 2.3 Balance & Storm/Endless Win-Rate Measurements (>= 200 Games Each)

All standard runs below were measured on `026fc42e` (based on `befa6b4a`, with `.62 / .75 / .83` wave health and seeded `Game.Begin`) using:
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/play.cpp \
  $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends}.cpp -o /tmp/play_leg
# 20 games x 12 standard islands = 240 games (all 13 islands = 260 games):
/tmp/play_leg 20 1 1 1 -1 <bot> <level>
```

| Robot | Difficulty | Mode | Games (12 std / all 13) | 12-Island Mean | 12-Island Median | Min / Max (12 std) | Target / Note |
|---|---|---|---:|---:|---:|---:|---|
| Bot 1 (Average) | Medium (L1) | Legends enabled | 240 / 260 | **81.2%** | **85.0%** | 55% / 100% | ~80–82% target; 0 Legends forged on Medium (unaffordable) |
| Bot 1 (Average) | Hard (L2) | Legends enabled | 240 / 260 | **59.6%** | **60.0%** | 40% / 75% | ~62–63% target (`check.sh` band 48–76%) |
| Bot 1 (Average) | Storm (L3) | Legends enabled | 240 / 260 | **18.8%** | **15.0%** | 5% / 45% | ~15% target (`check.sh` band 4–30%) |
| Bot 2 (Careful) | Hard (L2) | Legends enabled | 240 / 260 | **99.6%** | **100.0%** | 95% / 100% | 88–100% target |
| Bot 2 (Careful) | Storm (L3, W50) | No Legends (`TIDE_NO_LEGENDS=1`) | 240 / 260 | 96.2% | 95.0% | 85% / 100% | Standard Storm baseline |
| Bot 2 (Careful) | Storm (L3, W50) | Legends enabled | 240 / 260 | 95.8% | 95.0% | 85% / 100% | Standard Storm with Legend staging from W32 |
| Bot 4 (Planning) | Storm (L3, W50) | No Legends (`TIDE_NO_LEGENDS=1`) | 240 / 260 | 94.2% | 100.0% | 60% / 100% | Standard Storm baseline |
| Bot 4 (Planning) | Storm (L3, W50) | Legends enabled | 240 / 260 | 92.5% | 95.0% | 65% / 100% | Raises worst island (`Slippery Slope` 60% -> 65%) |

#### Storm Endless Comparison (200 Games Each Across All 12 Standard Islands, Waves 1..90)

Measured on seeds `8119..8318` cycling evenly over islands `0..11` on Storm (`L3`) with `Game.Endless = true` after wave 50, capped at wave 90:

| Robot | Mode | Games | Reach Endless (Win W50) | Wave Median / Mean / P90 | Games With >=1 Legend | Avg Legends Forged |
|---|---|---:|---:|---:|---:|---:|
| Bot 2 (Careful) | No Legends (`TIDE_NO_LEGENDS=1`) | 200 | 88.5% | 90 / 82.4 / 90 | 0.0% | 0.00 |
| Bot 2 (Careful) | Legends enabled | 200 | 88.5% | 90 / 82.5 / 90 | **85.5%** | **2.97** |
| Bot 4 (Planning) | No Legends (`TIDE_NO_LEGENDS=1`) | 200 | 95.5% | 90 / 84.1 / 90 | 0.0% | 0.00 |
| Bot 4 (Planning) | Legends enabled | 200 | 95.5% | 90 / **87.4** / 90 | **95.0%** | **5.76** |

Key takeaways:
- **Zero impact on Medium or non-Legend games:** `TIDE_NO_LEGENDS=1` matches unmodified `befa6b4a` bit-for-bit (`be1ec1700b2b7c32`), and Medium total XP (`7,418 XP`) cannot afford any Legend (`>= 8,700 XP`).
- **Built around Legends in Storm & Endless:** Bot 2 forges an average of **2.97 Legends** across 85.5% of Storm Endless games, and Bot 4 forges **5.76 Legends** across 95.0% of games, lifting its mean wave reached on Storm Endless from **84.1 -> 87.4** (+3.3 waves under a 90-wave cap).
- **Every Legend beats its 3 sacrificed towers:** In the Storm wave-50 lab (`harness/tide/legends.cpp` `lab` mode), all 15 Legends out-damage their 3 un-ascended source towers by **1.60× (`Central Bank`, plus economy/free upgrades) to 7.29× (`King Tide`)**.

---

## 3. What Stays Unproven

- **Unreal 3D rendering, UI screens, sound cues, and browser (`tideweb`) display:** Untouched per Rule (7)/(b) (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`, `TideCrew`, `TideMarks`, `TideBook` were not edited).
- **Human play feel & pacing:** Robot builds on Storm and Endless confirm that Legends are affordable and impactful in late games and unreachable on Medium, but live playtesting in Unreal/browser is still needed once the UI button and visuals are wired.
- **Full save/load round-trip of `Structure::bLegend` and `Match::Legends`:** Persistence lives in `TideBoard.cpp` (hands-off), so saving/continuing a match mid-game with a Legend needs the two extra fields serialised there (listed below).

---

## 4. What the Screen Needs

Everything below uses only existing functions, textures, sounds, and 3D models already in the repo. No new art is required.

### 4.1 Functions to Call (`Game/Source/WipeoutBuggy/TideDefense.h` & `TideLegends.h`)

- `bool Game.CanLegend(int Index) const` — true when tower `Index` can ascend right now (step 6 on one side, 2 opposite-side step-5+ peers of the same kind, kind not yet ascended this game, and player can afford `Game.LegendCost(T.Type)`).
- `int Game.LegendCost(int Type) const` — XP fee (`3800..4200`).
- `std::vector<int> Game.LegendSacrifices(int Index) const` — returns the exact 2 tower indices that will be sacrificed (empty if fewer than 2 qualify), so the board can highlight them in gold before clicking Ascend.
- `int Game.Ascend(int Index)` — performs the ascension, returns the Legend tower's new index in `Game.Towers` (or `-1` on failure).
- `int Game.LegendCount() const` — number of Legends forged this match; bitmask is `Game.Legends` (`(Game.Legends >> Type & 1u) != 0`).
- `T.bLegend` — `true` on an ascended Legend tower.
- `Tide::LegendTable[T.Type]` — provides `.Name`, `.Line`, `.Cost`, `.Every`, `.Radius`.

### 4.2 Hands-Off File Changes Needed (File, Line, Behaviour)

1. **Tower card (`Game/Source/WipeoutBuggy/TideCard.cpp`):**
   - **Title & subtitle (`lines 309, 345, 556-557`):** When `T.bLegend` is true, display `Tide::LegendTable[T.Type].Name` as the card title and `Tide::LegendTable[T.Type].Line` as the description (instead of `Kits[T.Type].Name` / `Guides[T.Type].Does`).
   - **Ascend button (right after the Merge button block at `line 432`):** When `!bHero && !bBoth && !T.bLegend && (T.A == Tide::Steps || T.B == Tide::Steps)`:
     - If `(Game.Legends >> T.Type & 1u) != 0`: show disabled plate (`EPlate::Off`) with `"One legend per kind"`.
     - Else: show a `531x54` button (`EPlate::Mustard` when `Game.CanLegend(Selected)`, `EPlate::Off` otherwise):
       - Left label: `FString::Printf(TEXT("Legend  %d XP"), Game.LegendCost(T.Type))`
       - Right label:
         - If `Game.CanLegend(Selected)`: `"Gives up two other step-5 towers"`
         - Else if `Game.LegendSacrifices(Selected).size() < 2`: `"Needs two step-5s on the other path"`
         - Else: `FString::Printf(TEXT("%d XP more"), Game.LegendCost(T.Type) - Game.Coins - Game.Credit())`
     - On click: call `Ascend()` on `FTideBoard` (saves Undo snapshot `Was`, calls `Game.Ascend(Selected)`, updates `Selected`, plays `M.Sound(TEXT("unlock_new"))`, toasts `Tide::LegendTable[Kind].Name`, and calls `Keep()`).
   - **Sacrifice highlight (`TideCard.cpp:524` & `TidePaint.cpp:278`):** When the Legend button is hovered (`M.On("Legend")`), highlight every index in `Game.LegendSacrifices(Selected)` with a spinning gold `P.Star(...)` and Mustard ring (`P.Circle(At, 49, Mustard, 4, Ink)`), exactly like merge partners.
   - **Board label (`TideCard.cpp:532`):** When `A.bLegend`, show `Tide::LegendTable[A.Type].Name` on the pill tag with a gold `P.Star(...)` icon (same style as heroes at `TidePaint.cpp:295`).
2. **Board input & save/load (`Game/Source/WipeoutBuggy/TideBoard.cpp`):**
   - Add `void Ascend(SMenuScreens& M)` beside `Merge()` (`line 661`), using the same `Remember(Was)` / `Tell(...)` / `M.Sound(TEXT("unlock_new"))` / `Keep()` flow as `Fuse` (`lines 612-616`).
   - Serialise `Game.Legends` (one `uint32` bitmask) and `Structure::bLegend` (one bool per tower) in the match save/load helpers so continuing a saved Storm/Endless game keeps Legends intact.
3. **Flat board (`Game/Source/WipeoutBuggy/TidePaint.cpp`):**
   - Around `lines 280-285`: when `A.bLegend`, draw an outer golden ring (`Ring(P, At, 49, Mustard, 6)`), scale portrait `R` to `134.f + A.Kick * 49` (larger than `127.f` merged), and draw existing icon `"crown"` (`P.Image(TEXT("crown"), At + FVector2f(-18, -R - 14), {36, 36})`) above the tower.
4. **3D world (`Game/Source/WipeoutBuggy/TideCrew.cpp` & `TideMarks.cpp`):**
   - `TideCrew.cpp:209` (`Enlarge`): add a tag `"TideLegend"` on ascended `ATowerActor`s and scale by `1.22f * TowerSize` (larger than step 6's `1.15f`), plus confetti burst (`Round->Effects->Confetti(...)`) on transition to `S.bLegend`.
   - `TideMarks.cpp` (`Stage`): when `S.bLegend`, draw the stage disc and rotating crown in `TideGold` (`FLinearColor(1.f, .5f, .03f)`) with glow `0.8f`.
5. **The Book (`Game/Source/WipeoutBuggy/TideBook.cpp`):**
   - Add a 4th chapter `"Legends"` (`15` entries, tracked via a 15-bit `Forged` mask saved alongside `Glued`), showing `TideArt::Art(Entry, 6, 0)` with a `"crown"` badge, `LegendTable[Entry].Name`, `LegendTable[Entry].Line`, and locked hint `"Step 6 plus two step-5s on the other path"`.

### 4.3 Existing Pictures, Models, and Sounds Used

- **2D Tower Portraits (already in repo via `TideArt::Art`):** `<Kits[Type].Art>-a6` or `<Kits[Type].Art>-b6` (all 15 exist: `cannon`, `freezer`, `gusto`, `livewire`, `decoy`, `whirlpool`, `ramp`, `lighthouse`, `lifeguard`, `max`, `ouch`, `sublet`, `topps`, `norbert`, `clamantha`).
- **2D Badge Icon (already in repo, used by `Rewards[9]` in `TideRules.cpp:53`):** `"crown"` (plus `Sign::FPainter::Star` and `EPlate::Mustard`).
- **3D Models (already in repo via `TideCrew.cpp:34` `TideTowerNames[Kinds]`):** `WaterCannon`, `Freezer`, `GiantFan`, `LightningTower`, `Decoy`, `Whirlpool`, `RampTower`, `Lighthouse`, `LifeguardPost`, `MaxVolume`, `AuntieOuch`, `Sublet`, `TankTopps`, `Norbert`, `Clamantha` (step-6 mesh, scaled `1.22x` on a glowing `TideGold` stage via `FTideMarks::Stage`).
- **Sound Cue (already in repo, used by `Fuse` in `TideBoard.cpp:616`):** `TEXT("unlock_new")`.
