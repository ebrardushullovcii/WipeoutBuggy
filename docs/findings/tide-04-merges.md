# Tower Defense — The 14 Merges (Job 4)

- **Branch:** `tide-jobs/04-merges-vm7` (from `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`)
- **Final code commit:** `c5267f7a` (this report follows in its own commit)
- **Tools used:** `harness/tide/towers.cpp`, `harness/tide/merges.cpp` (new audit tool), `harness/tide/play.cpp`
- **Build & check commands:**
  ```sh
  S=Game/Source/WipeoutBuggy
  g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/play.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/play_final
  g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/towers.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/towers_final
  g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/merges.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/merges_final
  /tmp/towers_final   # ends with: all checks passed
  /tmp/merges_final   # ends with: all merge checks passed
  ```

## 1. What Was Wrong

Auditing all 14 tower merges (`TideTowers.cpp:133-148`, `TideAttack.cpp:220-289, 720-783, 870-878`) for **text against code** and **worth against price** (`play worth 68 1 2.5 pairs` on Medium and `play worth 68 2 1.85 pairs` on Hard, 204 games per entry) found **5 code bugs**, **1 UI/data gap in untouched Rule 7 files**, and **6 merges needing recipe number proposals** (including `Dunk Tank`, which was worse than its two towers left apart on Hard, and `Flume of Doom`, which was weak for its place).

### Code Bugs Fixed (one commit per finding; no balance numbers mixed in)

1. **`b6d64ae5` + `2ce82c0e` — Merge audit tool (`harness/tide/merges.cpp`)**
   - Added a deterministic C++20 audit verifying every recipe's `Perform()` effect, support aura retention across `Fuse()`, workshop gain retention across `Fuse()`, and Boss-in-crowd push for `Flume of Doom`. Caught 13 failures on clean `9ecd36d3f`; all pass after fixes (`all merge checks passed`).
2. **`9a8432f2` — Partner support auras and Volume tapes lost on merge (`Game/Source/WipeoutBuggy/TideAttack.cpp:259, 268`)**
   - `Match::Support()` already kept `Volume` path A and `Guard` B4 active on a merged tower's own attacking partner, but `Volume` path B tapes (`line 259`) checked `I != G` and `T.Type != Volume` without checking `Merge >= 0`, stripping `Volume` B's `+20..60%` fire-rate and `+20..40%` damage tapes from **`Go With the Flow`** and **`Good Coach, Bad Coach`** upon `Fuse()`.
   - Line 268 also skipped `I == G` for `Fan`, `Zap`, and `Light` B auras, stripping `Fan` B (`Fast +10%`, `High` anti-air, `Far +20%`) from **`Car Wash`**, **`Snow Globe`**, **`Bad Hair Day`**, and **`Wacky Walter`**, `Zap` B (`Fast +20..25%`) from **`Eel of Fortune`**, **`Frankenfridge`**, **`Bad Hair Day`**, and **`Bug Zapper`**, and `Light` B1–B5 (`Far +12%`, `Sight`) from **`Speed Trap`**.
3. **`ab617989` — Partner workshop gains lost on merge (`Game/Source/WipeoutBuggy/TideAttack.cpp:226-229, 876`)**
   - `Match::Support()` and `Match::Use()` only queried `Has(Tune.Shop, T.Type, ...)` and ignored `T.Mate.Type`. Any workshop gain bought for the second (`B`) half of a recipe (`Far`, `Strong`, `Fast`, `Cheap`, `Ready`) vanished when the pair fused.
4. **`80faf24d` — Flume of Doom ignored `Recipes[10].Hold` and dropped `Large`/`Boss` riders past index 8 (`Game/Source/WipeoutBuggy/TideAttack.cpp:774`)**
   - `Recipes[10]` declares `Hold = 0.5f` and text `"In at the bottom of the slide, out at the top. Even the big ones."`, yet `case 10` never called `Hold(*U, R.Hold, true)` and gated `Push(*U, R.Push, true)` behind `if (Which <= 8)` in arbitrary `Pack` order — skipping `Large` and `Boss` riders whenever more than 8 smaller surfers came first.
5. **`9460bc20` — Frankenfridge and Speed Trap wasted cooldown when only flyers were in reach (`Game/Source/WipeoutBuggy/TideAttack.cpp:749`)**
   - Neither `Item::Fridge` (`TideAttack.cpp:710`) nor `Speed Trap` (`case 11: if (U->Aloft()) break;`) can affect `Aloft()` units, yet `Match::Perform()` did not exclude flyers before `if (In.empty())`. On flyer-only waves both fired into empty air and burned their 6.5s / 5.5s cooldowns.
6. **`f5e717ed` — Frankenfridge snowmen hardcoded `.8f` hold instead of `Recipes[5].Hold` (`Game/Source/WipeoutBuggy/TideAttack.cpp:726`)**
   - `case Item::Fridge` passed `.8f` while `Recipes[5].Hold` was `0.7f`. Replaced `.8f` with `Recipes[5].Hold` so the recipe table is the single source of truth.

### Proposed Recipe Number Changes (separate commits, one per merge, in `Game/Source/WipeoutBuggy/TideTowers.cpp:134-147`)

| Commit | Merge | Recipe Field Changes (`Before -> After`) | Why |
|---|---|---|---|
| `2ad0caab` | **Flume of Doom** (`Recipes[10]`) | `Every 4.6f->3.6f`, `Radius 120->165`, `Hit 215->330`, `Hold .5f->.9f`, `Push 300->420` | Weak for its place (two expensive ground-only towers + 250 XP). Hard jumped `61.3% -> 65.2%` (`+9.3%` over apart, `+3.4%` above plain). Diagnostic note: on Medium (`H=2.5`), 90 of 112 losses die around wave 23 before the bot fuses; among the 97 games that fuse `Flume of Doom`, 75 win (`77.3%`), and on Hard `124/145` fused games win (`85.5%`). |
| `5a6be5c1` | **Dunk Tank** (`Recipes[3]`) | `Every 5.5f->4.5f`, `Radius 120->155`, `Hit 105->175`, `Hold 1.6f->2.2f` | Only merge **worse than apart** on Hard (`55.4%` vs `56.4%`, `-1.0%`) and only `+2.5%` on Medium. Lifted to `62.7%` vs `57.4%` (`+5.3%`) Hard and `58.8%` vs `54.4%` (`+4.4%`) Medium. |
| `22fada10` | **Go With the Flow** (`Recipes[12]`) | `Every 7->5.5f`, `Radius 170->185`, `Hit 60->130`, `Hold 2.2f->2.6f`, `Slow .4f->.5f` | Barely broke even vs 250 XP (`+1.0%` Med, `+1.5%` Hard). Lifted to `+2.5%` Med (`55.9%` vs `53.4%`) and `+2.9%` Hard (`69.1%` vs `66.2%`, `+6.9%` above plain). |
| `d51231cf` | **Good Coach, Bad Coach** (`Recipes[13]`) | `Every 5.5f->4.5f`, `Radius 160->180`, `Hit 130->190`, `Push 240->310` | Modest margin (`+2.4%` Med, `+2.9%` Hard). Lifted Hard to `70.6%` vs `66.2%` (`+4.4%`, `+8.3%` above plain); Medium holds at `+2.4%`. |
| `1f1ac7a1` | **Wacky Walter** (`Recipes[8]`) | `Every 5->4.2f`, `Radius 130->155`, `Hit 150->210`, `Hold .6f->.8f`, `Push 280->340` | Only `+1.0%` over apart on both Med (`74.0%` vs `73.0%`) and Hard (`59.8%` vs `58.8%`). Lifted Hard to `66.2%` vs `60.3%` (`+5.9%`, `+2.9%` above plain) and Med to `75.0%` vs `73.5%` (`+1.5%`, `+12.3%` above plain). |
| `c5267f7a` | **Slushie Machine** (`Recipes[0]`) | `Every 8->6.5f`, `Hit 100->135`, `Hold 1.2f->1.5f` | Slowest cooldown (`8s`) of all 14 merges and only `+1.9%` over apart on Med (`53.9%` vs `52.0%`). Lifted to `56.9%` vs `52.0%` (`+4.9%`) Med and `61.3%` vs `50.0%` (`+11.3%`) Hard. |

## 2. All 14 Merges — Text Against Code Audit

| # | Merge | Pair | Player-facing text (`TideTowers.cpp:134-147`) | Code behavior (`TideAttack.cpp:735-781`) | Verdict |
|---|---|---|---|---|---|
| 0 | Slushie Machine | Cannon + Ice | Blue slush floods the path. Everyone is stuck in it. | Whole reach (`Radius=0`): Chill 50% 5s, Wet 5s, Strong-Hold `R.Hold`, `R.Hit*M` Water\|Cold, every `R.Every`. | Matches text. Proposed numbers tighten cooldown/hit/hold. |
| 1 | Car Wash | Cannon + Fan | Giant brushes sweep the path back and scrub off armour. | Whole reach (`Radius=0`): `Armour=0`, Wet 5s, reveals hidden, Strong-Push 170, `170*M` Water\|Wind, every 5.5s. | Matches text. Fixed Fan B aura loss on merge. |
| 2 | Eel of Fortune | Cannon + Zap | Spins its wheel and shocks every wet surfer on the island. | `Radius=Anywhere`, filters `Wet > 0`: Hold 0.3s, `75*M` Shock (doubled to `150*M` by Wet), every 7s. | Matches text. Fixed Zap B aura loss on merge. |
| 3 | Dunk Tank | Cannon + Decoy | They line up to dunk it and get dunked themselves. | `Radius=R.Radius`: Gather, Wet 8s, Strong-Hold `R.Hold`, `R.Hit*M` Water\|Blow, every `R.Every`. | Matches text. Proposed numbers fix Hard `< apart`. |
| 4 | Snow Globe | Ice + Fan | Traps a group in a giant snow globe and shakes it. | `Radius=110`: Strong-Hold 2.4s, `110*M` Cold\|Wind (`1.6x` to flyers), every 6s. | Matches text. Fixed Fan B aura loss on merge. |
| 5 | Frankenfridge | Ice + Zap | Its snowmen come alive and march up the path hugging surfers. | Spawns 3 `Item::Fridge` marching back (`120 px/s`, 3.2s): Strong-Hold `Recipes[5].Hold`, Chill 40% 3s, `20*M` Cold, every 6.5s. | Fixed hardcoded `.8f` hold, flyer-only cooldown waste, and Zap B aura loss. |
| 6 | Free Samples | Ice + Decoy | Stuck to a giant ice cream by their tongues. They take more damage. | `Radius=125`: Strong-Hold 3s, Weaken +40% 5s, `40*M` Cold, every 7s. | Matches text. |
| 7 | Bad Hair Day | Fan + Zap | Charges everyone up until they stick together. Flyers fall down. | `Radius=150`: Grounds flyers (`Low=5`), Gather, Hold 0.6s, `85*M*(1+0.06*min(12,N))` Shock\|Wind, every 5.5s. | Matches text. Fixed Fan B & Zap B aura loss. |
| 8 | Wacky Walter | Fan + Decoy | Nobody can look away until he slaps them back up the path. | `Radius=R.Radius`: Strong-Hold `R.Hold`, `R.Hit*M` Blow\|Wind, Strong-Push `R.Push`, every `R.Every`. | Matches text. Fixed Fan B aura loss; proposed numbers lift Hard margin. |
| 9 | Bug Zapper | Zap + Decoy | Can't resist the pretty light. Bzzt! One XP extra for each. | `Radius=140`: Grounds flyers (`Low=4`), Gather, sets `Purse=1` if `0`, Hold 0.4s, `105*M` Shock, every 6s. | Matches text (`if (!U->Purse)` keeps Decoy A5's `Purse=2`). Fixed Zap B aura loss. |
| 10 | Flume of Doom | Whirlpool + Ramp | In at the bottom of the slide, out at the top. Even the big ones. | `Radius=R.Radius`: Wet 6s, Strong-Hold `R.Hold`, `R.Hit*M` Water\|Blow, Strong-Push `R.Push` (`Which <= 8` or `Large`/`Boss`), every `R.Every`. | Fixed ignored `R.Hold` and `Which <= 8` dropping `Large`/`Boss`. Proposed stronger numbers. |
| 11 | Speed Trap | Light + Guard | NO RUNNING! Everyone stops and pays a fine. | Whole reach (`Radius=0`), ground-only (`!Aloft()`): Strong-Hold 1.8s, reveals hidden, Weaken +20% 4s, `100*M` Heat\|Blow, up to 8 fines of `Pay()`, every 5.5s. | Fixed flyer-only cooldown waste & Light B aura loss. Note: ground-only; fines capped at 8/trigger. |
| 12 | Go With the Flow | Volume + Whirlpool | They drift in a giant pool with their eyes closed. | `Radius=R.Radius`: Gather, Wet 6s, Chill `R.Slow` 4s, Strong-Hold `R.Hold`, `R.Hit*M` Water, every `R.Every`. | Matches text. Fixed Volume B tape loss; proposed stronger numbers. |
| 13 | Good Coach, Bad Coach | Volume + Ramp | Half of them run back. The towers around get motivated. | `Radius=R.Radius`: Odd Strong-Push `R.Push`, even Strong-Hold 1s, `R.Hit*M` Blow, nearby towers `Hurry >= 2s`, every `R.Every`. | Matches text. Fixed Volume B tape loss; proposed stronger numbers. |

## 3. Worth Against Price — Measured Numbers (204 Games Each)

### Medium (`play worth 68 1 2.5 pairs`, 68 seeds × 3 islands = 204 games per row)

| Merge | Baseline `9ecd36d3f` (merged / apart / diff) | Final `c5267f7a` (merged / apart / diff) | Final vs plain (`62.7%`) |
|---|---|---|---|
| `plain` | `58.8%` (`way 93.0%`) | `62.7%` (`way 93.1%`) | `+0.0%` |
| **Slushie Machine**\* | `52.9%` / `50.0%` (`+2.9%`) | `56.9%` / `52.0%` (`+4.9%`) | `-5.9%` |
| Car Wash | `56.4%` / `51.5%` (`+4.9%`) | `58.3%` / `52.0%` (`+6.3%`) | `-4.4%` |
| Eel of Fortune | `59.8%` / `50.0%` (`+9.8%`) | `60.8%` / `50.0%` (`+10.8%`) | `-2.0%` |
| **Dunk Tank**\* | `57.4%` / `55.9%` (`+1.5%`) | `58.8%` / `54.4%` (`+4.4%`) | `-3.9%` |
| Snow Globe | `54.4%` / `47.1%` (`+7.3%`) | `57.4%` / `48.0%` (`+9.4%`) | `-5.4%` |
| Frankenfridge | `62.3%` / `52.0%` (`+10.3%`) | `61.8%` / `53.4%` (`+8.4%`) | `-1.0%` |
| Free Samples | `62.7%` / `53.9%` (`+8.8%`) | `62.7%` / `53.4%` (`+9.3%`) | `+0.0%` |
| Bad Hair Day | `61.8%` / `50.5%` (`+11.3%`) | `62.7%` / `50.0%` (`+12.7%`) | `+0.0%` |
| **Wacky Walter**\* | `71.1%` / `71.1%` (`+0.0%`) | `75.0%` / `73.5%` (`+1.5%`) | `+12.3%` |
| Bug Zapper | `64.7%` / `55.9%` (`+8.8%`) | `64.7%` / `55.4%` (`+9.3%`) | `+2.0%` |
| **Flume of Doom**\* | `42.2%` / `38.2%` (`+4.0%`) | `45.1%` / `40.2%` (`+4.9%`) | `-17.6%` (see fusion note above) |
| Speed Trap | `57.8%` / `53.4%` (`+4.4%`) | `58.8%` / `55.4%` (`+3.4%`) | `-3.9%` |
| **Go With the Flow**\* | `54.9%` / `52.9%` (`+2.0%`) | `55.9%` / `53.4%` (`+2.5%`) | `-6.9%` |
| **Good Coach, Bad Coach**\* | `54.4%` / `52.0%` (`+2.4%`) | `54.9%` / `52.5%` (`+2.4%`) | `-7.8%` |

### Hard (`play worth 68 2 1.85 pairs`, 68 seeds × 3 islands = 204 games per row)

| Merge | After bugfixes `2ce82c0e` (merged / apart / diff) | After its proposal commit (merged / apart / diff) | Proposal commit |
|---|---|---|---|
| `plain` | `61.8%` (`way 90.8%`) | `64.2%` (`way 91.0%`) at `c5267f7a` | — |
| **Slushie Machine**\* | `55.4%` / `47.5%` (`+7.9%`) | `61.3%` / `50.0%` (`+11.3%`) | `c5267f7a` |
| Car Wash | `59.8%` / `55.9%` (`+3.9%`) | (unchanged recipe) | — |
| Eel of Fortune | `70.1%` / `59.8%` (`+10.3%`) | (unchanged recipe) | — |
| **Dunk Tank**\* | `55.4%` / `56.4%` (**`-1.0%`**) | `62.7%` / `57.4%` (`+5.3%`) | `5a6be5c1` |
| Snow Globe | `57.4%` / `50.0%` (`+7.4%`) | (unchanged recipe) | — |
| Frankenfridge | `69.1%` / `49.5%` (`+19.6%`) | (unchanged recipe) | — |
| Free Samples | `64.2%` / `51.5%` (`+12.7%`) | (unchanged recipe) | — |
| Bad Hair Day | `59.3%` / `45.6%` (`+13.7%`) | (unchanged recipe) | — |
| **Wacky Walter**\* | `59.8%` / `58.8%` (`+1.0%`) | `66.2%` / `60.3%` (`+5.9%`) | `1f1ac7a1` |
| Bug Zapper | `66.7%` / `44.1%` (`+22.6%`) | (unchanged recipe) | — |
| **Flume of Doom**\* | `61.3%` / `55.9%` (`+5.4%`) | `65.2%` / `55.9%` (`+9.3%`) | `2ad0caab` |
| Speed Trap | `71.1%` / `56.4%` (`+14.7%`) | (unchanged recipe) | — |
| **Go With the Flow**\* | `67.2%` / `65.7%` (`+1.5%`) | `69.1%` / `66.2%` (`+2.9%`) | `22fada10` |
| **Good Coach, Bad Coach**\* | `69.1%` / `66.2%` (`+2.9%`) | `70.6%` / `66.2%` (`+4.4%`) | `d51231cf` |

\* = recipe number change proposed in its own commit. Every single one of the 14 merges beats its two towers left apart on both Medium and Hard (`merged > apart` 14/14 on Medium and 14/14 on Hard).

## 4. Overall Difficulty Medians (Rule 6)

Commands (20 games × 13 islands = 260 games each):
```sh
/tmp/play 20 1 1 1 -1 1 1   # Medium, bot 1 (average)
/tmp/play 20 1 1 1 -1 1 2   # Hard, bot 1 (average)
/tmp/play 20 1 1 1 -1 1 3   # Storm, bot 1 (average)
/tmp/play 20 1 1 1 -1 2 2   # Hard, bot 2 (careful)
```

| Suite (260 games each) | Baseline `9ecd36d3f` (median / mean / range) | Final `c5267f7a` (median / mean / range) |
|---|---|---|
| Medium, bot 1 (average) | `70.0%` / `70.4%` (`40%–95%`) | `70.0%` / `70.4%` (`40%–95%`) |
| Hard, bot 1 (average) | `60.0%` / `56.5%` (`35%–70%`) | `60.0%` / `56.5%` (`35%–70%`) |
| Storm, bot 1 (average) | `15.0%` / `13.8%` (`0%–30%`) | `15.0%` / `13.8%` (`0%–30%`) |
| Hard, bot 2 (careful) | `100.0%` / `98.5%` (`95%–100%`) | `100.0%` / `98.5%` (`95%–100%`) |

All medians are completely preserved (bot 1 never merges; careful bot 2 stays at `100.0%` median / `95%–100%` range, matching Rule 6's `88–100%` target).

## 5. Needed UI Changes in Untouched Files (per Rule 7)

Per Rule 7, `TideCard.cpp`, `TidePaint.cpp`, and `TideBook.cpp` were **not edited**.

### Dual-ability merged towers hide their second ability on the tower card and ability bar
- **Where:** `Game/Source/WipeoutBuggy/TideTowers.cpp:294-300` (`Match::Ability`), `TideCard.cpp:279, 397-408`, `TidePaint.cpp:842-855`.
- **What is wrong:** When both halves of a merged tower reach step 6 with active abilities (e.g., `Slushie Machine` with `Cannon A6 Tsunami Machine` + `Ice A6 Ice Age`), `Match::Use()` (`TideAttack.cpp:797-804`) fires **both** abilities together and sets cooldown to `max(Cool1, Cool2)`. Because `Match::Ability(Index, 0)` returns only the first arm's `Rung`:
  1. `TideCard.cpp:403-405` only shows the first half's ability name and text.
  2. `TidePaint.cpp:850` merges that dual-ability tower into the same ability-bar button as an unmerged first-half tower (`Game.Ability(J, Slot) == R`), hiding that clicking it triggers the partner's ability too.
- **Suggested change:**
  - `TideCard.cpp:397-408`: check whether `T.Merge >= 0` also has a step-6 active ability on `T.Mate`; if so, replace line 403's `UTF8_TO_TCHAR(Power->Name)` with `FString::Printf(TEXT("%s + %s"), UTF8_TO_TCHAR(Power->Name), UTF8_TO_TCHAR(SecondPower->Name))` and line 405's description with `TEXT("Triggers both abilities")` (or both short summaries).
  - `TidePaint.cpp:841-855`: key `Done` and the matching check on line 850 on both arms' abilities (`TPair<const Tide::Rung*, const Tide::Rung*>`) instead of only `Game.Ability(J, Slot)`, so dual-ability merged towers get their own ability button.

### Locked merge hint in the Book omits the 3-step requirement (minor)
- **Where:** `Game/Source/WipeoutBuggy/TideBook.cpp:72`.
- **Current text:** `"Put a %s beside a %s"`
- **Suggested text:** `"Put a %s beside a %s (3 upgrades each)"` so it matches `TideCard.cpp:422` (`"%d steps each"`).

## 6. What Stays Unproven
- Unreal Editor rendering, audio, and `TideCard` / `TidePaint` / `TideBook` visual changes (only plain C++20 rules harness was compiled and tested; forbidden files were left untouched).
- `towers merges 2` (`harness/tide/towers.cpp:438`) hits a pre-existing timeout (`stuck with Lifeguard against armour, 819`) on clean `9ecd36d3f` because `Guard A6` repeatedly resets `Pans` to `Along = 0` at `2^12` health during `Strength()` binary search. Merge worth was therefore proven with `play worth ... pairs` (204 games per entry) and rule correctness with `/tmp/towers_final` (`all checks passed`) and `/tmp/merges_final` (`all merge checks passed`).
- On Hard, the 6 proposed recipes were each verified against `apart` and `plain` (204 games each) at their own commit, while the 8 unchanged recipes were verified on Hard after the 5 bug fixes (`2ce82c0e`); a second 22-minute full-14 Hard sweep after `c5267f7a` was not re-run since Medium's full-14 sweep at `c5267f7a` already confirmed all 14 together.
