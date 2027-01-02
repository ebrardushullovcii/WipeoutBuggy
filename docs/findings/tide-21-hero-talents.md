# Tower Defense — Hero Talents (Job 21)

- **Branch:** `tide-jobs/21-hero-talents-vm11`
- **Start commit (`origin/claude/project-thread-u5ix0m`):** `befa6b4a191a19e3554555e643a7f99d4d38531d`
- **Final code commit:** `e572a32b` (this summary follows in its own commit)
- **Merge note:** The initial three commits (`4577c091`, `e0f02088`, `e814fd66`) were already merged into `claude/project-thread-u5ix0m` at `46a4773b`. Three follow-up commits on this branch (`9514c3ef`, `660f5531`, `e572a32b`) add level-3 talent balance tuning, remove bot-skill selection skew so all 27 tiers stay under 65% win-share, and **fix a Hitchhiker soft-lock bug in Kevin's Level 6 `Read the manual` talent** (which previously zeroed `U.Rides` directly instead of building `U.Shakes`, causing a Hitchhiker to re-board endlessly).

## 1. Build & Verification Commands

```sh
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/talents.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Talents,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/talents
g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/play.cpp    $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Talents,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/play
g++ -std=c++20 -O2 -g -fsanitize=address,undefined -fno-omit-frame-pointer -pthread -Wshadow -I$S harness/tide/fuzz.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Talents,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/fuzz
/tmp/talents                 # all 54 talent checks passed
/tmp/talents rates 200 -1 2  # 200 games/hero (1,800 Hard games); 0/27 tiers over 65% win-share
/tmp/fuzz 200 1              # 200/200 ASan+UBSan games passed (50 determinism replays, 0 failures)
bash harness/tide/check.sh   # towers, merges, talents, fuzz, levels 1-3 all good
```

## 2. What Changed

1. **`4577c091` — New talent definitions and simulation logic (`Game/Source/WipeoutBuggy/TideTalents.h`, `TideTalents.cpp`)**
   - Added 54 playstyle-changing talents: 9 heroes (including unique intern talents for Kevin) × 3 tiers (levels 3, 6, 9) × 2 choices each.
   - Every Level 3 pair offers a real playstyle split (active driving/ramming/crate-fetching vs parked aura/tower-support); Level 6 reshapes the hero's primary attack or ramming loop; Level 9 reshapes one of the hero's two active tricks (or Kevin's role-switching cadence).
   - All player-facing texts are short, plain, funny British English (`armour`, `snowplough`, `harbour`, `neighbours`; every name ≤ 22 chars, every line ≤ 68 chars).
2. **`e0f02088` — Minimal hooks in shared files & build-line updates**
   - Added `int Talent[3] = { -1, -1, -1 }`, `float TalentClock = 0`, `HasAnyTalent()` to `Tide::Structure`, plus `TalentWaiting()`, `PickTalent()`, `HasTalent()`, `TalentChoice()`, and `bool bAnyTalent = false` to `Tide::Match` in `Game/Source/WipeoutBuggy/TideDefense.h`.
   - Guarded every hook call in `TideHeroes.cpp` (`Unpack`, `Drive`, `Shine`, `Encore`) and `TideAttack.cpp` (`Hurt`, `Support`, `Evening`) with `if (bAnyTalent)` so games without talents execute the exact untouched baseline path.
   - Added `TideTalents.cpp` to every `Tide{...}.cpp` build line in `docs/tower-defense.md` and `harness/tide/` (including `harness/tide/check.sh`).
3. **`e814fd66` — Unit suite, pick-rate audit, robot usage, and fuzzer coverage**
   - Added `harness/tide/talents.cpp` (54 individual talent effect tests, API validation, British spelling/length checks, `rates` pick/win-share auditor, and `checksum` verifier).
   - Updated `harness/tide/play.cpp` so robots pick talents when `Game.TalentWaiting() >= 0` (with `TIDE_NO_TALENTS=1` opt-out for A/B checks) and adapt driving vs parking to their Level 3 talent; kept `Game.Begin(..., Seed)` unchanged.
   - Updated `harness/tide/fuzz.cpp` to hash `T.Talent[0..2]` and `T.TalentClock`, verify talent invariants, and fuzz legal & illegal `PickTalent()` calls.
   - Added `talents` to `harness/tide/check.sh`.
4. **`9514c3ef` — Level 3 balance tuning for Nana Nitro and Pinchy (`TideTalents.cpp`)**
   - Initial 1,800-game Hard audit showed 25/27 tiers under 65% win-share, with two Level 3 driving choices just above 65% (`Nana Heavy shopping` 65.5%, `Pinchy Sideways scuttle` 66.5%).
   - Strengthened `Front porch` (Nana L3-1: aura radius `max(Reach, PitReach)`, boss/large bonus `1.12x -> 1.18x`) and `Ambush claw` (Pinchy L3-1: parked reach `+15%`), and slightly trimmed `Heavy shopping` splash (`0.40x -> 0.30x`) and `Sideways scuttle` speed (`1.25x -> 1.20x`).
5. **`660f5531` — Robot talent-picking & average-bot fairness (`harness/tide/play.cpp`, `talents.cpp`)**
   - Kept average robot (`bot 1`) parked as on `befa6b4a` (turning `bot 1` into an auto-rammer had inflated Hard/Storm win rates by +15–24pp independent of talents) and removed the `Skill`-based skew in `ChooseTalent(0)` so both L3 playstyles are evaluated cleanly across bots.
6. **`e572a32b` — Bug fix: Kevin L6-1 `Read the manual` Hitchhiker re-board loop (`TideTalents.cpp`, `talents.cpp`)**
   - Caught by the 200-game careful Hard sweep (`stuck: island 1 wave 19, Hitchhiker age 398`): zeroing `U.Rides = 0` directly in `TalentStep` bypassed `Match::Hunt`'s `-8s` re-board cooldown, letting a Hitchhiker re-board endlessly while driving below 240 px/s.
   - Fixed by building `U.Shakes += 2.5f * Dt` while driving at `>= 120` px/s so `Match::Hunt` performs its normal throw-off (with `-8s` cooldown, road placement, splash damage, and `Cue::Board`), and added a unit regression check in `harness/tide/talents.cpp`.

## 3. Rule (c) Proof — Games Without Talents Are Bit-For-Bit Identical

Measured over 200 untalented games across all 13 islands and all 9 heroes (`-std=c++20 -O3 -march=native -ffp-contract=off`):

- **Before (`befa6b4a`):** `CHECKSUM_200=c4a8a0b2f000ad60 won=152/200`
- **After (`e572a32b`):**  `CHECKSUM_200=c4a8a0b2f000ad60 won=152/200` (exact match, diff empty)

## 4. Rule (d) Proof — 200-Game Balance Before vs After

Command (run against clean `befa6b4a` baseline binary and final `e572a32b` binary, 200 games per island × 13 islands = 2,600 games per row):

```sh
./play 200 1 1 1 -1 <bot> <level>
```

| Bot & Level | Before (`befa6b4a`) Med13 / Mean12 (Min–Max) | After (`e572a32b` with talents) Med13 / Mean12 (Min–Max) | Delta (Mean12) |
|---|---|---|---|
| Average (`bot 1`), Medium (`level 1`) | 91.0% / 87.3% (76%–95%) | 91.0% / 90.1% (76%–97%) | +2.8 pp |
| Average (`bot 1`), Hard (`level 2`) | 68.0% / 66.1% (47%–79%) | 74.0% / 73.1% (60%–84%) | +7.0 pp |
| Average (`bot 1`), Storm (`level 3`) | 25.0% / 23.4% (11%–58%) | 29.0% / 29.4% (18%–68%) | +6.0 pp |
| Careful (`bot 2`), Hard (`level 2`) | 98.0% / 97.6% (90%–100%) | 99.0% / 98.0% (94%–100%) | +0.4 pp |

- All three average-bot difficulty means stay inside `harness/tide/check.sh` limits (`68–92%`, `48–76%`, `4–30%`).
- **Balance observation:** Hero talents intentionally add genuine mid/late-game tools, lifting average-bot Hard by +7.0 pp and Storm by +6.0 pp (where heroes reach Level 9 for waves 25–50). Once talent screens are wired in, if Storm feels slightly forgiving near 29%, bumping Storm wave health slightly (e.g. `0.83 -> 0.85`) or trimming Level 9 cooldown refunds is cleaner than gutting talent mechanics.

## 5. All 54 Hero Talents & Win-Share Audit (≤ 65% Check)

Measured with `/tmp/talents rates 200 -1 2` (200 Hard games per hero = 1,800 games, alternating `bot 1` and `bot 2` across all 13 islands):

- **Result:** **0 / 27 tiers over 65% win-share** (range **37.3% – 62.7%**, every single talent viable).

| Hero | Tier | # | Name | Art (existing repo icon) | Text (British English) | Picks | Win Rate | Share of Wins |
|---|---|---|---|---|---|---:|---:|---:|
| Nana Nitro | L3 | 0 | **Heavy shopping** | `part-armor` | Ramming drops a heavy bag that stuns surfers nearby. | 113 | 92.0% | 60.1% |
| Nana Nitro | L3 | 1 | **Front porch** | `repair` | Parked, Nana guards nearby towers from sleep and bosses. | 87 | 79.3% | 39.9% |
| Nana Nitro | L6 | 0 | **Brick inside** | `critical-hits` | Every fourth swing cracks armour and sends them flying. | 94 | 90.4% | 49.1% |
| Nana Nitro | L6 | 1 | **Spare handbag** | `more-at-once` | Flings a second bag at the surfer closest to the tank. | 102 | 86.3% | 50.9% |
| Nana Nitro | L9 | 0 | **Tea break** | `faster-firing` | Full throttle wakes every tower and opens suitcases. | 89 | 92.1% | 47.4% |
| Nana Nitro | L9 | 1 | **Clear the aisle** | `bounce` | What's in that bag? fills boost and speeds up ramming. | 97 | 93.8% | 52.6% |
| DJ Coconut | L3 | 0 | **Sound system** | `loud-speakers` | Opening a crate makes nearby surfers dance and weaken. | 98 | 81.6% | 47.6% |
| DJ Coconut | L3 | 1 | **Request line** | `bigger-area` | Parked, nearby towers reach further and spot boxes. | 102 | 86.3% | 52.4% |
| DJ Coconut | L6 | 0 | **Double bass** | `chain-reaction` | Coconuts bounce to a second surfer and chill them. | 94 | 89.4% | 50.0% |
| DJ Coconut | L6 | 1 | **Syncopation** | `xp-star` | Ramming builds a groove that hurries towers you pass. | 99 | 84.8% | 50.0% |
| DJ Coconut | L9 | 0 | **Crowd surf** | `personal-wave` | Drop the beat shoves dancing surfers back and pops rings. | 106 | 88.7% | 56.0% |
| DJ Coconut | L9 | 1 | **Afterparty** | `longer-lasting` | Encore charges a third of the Backwash and returns sooner. | 79 | 93.7% | 44.0% |
| Captain Crumbs | L3 | 0 | **Gull courier** | `chest` | His gull swoops out to grab crates within double reach. | 93 | 95.7% | 49.2% |
| Captain Crumbs | L3 | 1 | **Breadcrumb trail** | `snacks` | Rammed surfers weaken and pay 1 XP more when beaten. | 107 | 86.0% | 50.8% |
| Captain Crumbs | L6 | 0 | **Swoop and steal** | `golden-duck` | Gull pecks pop swim rings and chip off surfer armour. | 81 | 90.1% | 40.3% |
| Captain Crumbs | L6 | 1 | **Flock call** | `air-time` | Pecks up to five targets and hits flyers much harder. | 114 | 94.7% | 59.7% |
| Captain Crumbs | L9 | 0 | **All you can eat** | `magnet` | Snack time drops a crate and speeds up gull pecks. | 73 | 97.3% | 39.2% |
| Captain Crumbs | L9 | 1 | **Harbour raid** | `tsunami` | Seagull swarm soaks everyone and drives flyers back. | 118 | 93.2% | 60.8% |
| Professor Puddle | L3 | 0 | **Splash zone** | `wet-socks` | Driving leaves puddles that soak and chill the road. | 83 | 90.4% | 41.0% |
| Professor Puddle | L3 | 1 | **Lab assistant** | `garage-bolt` | Parked, nearby towers soak every surfer they hit. | 117 | 92.3% | 59.0% |
| Professor Puddle | L6 | 0 | **Double suds** | `bigger-area` | Every second bubble bursts twice and holds the crowd. | 112 | 90.2% | 55.2% |
| Professor Puddle | L6 | 1 | **Acid rain** | `critical-hits` | Bubbles strip armour and leave soaked surfers fragile. | 86 | 95.3% | 44.8% |
| Professor Puddle | L9 | 0 | **Pop and splash** | `chain-reaction` | Bubble trouble bursts around each trapped surfer. | 91 | 94.5% | 47.0% |
| Professor Puddle | L9 | 1 | **Extra credit** | `personal-wave` | Pop quiz charges the Backwash and shoves the road back. | 102 | 95.1% | 53.0% |
| Pinchy | L3 | 0 | **Sideways scuttle** | `part-tires` | Drives faster; rams pierce armour and charge big pinches. | 104 | 86.5% | 53.6% |
| Pinchy | L3 | 1 | **Ambush claw** | `cactus-hug` | Parked, every fourth pinch is big and breaks boss moves. | 96 | 81.2% | 46.4% |
| Pinchy | L6 | 0 | **Clean clip** | `hot-potato` | Big pinches finish surfers under a quarter health. | 122 | 84.4% | 61.3% |
| Pinchy | L6 | 1 | **Two claws** | `more-at-once` | Pinches a second surfer beside the first, chipping armour. | 77 | 84.4% | 38.7% |
| Pinchy | L9 | 0 | **Boss cracker** | `crown` | Big pinch breaks boss wind-ups and leaves them dazed. | 82 | 84.1% | 41.1% |
| Pinchy | L9 | 1 | **Pinch parade** | `faster-firing` | Snip snap splashes onto neighbours around each pinch. | 111 | 89.2% | 58.9% |
| Brrnard | L3 | 0 | **Snowplough** | `frost-exhaust` | Ramming freezes surfers solid and leaves them brittle. | 104 | 85.6% | 50.9% |
| Brrnard | L3 | 1 | **Cool head** | `ice-crack` | Parked, nearby towers hit slowed and frozen surfers harder. | 96 | 89.6% | 49.1% |
| Brrnard | L6 | 0 | **Deep freeze** | `longer-lasting` | Every third breath freezes the front surfer solid. | 104 | 87.5% | 52.0% |
| Brrnard | L6 | 1 | **Frostbite** | `critical-hits` | Breath strips armour and weakens everyone it chills. | 92 | 91.3% | 48.0% |
| Brrnard | L9 | 0 | **Shatter snap** | `chain-reaction` | Cold snap makes frozen surfers burst when beaten. | 103 | 94.2% | 55.4% |
| Brrnard | L9 | 1 | **Snowball fight** | `king-of-the-sandcastle` | Snowed in puts down tougher snowmen across every road. | 85 | 91.8% | 44.6% |
| Scaredy Crow | L3 | 0 | **Scarecrow sprint** | `air-time` | Ramming startles nearby surfers back and pops swim rings. | 102 | 86.3% | 52.1% |
| Scaredy Crow | L3 | 1 | **Lookout post** | `show-off` | Parked, spots hidden boxes for nearby towers and shoots far. | 98 | 82.7% | 47.9% |
| Scaredy Crow | L6 | 0 | **Jump scare** | `bounce` | Startled surfers drop armour and weaken; third shot holds. | 81 | 84.0% | 40.2% |
| Scaredy Crow | L6 | 1 | **Crow flock** | `more-at-once` | Grounds flyers, hits them harder and reaches further. | 119 | 84.9% | 59.8% |
| Scaredy Crow | L9 | 0 | **Double take** | `personal-wave` | Boo! breaks boss wind-ups in reach and cools down sooner. | 70 | 90.0% | 37.3% |
| Scaredy Crow | L9 | 1 | **Ghost story** | `last-stand` | Haunted beach leaves everyone chilled and weakened after. | 122 | 86.9% | 62.7% |
| Auntie Gravity | L3 | 0 | **Orbit drive** | `magnet` | Driving pulls nearby surfers back and grounds flyers. | 103 | 89.3% | 52.9% |
| Auntie Gravity | L3 | 1 | **Heavy aura** | `part-armor` | Parked, nearby towers hit flyers harder and chill big ones. | 97 | 84.5% | 47.1% |
| Auntie Gravity | L6 | 0 | **Falling apples** | `critical-hits` | Grounded flyers and big surfers take a heavy extra slam. | 114 | 90.4% | 59.2% |
| Auntie Gravity | L6 | 1 | **Static cling** | `chain-reaction` | Shock arcs from her target onto three nearby surfers. | 84 | 84.5% | 40.8% |
| Auntie Gravity | L9 | 0 | **Lead boots** | `part-suspension` | Heavy feet holds surfers still and cools down sooner. | 114 | 93.9% | 61.5% |
| Auntie Gravity | L9 | 1 | **Hard landing** | `grudge` | Zero gravity halves armour, breaks stunts and doubles bosses. | 75 | 89.3% | 38.5% |
| Kevin the intern | L3 | 0 | **Coffee run** | `snacks` | Drives faster and every crate pays bonus XP or Backwash. | 108 | 81.5% | 52.4% |
| Kevin the intern | L3 | 1 | **Shadowing** | `show-off` | Parked beside a tower, copies sight and air and helps it. | 92 | 87.0% | 47.6% |
| Kevin the intern | L6 | 0 | **Borrowed notes** | `lucky` | Every fifth shot adds a trick borrowed from another hero. | 94 | 88.3% | 49.4% |
| Kevin the intern | L6 | 1 | **Read the manual** | `xp-star` | Ramming teaches Kevin faster and shakes off hitchhikers. | 104 | 81.7% | 50.6% |
| Kevin the intern | L9 | 0 | **Temp cover** | `faster-firing` | Using either trick shaves a quarter off the other's wait. | 100 | 87.0% | 51.8% |
| Kevin the intern | L9 | 1 | **Promoted!** | `crown` | Copies a fresh hero after every wave and trims both waits. | 88 | 92.0% | 48.2% |

## 6. Verification & What Stays Unproven

### Proven
- **`harness/tide/towers`:** `all checks passed` (0 `-Wshadow` warnings).
- **`harness/tide/merges`:** `all merge checks passed`.
- **`harness/tide/talents`:** `all 54 talent checks passed` (every single talent tested for measurable gameplay change vs untalented, API validation, British spelling/length, plus Kevin L6-1 Hitchhiker shake-off regression).
- **`harness/tide/fuzz` (ASan + UBSan):** `200/200 games passed (50 determinism replays checked, 0 failures)` with talent picking, invariant checks, and state hashing active.
- **`bash harness/tide/check.sh`:** all checks `good` (`towers`, `merges`, `talents`, `fuzz`, levels 1–3).
- **200-game untalented determinism checksum:** identical before and after (`c4a8a0b2f000ad60`, 152/200).
- **54-talent win-share audit:** 1,800 Hard games, `0/27` tiers over 65% win-share (max 62.7%).

### Unproven
- Unreal Engine 3D rendering, Slate UI layout, audio cues, gamepad/touch navigation, and mid-game save/load round-trip in `TideBoard` / `TideShelf` / `TideCard` (all Rule 7 / Rule (b) hands-off files were left untouched).

## 7. What the Screen Needs

All rules live in `TideTalents.h` / `TideTalents.cpp` and `Tide::Match`. None of `TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, or `TideLand` were edited. To hook up the UI:

### 1. Functions to call on `Tide::Match` and `Tide::`
- Include `#include "TideTalents.h"`.
- `int Tier = Game.TalentWaiting();` — returns `0`, `1`, or `2` (for Levels 3, 6, 9) while the hired hero has an unpicked talent, or `-1` when nothing is waiting (or no hero / finished).
- `const Tide::TalentInfo& Info = Tide::TalentOf(Hero.Star, Tier, Choice);` — returns `{ Name, Art, Line }` for `Choice` in `{ 0, 1 }`.
- `Game.PickTalent(Tier, Choice)` — applies the chosen talent, refreshes `Support()`, emits `Cue::Build` at the hero, and returns `true`.
- `Game.HasTalent(Tier, Choice)` / `Game.TalentChoice(Tier)` — query the hero's picked talents for badges on the hero card.
- `Tide::TalentLevels[Tier]` — returns `3`, `6`, or `9`.

### 2. Choosing screen — reuse `FTideBoard::Hand(...)` (`TideShelf.cpp:247-279`)
- `FTideBoard::Hand` already lays out 2 to 4 cards (`FOffer { Art, Name, Line, Tag }`) with keyboard shortcuts (`Slot1`/`Slot2`), gamepad focus, and pop-in animation (`Age`).
- **When to show:** In `FTideBoard::Update` (`TideBoard.cpp:473-475`) and `FTideBoard::Paint`, pause the board whenever `Game.Choosing() || Game.TalentWaiting() >= 0` (let Prizes go first if both trigger on the same wave clear, then Talents). Use the same `Dealt` guard (`>= 0.35f`) so a key held during the wave does not accidentally pick a talent.
- **Heading & sub-line:**
  - `Head`: `FString::Printf(TEXT("%s — Level %d!"), UTF8_TO_TCHAR(Tide::Cast[Hero.Star].Name), Tide::TalentLevels[Tier])`
  - `Under`: `TEXT("Pick a talent. It changes how this driver plays for the rest of the game.")`
- **Offers (2 cards):** For `Choice = 0, 1`, pass `FOffer{ UTF8_TO_TCHAR(Info.Art), UTF8_TO_TCHAR(Info.Name), UTF8_TO_TCHAR(Info.Line), FString() }`.
- **Callback (`Take(int I)`):** Call `if (Game.PickTalent(Tier, I)) { Undone.Reset(); Play(M, TEXT("loot_choose"), 3, .8f); Tell(FString::Printf(TEXT("%s!"), UTF8_TO_TCHAR(Info.Name))); Delay = FMath::Max(Delay, 2.f); Keep(); }`
- **Keys (`TideBoard.cpp:706`):** Mirror the `Game.Choosing()` shortcut handler for `Game.TalentWaiting() >= 0` (`Slot1`/`Slot2`, `1`/`2`).

### 3. Hero card badges (`TideCard.cpp:319-342`)
- Right after the two trick plates (`Down += 318;` at line 341), draw a compact row of 3 talent slots (`Tier = 0, 1, 2`):
  - If `T.Talent[Tier] >= 0`: show `TalentOf(T.Star, Tier, T.Talent[Tier]).Art` icon + short `Name` (hover/tooltip shows `Line`).
  - Else if `T.Level >= Tide::TalentLevels[Tier]`: highlight a Mustard `"Pick L%d"` button that opens the `Hand(...)` overlay.
  - Else: faded lock badge `"Level %d"`.

### 4. Save / Resume (`TideBoard.cpp:156` & `215`)
- In `FTideBoard::Keep()` (`TideBoard.cpp:156`), append `T.Talent[0], T.Talent[1], T.Talent[2]` to the tower CSV record (3 extra ints after `T.Goal[1]`).
- In `FTideBoard::Resume()` (`TideBoard.cpp:215`), if `Of.Num() >= 23`, restore `for (int K = 0; K < 3; ++K) if (const int C = K_fn(20 + K); C >= 0 && C < 2) Game.PickTalent(K, C);` (calling `PickTalent` sets `bAnyTalent = true` and refreshes `Support()` automatically; older saves with `Of.Num() == 20` stay backward-compatible with `-1, -1, -1`).

### 5. F1 test menu (`TideBoard.cpp:783`)
- The existing `"Hero up three levels"` action (`TideBoard.cpp:783`) already unlocks talent tiers immediately during play (`1 -> 4 -> 7 -> 10`).
- Add one companion action right below line 783 so the owner can try alternate builds on the fly without restarting:
  ```cpp
  P.Action(TEXT("Reset hero talents"), [] {
      if (auto* B = Live) if (const int H = B->Game.Hired(); H >= 0) {
          for (int& C : B->Game.Towers[H].Talent) C = -1;
          B->Game.Support();
      }
  });
  ```

### 6. Icons & Models Used
- **Models:** None added; every talent reuses existing hero/car models and existing `Tide::Cue` effects (`Cue::Blast`, `Cue::Shot`, `Cue::Horn`, `Cue::Splash`, `Cue::Build`).
- **Icons (all 32 unique `Art` names verified in the repo):**
  - Already in `TideRules.cpp` / `TideTowers.cpp` / `art/screens/unreal/icons/`: `air-time`, `bigger-area`, `chain-reaction`, `chest`, `critical-hits`, `crown`, `faster-firing`, `frost-exhaust`, `garage-bolt`, `golden-duck`, `hot-potato`, `ice-crack`, `king-of-the-sandcastle`, `last-stand`, `longer-lasting`, `loud-speakers`, `lucky`, `magnet`, `more-at-once`, `part-armor`, `part-suspension`, `part-tires`, `personal-wave`, `repair`, `show-off`, `snacks`, `tsunami`, `wet-socks`, `xp-star`.
  - In `art/icons/` & `art/screens/img/icons/` (verify imported into UI texture table if not already): `bounce`, `cactus-hug`, `grudge`.
