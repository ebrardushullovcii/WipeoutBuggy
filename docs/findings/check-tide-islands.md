# Second-Reader Check: Tower Defense Review Part 3 (`review-tide-islands.md`)

**Checked review:** `docs/findings/review-tide-islands.md` at commit `401b8bf5d` (`origin/vm/review-tide-islands`).  
**Codebase checked:** commit `e83f3d55a` (`origin/claude/project-thread-u5ix0m`).  
**Counts:** **20 Confirmed**, **1 Wrong**, **0 Can't tell by reading** (plus **10 missed findings** listed worst-first below).  
**Method:** Static reading of every cited file, surrounding callers, and related rules/rendering files. No game code, data, or review file was modified.

---

## Summary Table

| # | Find | Verdict | Real Severity | Suggested Fix Check |
|---|---|---|---|---|
| 1 | `Visitors[-1]` OOB read/crash from "Just bosses" or `Invited == 0 && Bosses != 1` | **CONFIRMED** | Critical | Good — works and breaks nothing. |
| 2 | Unchecked `Sea` pointer after `SpawnActorDeferred<ASea>` | **CONFIRMED** | Low *(review: High)* | Good — works and breaks nothing. |
| 3 | `Mend()` lets crafted `ISLE` codes exceed `MostChiefs` (9 vs 6) and `MostInWave` (151 vs 150) | **CONFIRMED** | Low-Medium *(review: High)* | Mostly good — minor UI focus quirk when clicking `"Somebody else, too"` at cap; review mis-cited `MostInTroop` as 70 (actual: 60). |
| 4 | Dragging a road corner across another corner/tank welds them & deletes ponds | **CONFIRMED** | High | **BROKEN** — breaks intentional shared trunk junctions on branching roads (`Pattern(6)`, `Trace()`). |
| 5 | `Worries()` allows "Max Volume only", rejects `Decoy`/`Signpost`/`Bank`-only, misses `Urchin` | **CONFIRMED** | Medium-High *(review: High)* | **BROKEN** — unconditionally adding `Bank` allows unplayable `Bank`-only + `Dial::Roof == 0` ("No upgrades") islands. |
| 6 | Winning friend's island right after "Keep it" never saves `bProven` & stays in guest mode | **CONFIRMED** | High | Good — works; also switch `Page` / check `Mine` first in `Recognise()` so `"Share it"` appears. |
| 7 | Editing a 41st hand-made wave via troop controls silently deletes highest hand wave | **CONFIRMED** | High | Good — prevents data loss (also gating `Choosing` avoids opening picker first). |
| 8 | Multi-road `Flood`, `FleaMarket`, `BlackIce` apply to all roads in rules, draw only on Road 0 | **CONFIRMED** | Medium-High | Good — note `Castle` is Road 0 in both rules & visuals, and `HappyHour` (`Quirk::Gold`) is restricted to 1-road custom islands. |
| 9 | Resuming saved custom island and leaving mid-game skips `Recognise()` | **CONFIRMED** | Medium-High | Good — note `WasLevel` defaults to `0` (not `1`), and `ShowFriend` still lacks a `"Continue"` button (Missed #6). |
| 10 | Crafted long-road `ISLE` codes cause O(N^2) stall in `Shape::Lay()` | **CONFIRMED** | Medium | Good — exact math; note `Trail::At()` uses a 128-bucket lookup (not full linear scan) and `MostCorners` is 26 (not 20). |
| 11 | Unbounded static caches in `TideCourses.cpp` (`TerrainOn`, `CoursesOn`) | **CONFIRMED** | Low *(review: Medium)* | **CAUTION** — clearing `Known` in place risks dangling `const&` refs in multi-threaded harnesses; grid is `96x54`, not `65x43`. |
| 12 | Race course generator (`Terrain::Feel`) ignores quirk obstacles (`Corn`, `Scrap`, `Power`) | **WRONG** | Low *(visual overlap only; review: Medium)* | **BROKEN** — quirk props have `NoCollision` (not solid/impassable), and blocking `Customs[Map].Where` blindly breaks `Extension Cord` (`Radius = 190`) and `Carousel` (`Radius = 180`). |
| 13 | Custom islands with `First wave > 1` grant catch-up prizes & free prize on save/resume | **CONFIRMED** | Medium-High *(review: Medium)* | Good — note symbol is `Tide::OwnFirst` (no `Tide::FirstWave()` exists yet). |
| 14 | `Begin()` with Bend tool on seaward road segment inserts un-mended, un-undoable corner | **CONFIRMED** | Medium | Good — note review's `Pen.X = 75` trigger fails (`WestEnd = 120`, `120 - 75 = 45 < 46`); actual trigger is south entrance (`FrontSea = 1056`, `FrontEnd = 904`) or diagonal/north edges. |
| 15 | `ATideIslandShow::River()` hardcodes `{265, 490}` even on custom `Flood` islands | **CONFIRMED** | Medium | Good — sample height along `Line`. |
| 16 | `ByHand` waves with `1 <= Number < First` survive `Mend()` | **CONFIRMED** | Medium *(review: Low-Medium)* | Good — also closes `UsualCoins()` phantom-wave XP inflation (Missed #5). |
| 17 | Selling one of two nearby towers un-hides `Lows` through neighbor tower | **CONFIRMED** | Low-Medium | Good — narrower scope: only non-plant `Soft` props (`Wide > 82 cm`, or `> 64 cm` with `Odd.bTrust`) can overlap; `ATideLand::Rooms` already tracks active circles. |
| 18 | Per-frame full `ISLE` serialization in `Little()`/`Waits()` and `UsualCoins()` in `TabRules` | **CONFIRMED** | Low-Medium | Good. |
| 19 | `ATideWorld::Look()` doesn't reframe when switching between two `Homemade` islands | **CONFIRMED** | Low | Good. |
| 20 | Global mutable terrain state (`Capes`, `Dry`, `Form`) and raw `UBodySetup*` in `ATideLand` | **CONFIRMED** | Low | Good. |
| 21 | Long `ISLE` codes visually clipped in Share screen box | **CONFIRMED** | Low | Good — minor note: max valid `Draft` code is ~945 chars (not 1,100–1,230). |

---

## Detailed Verdicts on Findings 1–21

### 1. Out-of-bounds read / crash (`Visitors[-1]`) from "Just bosses" or `Invited == 0 && Bosses != 1`
- **Verdict:** **CONFIRMED**
- **Real severity:** Critical
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:29-36` (`KingFor`), `:48, 55, 71` (`WaveOf`), `:129` (`UsualCoins`), `TideMaker.cpp:35` (`Crowds[7]`), `TideMakerShow.cpp:457, 528-538, 968, 1117`, and `TideDefense.cpp:36, 226`.
  - When `D.Invited == 0`, `D.Kings != 0`, and `Every = D.Get(Dial::Bosses) >= 2` (default `10`), `WaveOf(D, 1)` sets `Who` empty and `bBoss = true` (`:48`). Line `:71` calls `KingFor(D, (Every ? Number / Every : Number) - 1)` = `KingFor(D, (1 / 10) - 1)` = `KingFor(D, -1)`.
  - In `KingFor`, `Turn %= Count` (`:33`) yields `-1`, the loop at `:34` never matches `Turn-- == 0`, and `KingFor` returns `-1`.
  - `WaveOf` pushes `{ -1, ... }` into `Now`. (Minor note: `CloseWave` at `TideWaves.cpp:177-188` does not index `Visitors[]`; the actual OOB reads are `UsualCoins` at `TideMakerPlay.cpp:129`, `Match::Ahead` at `TideDefense.cpp:36`, and `Match::Spawn` at `TideDefense.cpp:226`.)
- **Shortest trigger:** Open *Your islands* -> edit any island -> **Surfers** tab -> click **Just bosses**, then either wait ~0.5 s for the workbench robot, click **Rules**, or click **Try it**. Or paste a valid `ISLE` code with `Invited == 0`, `Kings != 0`, `Bosses == 10`, and `Pay == 0` (triggers `UsualCoins` immediately in `Paste() -> Stand()`).
- **Suggested fix check:** Works and breaks nothing. Guarding `Turn = ((Turn % Count) + Count) % Count` and switching the index to `(Every && !Who.empty() ? Number / Every : Number) - 1` fixes both the negative index and makes "Just bosses" rotate through chosen bosses starting at wave 1 instead of repeating one boss for waves 1–9.

### 2. Unchecked `Sea` pointer dereference if `SpawnActorDeferred<ASea>` fails
- **Verdict:** **CONFIRMED**
- **Real severity:** Low *(review overstates as High)*
- **Why:** `Game/Source/WipeoutBuggy/TideLand.cpp:1198-1201` calls `Sea = World->SpawnActorDeferred<ASea>(ASea::StaticClass(), At);` and immediately dereferences `Sea->Sheet` without checking `if (!Sea) return;`, whereas `Wash()` at `:1182` explicitly guards `if (!Sea) return;`. `SpawnActorDeferred<ASea>` does not fail during normal play unless the world is tearing down or actor spawning is blocked, so this is a low-severity defensive guard rather than a High crash.
- **Shortest trigger:** Call `ATideLand::Fill()` during a world state where `SpawnActorDeferred<ASea>` returns `nullptr`.
- **Suggested fix check:** Works and breaks nothing.

### 3. `Mend()` lets crafted `ISLE` codes exceed `MostChiefs` (9 vs 6) and `MostInWave` (151 vs 150)
- **Verdict:** **CONFIRMED**
- **Real severity:** Low-Medium *(review overstates as High)*
- **Why:** In `Game/Source/WipeoutBuggy/TideMaker.cpp:176-183`, `std::clamp(T.Many, 1, std::max(1, std::min(MostInTroop, Room)))` floors the upper bound at `1` even when `Room <= 0`.
  - **Factual correction:** `HandWave::MostInTroop` is **`60`** (`TideMaker.h:28`), not `70` as the review wrote.
  - **Shortest trigger:** Crafted `ISLE` code with a `HandWave` of 4 boss troops `{6, 1, 1, 1}` -> survives as **9 bosses** (`> MostChiefs = 6`); or 4 regular troops `{60, 60, 30, 1}` -> survives as **151 riders** (`> MostInWave = 150`). Because the overshoot is tightly bounded (9 bosses / 151 riders) and causes no crash or hang, real severity is Low-Medium.
- **Suggested fix check:** Works for `ReadCode` and `Mend`, with **one minor UI quirk**: in `TabWave` (`TideMakerShow.cpp:1028-1033`), clicking `"Somebody else, too"` when the existing 1–3 troops already total `MostInWave` (or `MostChiefs`) pushes a new troop that the proposed `Mend()` silently drops without a toast, and line `:1033` calls `M.Spots.Focus(Numbered("Face", Slot_))` for a slot that was just dropped. Gate `"Somebody else, too"` (or show a toast) when remaining room for that troop kind is 0.

### 4. Dragging a road corner across another corner (or the tank) permanently welds them together and deletes nearby ponds
- **Verdict:** **CONFIRMED**
- **Real severity:** High
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMaker.cpp:405-415` (`MoveCorner`) and `TideMakerShow.cpp:239, 289-290`. Once the dragged corner lands on the snapped coordinates of another interior corner or the tank (`R.back()`), the next move's loop `for (auto& R : D.Roads) for (size_t I = 0; I < R.size(); ++I) if ((I == 0) == (Corner == 0) && R[I].X == Was.X && R[I].Y == Was.Y) R[I] = Now;` matches both corners (including on the same road or the tank) and drags them together; sweeping the tank deletes ponds via `:414`, and `End() -> Mend()` merges duplicate adjacent points.
- **Shortest trigger:** Workbench -> **Bend** tool -> drag any interior road corner over another corner or over the tank, keep dragging, and release.
- **Suggested fix check:** **BROKEN — breaks an existing feature.** The review's diff (`if (bTank) ... else D.Roads[Road][Corner] = Now;`) stops syncing shared interior trunk corners across different roads. Built-in branching templates like `Pattern(6)` ("Three Cheers", `TideMaker.cpp:576-578`) and roads merged by `Trace()` (`TideMaker.cpp:356-373`) intentionally share interior corners across roads (`// Roads that run together stay together.`). With the review's diff, dragging a shared junction splits the merged trunk into separate roads.
  - **Better fix:** Capture the exact set of `(Road, Corner)` pairs that already share `D.Roads[HeldRoad][HeldCorner]` once in `FTideMaker::Begin()`, pass/move only that captured set in `MoveCorner()`, and reject `Now` if it collides with any *non-captured* corner (or the tank when `!bTank`).

### 5. `Worries()` allows "Max Volume only", rejects `Decoy`/`Signpost`/`Bank`-only, misses `Urchin` for stealth
- **Verdict:** **CONFIRMED**
- **Real severity:** Medium-High *(review: High)*
- **Why:** Checked directly against `TideTowers.cpp:14, 19, 23, 24`, `TideAttack.cpp:363, 381-405, 534-554, 697-728, 758-778, 846-867`, and `TideRules.cpp:137`:
  - `Volume`: `Fire()` immediately returns `false` at `TideAttack.cpp:363` (`if (T.Type == Volume || T.Type == Coffee || (T.Type == Bank && !T.B)) return false;`). It can never damage any surfer at any tier, yet `TideMaker.cpp:297` includes `Volume` in the attacker list.
  - `Decoy` (`TideAttack.cpp:550`) and `Signpost` (`TideAttack.cpp:704`) both attack and deal damage from tier 0 (`A=0, B=0`), yet `TideMaker.cpp:297` excludes them.
  - `Bank` (`TideAttack.cpp:363, 726`): deals **0 damage at `B == 0`** and only attacks once upgraded to `B >= 1`.
  - `Urchin` (confirming the review's **Guess**): `TideAttack.cpp:381-401, 760-778, 847-867` places road spikes without calling `Pick()`, and `Walk` damages `Sneak` surfers on contact without checking `Unseen()`. `Match::Blind()` (`TideRules.cpp:137`) already counts `Urchin` as stealth-capable (`K == Light || K == Urchin`). Note that `Cannon`/`Fan`/`Whirlpool` still require a visible target in `Pick()` to fire and reveal via splash, whereas `Urchin` damages pure-Sneak waves directly (though without revealing `U.Shown`).
- **Shortest trigger:** In **Towers** tab (or via `ISLE` code), enable only `Volume` -> accepted as playable despite zero possible damage; enable only `Decoy` -> wrongly blocked with `NoTowers`.
- **Suggested fix check:** **BROKEN — introduces a new unplayable-island bypass.** The review's diff unconditionally adds `Bank` to `:297`. Because `Bank` cannot fire at `B == 0` (`TideAttack.cpp:363`), an island with `Towers == (1 << Bank)` and `Dial::Roof == 0` ("No upgrades") can never damage any surfer yet would pass `Worries()`. Only count `Bank` as an attacker when `D.Get(Dial::Roof) >= 1` (and add `Urchin` to `NoSight` at `:302`).

### 6. Winning a friend's island right after clicking "Keep it" never saves `bProven = true` and stays in guest mode
- **Verdict:** **CONFIRMED**
- **Real severity:** High
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMakerShow.cpp:486-492` (`Recognise`), `:506-512` (`Won`), `:1299-1304` (`ShowFriend` "Keep it"), and `:1332-1344` (`Ending`). Clicking `"Keep it"` adds `Guest` to `Mine` and leaves `Page == EPage::Friend`. On winning, `Recognise()` returns early at `:489` because `Page == EPage::Friend && Guest == Now`; `Won()` updates `Mine.Last().bProven = true` in RAM, leaves `Guest.bProven == false`, and skips `Keep()` because `if (Page != EPage::Friend) Keep();` (`:511`) is false. `Ending()` stays in guest mode (`bGuest == true`), hiding `"Share it"`.
- **Shortest trigger:** Paste an unproven friend code -> click **Keep it** -> click **Play it** -> win -> quit game. On restart, the kept island is still unproven.
- **Suggested fix check:** Works (`Keep()` at `:83` guards `Page != EPage::Friend` before copying `D` into `Mine[Here]`, so calling `Keep()` from `Won()` safely persists `Mine` without corrupting anything). Also switching `Page = EPage::Shelf` in `"Keep it"` or checking `Mine` before `Guest` in `Recognise()` fixes the end screen hiding `"Share it"`.

### 7. Editing a 41st hand-made wave directly via troop controls silently deletes the highest-numbered hand-made wave
- **Verdict:** **CONFIRMED**
- **Real severity:** High
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1004-1012, 1041, 1054-1063` and `TideMaker.cpp:170-172`. `"My way"` (`:1041`) checks `D.ByHand.size() >= Draft::MostByHand`, but `Edit_()` (`:1004-1012`) — called by troop face, `"Out"`, `"How many"`, `"One every"`, `"After"`, and `"Somebody else, too"` — does not. Adding a 41st entry on a lower wave number sorts `ByHand` in `Mend()` and drops `ByHand[40]` via `D.ByHand.resize(40)`.
- **Shortest trigger:** Make a 50-wave island with 40 hand-made waves (11–50), navigate to wave 1, click `+` on `"How many"` -> wave 50 is silently deleted.
- **Suggested fix check:** Works cleanly and prevents data loss. (Minor polish: also guard `Choosing` on `:1054` and `:1063` so the `"Who comes?"` picker doesn't open only to reject on selection.)

### 8. Multi-road `Flood`, `FleaMarket`, and `BlackIce` apply to all roads in gameplay but only draw on Road 0
- **Verdict:** **CONFIRMED**
- **Real severity:** Medium-High
- **Why:** Verified rules vs visuals:
  - `Flood`: rules check every road (`TideEvents.cpp:88`), visuals only check `G.Road` (`TideIslandShow.cpp:291, 349-355`).
  - `FleaMarket`: rules stop surfers on `Roads[U.Way]` (`TideQuirks.cpp:307-313`), visuals only place stalls/shades on `G.Road` (`TideQuirkShow.cpp:517-527`).
  - `BlackIce`: rules speed up surfers on `Roads[U.Way]` (`TideQuirks.cpp:315-322`, `TideEvents.cpp:91`), visuals only draw ice discs/puffs on `G.Road` (`TideQuirkShow.cpp:533-534`).
  - `BigWave`: warning discs (`TideIslandShow.cpp:290`) only appear on `G.Road` (though the rolling wave meshes at `:326-332` span full width).
  - **Factual clarifications:** `Castle` (`TideEvents.cpp:80`, `TideIslandShow.cpp:292`) operates on Road 0 in *both* rules and visuals (no mismatch). `HappyHour` requires `Quirk::Gold`, which `HabitFits` (`TideMaker.cpp:85, 512-513`) restricts to single-road custom islands, so `HappyHour` cannot occur on a multi-road custom island.
- **Shortest trigger:** Create a 2-road custom island with `Happens::FleaMarket` or `Happens::BlackIce` (or `Flood` with a pond crossing Road 1) and play until the happening triggers.
- **Suggested fix check:** Sound (iterate `G.Roads` with distinct `FName` / piece indices per road).

### 9. Resuming a saved custom island and leaving mid-game skips `Recognise()`
- **Verdict:** **CONFIRMED**
- **Real severity:** Medium-High
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideBoard.cpp:471, 835, 840`, `TidePaint.cpp:515`, and `TideMakerShow.cpp:59-63, 486-492`. Resuming a saved custom island from the main Islands page calls `Begin(Homemade, 0)` which constructs `Maker` with `Page == EPage::Shelf`, `Picked = 0`, and `WasIsland = 0, WasLevel = 0` (**minor correction:** `WasLevel` defaults to `0` at `TideMakerShow.h:77`, not `1`). Leaving mid-game sets `bSetup = true`; `TidePaint.cpp:515` flips `View = EView::Maker` without calling `Maker->Recognise()`, leaving the Shelf pointed at `Mine[0]` (or empty) over the live 3D resumed island.
- **Shortest trigger:** Play a friend's island or `Mine[1]` past wave 1, restart the game, click **Continue** from the Islands page, press Escape -> **Leave**.
- **Suggested fix check:** Works and breaks nothing. Also capture `WasIsland`/`WasLevel` before `Begin()` overwrites `Island`/`Level`. Note that even after `Recognise()` switches to `EPage::Friend`, `ShowFriend()` still has no `"Continue"` button (see Missed #6).

### 10. Crafted long-road `ISLE` codes cause O(N^2) stall in `Shape::Lay()`
- **Verdict:** **CONFIRMED**
- **Real severity:** Medium
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideShape.cpp:98-100` and `TideMaker.cpp:276` (review mis-cited `:250` and `MostCorners = 20`; actual `MostCorners = 26` at `TideMaker.h:26`, `Sum > 17000` at `TideMaker.cpp:276`). With `Sum = 17,000`, `Climb` totals ~2,040 samples, giving ~2.08M inner-loop iterations and ~4.16M `Trail::At()` + `sqrt` calls per `Shape::Lay()`.
  - **Factual correction:** `Trail::At()` (`TideIslands.cpp:183-200`) does **not** perform a full linear scan over all road segments — it indexes a 128-entry `Bucket[]` table (~O(1) per call). The ~2.08M-pair O(N^2) loop is still real and expensive on paste/preview/play (and `Terrain::Feel()` has a matching O(Cells × RoadSamples) bottleneck — see Missed #4).
- **Shortest trigger:** Paste or play a valid `ISLE` code with 2–3 zigzag roads totaling ~17,000 board units.
- **Suggested fix check:** Mathematically identical (`DistSq < Near2`) and safe; breaks nothing.

### 11. Unbounded static caches in `TideCourses.cpp` (`TerrainOn`, `CoursesOn`)
- **Verdict:** **CONFIRMED**
- **Real severity:** Low *(review: Medium)*
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideCourses.cpp:395-411` and `TideBoard.cpp:499`. Every distinct played custom island inserts a new `Terrain` and `std::vector<Course>` into two `static std::map`s that are never evicted.
  - **Factual corrections:** `Terrain` grid dimensions are **`96 × 54`** (`TideRace.h:48`), not `65 × 43` (~72.5 KB for `Terrain` + ~10–25 KB for `Courses` ≈ 85–100 KB per entry). Also `CoursesOn(Homemade)` only runs when actually *playing* a custom island (`TideBoard.cpp:499`), not when pasting, previewing, editing, or running `TideRobot` (which sets `Tune.Races = 0`). Reaching significant memory requires playing hundreds of distinct custom islands in one process.
- **Shortest trigger:** Play dozens/hundreds of distinct custom islands in one session without restarting.
- **Suggested fix check:** **CAUTION.** Both `TerrainOn()` and `CoursesOn()` return `const&` into the static maps and explicitly guard concurrent access with `std::mutex` (`TideCourses.cpp:397, 405`) for multi-threaded harnesses. Calling `Known.clear()` or overwriting a single `Homemade` slot in place while another thread or active race holds a `const Terrain&` / `const std::vector<Course>&` will dangle those references. Safe fix: return `std::shared_ptr<const Terrain>` / `std::shared_ptr<const std::vector<Course>>` (or only swap a dedicated `Homemade` slot between matches on the game thread when no race is live).

### 12. Race course generator (`Terrain::Feel`) ignores island-quirk obstacles (`Corn`, `Scrap`, `Power`)
- **Verdict:** **WRONG**
- **Real severity:** Low *(minor cosmetic clipping only; review: Medium)*
- **Why:** The review's core claim — that race courses *"can route gates directly through solid obstacles or impassable zones"* — is **false**:
  - `TideQuirkShow.cpp:36` (via `ATideIslandShow::Model`) sets **`ECollisionEnabled::NoCollision`** on all quirk models, including `Corn` hedges (`Maze`, `:450`), `Cord` sockets (`:256`), `Spin` turntable (`:177`), and `Melt` floes (`:374`).
  - `TideIslandShow.cpp:59` (`Piece`) likewise sets **`ECollisionEnabled::NoCollision`** on `Junk` heaps (`TideQuirkShow.cpp:349`).
  - `ATideRaceWorld::Fence()` (`TideRaceWorld.cpp:149-188`) only spawns collision capsules for `B->Game.Towers` — never for `Customs[Map].Where`.
  - The one solid quirk landmark (`Beacon` lighthouse) is already in `Islands[Map].Stands` (`TideFarIslands.cpp:72`), which `Terrain::Feel()` already avoids (`TideCourses.cpp:82`).
  - *(Minor naming error in review: the enums are `Quirk::Junk` and `Quirk::Cord`, not `Scrap` and `Power`.)*
  - Cars drive straight through corn hedges, junk heaps, and power sockets without colliding or getting stuck; the only observable effect is minor visual clipping if a gate or path overlaps a decorative mesh.
- **Suggested fix check:** **BROKEN.** Feeding `Customs[Map].Where` blindly into `Terrain::Feel()`'s blocker checks would break course generation on **Extension Cord** (`TideFarIslands.cpp:128`, where `Where` holds power-reach circles of `Radius = 190`, not physical socket footprints!) and **Carousel** (`Radius = 180` turntable), marking huge swaths of open playable island as impassable.

### 13. Custom islands with `First wave > 1` grant catch-up prizes on wave 1 and an extra free prize on save/resume before Wave 1
- **Verdict:** **CONFIRMED**
- **Real severity:** Medium-High *(review: Medium)*
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:191` (`OwnFirst`), `TideDefense.cpp:22` (`if (Map == Homemade) Wave = OwnFirst - 1;`), `TideRules.cpp:77` (`Prized() >= Wave / PrizeEvery`), and `TideBoard.cpp:145, 303` (`Keep`, `Resume` calls `Game.Deal()`).
  - After clearing wave `OwnFirst` (e.g. wave 10), `Deal()` offers a prize after every single wave until `Prized() == Wave / PrizeEvery`.
  - Even before sending the first wave: `Keep()` (`TideBoard.cpp:145`) sees `Game.Wave == 9 != 0` and writes a save; clicking **Continue** runs `Resume()` (`TideBoard.cpp:303`), which calls `Game.Deal()` and immediately awards a prize before Wave 10 — repeatable up to `floor((First - 1) / PrizeEvery)` times before fighting a single surfer.
- **Shortest trigger:** Make a custom island with `Dial::First = 10` -> start -> Escape -> Leave -> Continue -> free prize screen appears immediately before Wave 10.
- **Suggested fix check:** Sound. Note the actual global symbol is `Tide::OwnFirst` (`TideMakerPlay.cpp:191`), not `Tide::FirstWave(Game.Map)`. Also see Missed #2 for the other `Wave > 0` bugs caused by the same `Wave = OwnFirst - 1` initialization.

### 14. `Begin()` with Bend tool on seaward road segment inserts an un-mended, un-undoable phantom corner
- **Verdict:** **CONFIRMED**
- **Real severity:** Medium
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMakerShow.cpp:214-220`, `TideMaker.cpp:416-426`, and `TideMaker.h:101`. `AddCorner` mutates `D` in place and clamps the new point via `Inner(At)`; if the clamped point is `> Near (46)` px from `Pen`, `CornerAt` fails, `HeldCorner` stays `-1`, and `:219` clears `bDown` and shows the toast without rolling back `D = Was`.
  - **Factual correction on trigger:** `WestEnd = 120` (`TideMaker.h:101`), not `128`, so the review's example `Pen.X = 75` on a horizontal west road is only `120 - 75 = 45 < 46` px from `Inner(Pen)` and *is* caught by `CornerAt`.
  - **Actual shortest trigger:** Open `Pattern(6)` ("Three Cheers") -> **Bend** tool -> click Road 2's south sea entrance around `Pen = {708, 980}` (`FrontSea = 1056`, `FrontEnd = 904`; `Pen` is 76 px from both `R[0]` and `Inner(Pen) = {712, 904}`, both `> 46`). Or click any diagonal sea-to-inland entrance segment where `Distance(Pen, Inner(Pen)) > 46`.
- **Suggested fix check:** Works cleanly (`D = Was;` at `TideMakerShow.cpp:219`) and breaks nothing.

### 15. `ATideIslandShow::River()` hardcodes `{265, 490}` even on custom `Flood` islands
- **Verdict:** **CONFIRMED**
- **Real severity:** Medium
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideIslandShow.cpp:227-238`. Line `:236` always computes `const float High = Land()->Height({ 265, 490 }) + 18.f;` regardless of where the custom island's ponds lie. (Also note `:233` `if (Far > 90.f) break;` means custom `Flood` islands with one pond or ponds > 90 px apart draw no river mesh at all, only the road flood stream.)
- **Shortest trigger:** Create a custom island with `Happens::Flood` and a chain of ponds (`<= 90` px apart) on the east side while `{265, 490}` is a hill or sea.
- **Suggested fix check:** Sound (sample along `Line` when `!Line.IsEmpty()`).

### 16. `ByHand` waves with `1 <= Number < First` survive `Mend()`
- **Verdict:** **CONFIRMED**
- **Real severity:** Medium *(review: Low-Medium — worse because of XP inflation)*
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMaker.cpp:168-169` and `TideMakerShow.cpp:1001`. Raising `Dial::First` leaves hand-made waves `1 .. First - 1` trapped in `D.ByHand`, invisible in `TabWave`, consuming `MostByHand = 40` slots and code bytes. **Extra impact missed by the review:** `UsualCoins()` (`TideMakerPlay.cpp:129-131`) loops `W = 1 .. First - 1` calling `WaveOf(D, W)`, so those unreachable phantom hand-made waves directly inflate starting XP when `Dial::Pay == 0`!
- **Shortest trigger:** Customize waves 1–5 with heavy waves, then raise **First wave** to `10` (with **Starting XP** at `Usual`).
- **Suggested fix check:** Works cleanly (pruning `W.Number < First` in `Mend()` is undoable via `Past` and closes the phantom-wave XP inflation as well).

### 17. Selling one of two nearby towers un-hides `Lows` through neighbor tower
- **Verdict:** **CONFIRMED**
- **Real severity:** Low-Medium
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideLand.cpp:1141-1144, 1171-1176`, `TideWorld.cpp:398-399`, and `TideDefense.cpp:92`.
  - **Narrower scope than review claims:** For grass/flowers (`bPlant == true`), `Wide = 0.f` (`TideLand.cpp:1141`), so `2 * (500 + 0) = 1000 cm`, which is strictly smaller than minimum tower spacing (`97 * 12 = 1164 cm`, or `94 * 12 = 1128 cm` with `Odd.bTrust` at `TideDefense.cpp:92`). Grass/flowers therefore **cannot** be shared by two towers' clearing circles. The bug only triggers on non-plant `Soft` scene props (`bPlant == false`, `Wide = min(Extent.Size2D() * 0.8, 450) * Scale.X > 82 cm`, or `> 64 cm` with `Odd.bTrust`).
- **Shortest trigger:** Place two towers ~100 board units apart straddling a non-plant `Soft` prop (`Wide > 82 cm`), then sell one tower -> the prop un-hides inside the surviving tower's clearing circle.
- **Suggested fix check:** Sound — and simpler than a new refcount because `ATideLand` already maintains `TMap<FVector2D, float> Rooms;` (`TideLand.h:131`, `TideLand.cpp:1152`), so when `!bRoom` it can skip restoring any `FLow` still inside any remaining `(Key, Val)` in `Rooms`.

### 18. Per-frame full `ISLE` serialization in `Little()`/`Waits()` and `UsualCoins()` in `TabRules`
- **Verdict:** **CONFIRMED**
- **Real severity:** Low-Medium
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMakerShow.cpp:597` (`Little` calls `Tide::WriteCode(What)` every frame per visible Shelf card), `:499-500, 1269` (`Waits` calls `WriteCode` up to twice per frame), and `:1117` (`TabRules` calls `UsualCoins(D)` every frame).
- **Shortest trigger:** Open *Your islands* with 8+ saved islands, or stay on the **Rules** tab.
- **Suggested fix check:** Sound.

### 19. `ATideWorld::Look()` does not reframe when switching between two `Homemade` islands without leaving `bSetup`
- **Verdict:** **CONFIRMED**
- **Real severity:** Low
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideWorld.cpp:334-340, 420`. Switching between two custom islands keeps `Shown == Tide::Homemade` while incrementing `ShownGround`, which line `:420` (`FramedFor != Shown`) ignores.
- **Shortest trigger:** Browse between a flat custom island and a hilly custom island on the Maker Shelf.
- **Suggested fix check:** Sound (`int32 FramedGround = -1;` checked alongside `FramedFor != Shown`).

### 20. Global mutable terrain state (`Capes`, `Dry`, `Form`) and raw `UBodySetup*` in `ATideLand`
- **Verdict:** **CONFIRMED**
- **Real severity:** Low
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideLand.cpp:91-96, 121, 593-601`. `Capes`, `Dry`, `Form` are file-scope globals in `TideGround`, and `Harden()` captures raw `UBodySetup* Body` without aborting pending async cooks in `Clear()`.
- **Shortest trigger:** Two `ATideLand` actors overlapping across level/PIE transitions, or allocator reuse of a freed `UBodySetup*` while an async cook is in flight.
- **Suggested fix check:** Sound.

### 21. Long `ISLE` codes are visually clipped in the Share screen box
- **Verdict:** **CONFIRMED**
- **Real severity:** Low
- **Why:** Verified at `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1324-1326`. The box renders at most `7 * 72 = 504` characters while clipboard copy (`:521`) has the full code. *(Minor factual note: a max valid `Draft` produces ~945 chars rather than 1,100–1,230; `MostBytes = 800` corresponds to ~1,109 Base62 chars at decode ceiling.)*
- **Shortest trigger:** Share an island with ~25–40 hand-made waves.
- **Suggested fix check:** Sound.

---

## What the Review Missed (Worst First)

### M1. Out-of-bounds read `HighScore[24]` on custom-island Endless mode (`Island == Tide::Homemade`)
- **Severity:** **Critical** — guaranteed array out-of-bounds read on every Bargains screen and Endless loss screen on any custom island (UB / garbage `"Best here"` display / ASan crash).
- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.h:196` (`int HighScore[Tide::Maps] = {};` — size **`24`**, whereas `Fastest`, `Shiny`, `JobsDone`, `Medals`, `Best`, `Farthest` all use `Tide::Places = 25`!)
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1351` (`"Keep going, as long as it holds"` calls `Board.GoOn(M)` with `Island == Tide::Homemade == 24`)
  - `Game/Source/WipeoutBuggy/TideCurseShow.cpp:56` (`Bargains()` reads `HighScore[Island]`)
  - `Game/Source/WipeoutBuggy/TideCurseShow.cpp:100` (`EndScore()` reads `HighScore[Island]`, called from `TidePages.cpp:353`)
- **How to trigger:** Win any custom island (`Island == 24`) and click `"Keep going, as long as it holds"`. On the first Bargains screen (and on losing in Endless), `HighScore[24]` reads past the end of the 24-element `HighScore` array into `bNewScore`/padding/`Guest`. *(Note: `FTideBoard::Save()` at `TideBoard.cpp:85` returns early when `Drawn()`, so there is no OOB write there, only the OOB reads in `TideCurseShow.cpp:56, 100`.)*
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.h
+++ b/Game/Source/WipeoutBuggy/TideBoard.h
@@ -193,7 +193,7 @@ struct FTideBoard
 	void KeepCurses();
 	void ResumeCurses();
 	/** The best score after the last wave on each island, on any level. */
-	int HighScore[Tide::Maps] = {};
+	int HighScore[Tide::Places] = {};
 	bool bNewScore = false;
```

*(Also consider hiding `"Best here"` when `Drawn()` since custom-island Endless scores are never written to `HighScore`.)*

---

### M2. Custom islands with `First wave > 1` lock out Hero switching, auto-launch Wave 1 on frame 1, show wrong Leave prompt, and suppress quirk intro toasts
- **Severity:** **High** — directly breaks gameplay setup on every custom island with `Dial::First > 1`.
- **Where:**
  - `Game/Source/WipeoutBuggy/TideDefense.cpp:22` (`if (Map == Homemade) Wave = OwnFirst - 1;`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:648` (`if (Game.Wave > 0) { Refuse("You can change drivers before the first wave"); return; }`)
  - `Game/Source/WipeoutBuggy/TidePaint.cpp:539, 545` (driver tray greys out / hides swap because `Game.Wave > 0`)
  - `Game/Source/WipeoutBuggy/TideCard.cpp:144, 155` (same `Game.Wave > 0` check)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:598` (`if (bAuto && ... && Game.State == Tide::Phase::Ready && Game.Wave > 0 && (Delay -= Dt) <= 0) Launch(M);` — `Delay` starts at `0`, so with auto-start on, Wave `First` launches immediately on the very first frame before the player can place a tower!)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:835` (`Back()` shows `"Leave now?"` confirm dialog before anything was played because `Game.Wave > 0`)
  - `Game/Source/WipeoutBuggy/TideQuirkShow.cpp:165` (`if (B->Game.Wave == 0)` never announces the island's quirk rule on `First > 1`)
- **How to trigger:** Create or play any custom island with `Dial::First = 10` (so `Game.Wave == 9` before Wave 10 begins).
  1. Try to switch Hero before sending Wave 10 -> refused with `"You can change drivers before the first wave"`.
  2. Have auto-start (`bAuto`) enabled -> Wave 10 starts immediately with zero towers placed.
  3. Press Escape -> Leave -> prompted with `"Leave now?"` even though no waves or towers exist.
- **Suggested fix:** Add `bool Fresh() const { return Wave <= (Map == Homemade ? OwnFirst - 1 : 0); }` on `Tide::Match` and replace the `Game.Wave == 0` / `Game.Wave > 0` "before first wave" checks at `TideBoard.cpp:145, 598, 648, 835`, `TidePaint.cpp:539, 545`, `TideCard.cpp:144, 155`, and `TideQuirkShow.cpp:165`.

---

### M3. Cancelling a `Bend` (or `Rubber`) drag with Escape / Gamepad B leaves `Laid` stale on screen and breaks Bend hit-testing
- **Severity:** **Medium** — visible ghost road desynced from corners and broken mouse hit-testing until another edit occurs.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:350` (`Press`), `:683-697` (`Over`), `:218` (`Begin`)
- **How to trigger:** In Workbench with **Bend** tool, drag a corner away from its original position (`Over()` at `:684` updates `Laid` live while `bDown` is true). While still holding the mouse button (`bDown == true`), press Escape (or Gamepad B). Line `:350` resets `D = Was` and `bDown = false`, but does **not** rebuild `Laid`. `Over()` now draws the cancelled road path from stale `Laid` while drawing corner dots from `D.Roads`, and `Begin()` (`:218`) hit-tests clicks against the stale `Laid` path.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -347,7 +347,7 @@ bool FTideMaker::Press(SMenuScreens& M, FKey Key, bool bRepeat)
 	if (bBack && Page == EPage::Bench)
 	{
 		// First what is in the hand, then the pen, then the page.
-		if (bDown) { bDown = bMouse = false; Stroke.clear(); D = Was; HeldRoad = HeldCorner = -1; M.Sound(TEXT("ui_back"), 2); return true; }
+		if (bDown) { bDown = bMouse = false; Stroke.clear(); D = Was; HeldRoad = HeldCorner = -1; Laid.clear(); for (const auto& R : D.Roads) { Laid.emplace_back(); Laid.back().Lay(R); } M.Sound(TEXT("ui_back"), 2); return true; }
 		if (bPen) { bPen = false; M.Spots.Focus("Tab0"); M.Sound(TEXT("ui_back"), 2); return true; }
```

---

### M4. `Terrain::Feel()` has the same O(Cells × RoadSamples) `Trail::At()` bottleneck as Finding #10
- **Severity:** **Medium** — adds another ~4–8 million `Trail::At()` + `sqrt` calls on long zigzag custom islands when starting a match (`FTideBoard::Begin` -> `CoursesOn(Homemade)` -> `TerrainOn(Homemade)`).
- **Where:** `Game/Source/WipeoutBuggy/TideCourses.cpp:71-78`
- **How to trigger:** Play the same `Sum = 17,000` zigzag custom island from Finding #10. `Terrain::Feel()` runs an outer loop over `W * H = 96 * 54 = 5,184` grid cells and, inside each cell, iterates every road sample (`M = max(12, int(R.Length / 10))`, up to ~1,700 samples across all roads), calling `S.Roads[R].At(float(K) / M * R.Length)` and `Distance()` (`sqrt`) ~8.8 million times!
- **Suggested fix:** Precompute all sampled road points into a flat `std::vector<Point>` once before the `Y`/`X` loops and compare squared distance (`dx*dx + dy*dy`).

---

### M5. `UsualCoins()` sums unplayed `ByHand` waves `1 .. First - 1`, inflating starting XP
- **Severity:** **Medium** — compounds Finding #16; even if a draft was crafted before #16's fix or has unmended waves `< First`, `UsualCoins()` (`TideMakerPlay.cpp:129-131`) loops `for (int W = 1; W < First; ++W)` calling `WaveOf(D, W)`, so unreachable hand-made waves `< First` directly boost starting XP when `Dial::Pay == 0`.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:129-131`
- **How to trigger:** Add 60-rider/boss hand-made waves on waves 1–5, then raise `Dial::First` to `10` with `Dial::Pay == 0` ("Usual") -> starting XP jumps based on waves the player will never fight.
- **Suggested fix:** Fixing Finding #16 in `Mend()` removes `ByHand` entries `< First`; additionally, having `UsualCoins()` ignore `D.ByHand` for `W < First` (using standard wave progression instead) guarantees unreachable hand waves can never skew starting XP.

---

### M6. `ShowFriend()` has no `"Continue wave X"` button for a saved friend's island
- **Severity:** **Low-Medium** — returning to a friend's island mid-game gives no way to resume from the Maker UI (clicking `"Play it"` restarts from wave 1 and overwrites the save).
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1280-1305` (`ShowFriend`), compare with `ShowShelf` (`:1269-1276`)
- **How to trigger:** Paste a friend's island -> play past wave 1 -> Escape -> Leave (returns to `ShowFriend`, especially after Finding #9's fix). `ShowFriend` only renders `"Play it"` (calls `Play(M, Guest)` -> starts from wave 1) and `"Keep it"`, with no `"Continue wave X"` button.
- **Suggested fix:** Check `const int Wave = Waits(Guest);` in `ShowFriend` and show `"Continue wave %d"` calling `Board.Resume()` when `Wave > 0`, matching `ShowShelf`.

---

### M7. End screen (`ShowEnd`) displays wrong wave numbers on custom islands with `First wave > 1`
- **Severity:** **Low-Medium** — misleading loss/stat text on every custom island starting past wave 1.
- **Where:** `Game/Source/WipeoutBuggy/TidePages.cpp:259, 271`
- **How to trigger:** Create a custom island with `First = 20, Waves = 10` (`WavesOn` returns `OwnWaves = 29`). Lose on the very first wave (Wave 20). Line `:259` prints `"My island held for 19 of 29 waves"` (claiming 19 waves were cleared when 0 were!) and line `:271` prints `"20 waves"`.
- **Suggested fix:** On `Drawn()` islands, subtract `Tide::OwnFirst - 1` from `Game.Wave - 1` and from `WavesOn(Island, Level)` (or display the actual wave range cleared).

---

### M8. Random-name Dice button wipes `D.bProven = false`, contradicting typed renaming
- **Severity:** **Low** — inconsistent UX: typing a new name preserves the proven checkmark (`TideMakerShow.cpp:322-325`, `// Another name doesn't make it another island.`), while clicking the Dice button (`:756`) calls `Change(...)` -> `Settle()`, which sees `Mine[Here] != D` (since `Draft::operator==` compares `Name` at `TideMaker.cpp:99`) and clears `D.bProven = false`.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:756`, `:155-156`, `:322-325`; `TideMaker.cpp:99`
- **How to trigger:** Win one of your islands (`bProven == true`), open it in the Workbench, click the Dice icon next to the name -> `"You have won it"` immediately disappears.
- **Suggested fix:** Have the Dice button update `D.Name` directly (like `Written()` at `:324-325`) with `KeepIn = 2` instead of going through `Change()`/`Settle()`.

---

### M9. Clicking an invalid spot with the Square tool while `!D.bSquares` still switches to manual squares, wipes `bProven`, and plays `ui_click`
- **Severity:** **Low** — unintended mutation on an invalid click.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:227-229`, `Game/Source/WipeoutBuggy/TideMaker.cpp:465-480` (`Mark`)
- **How to trigger:** Open a proven island with automatic bonus squares (`D.bSquares == false`, `D.Squares.empty()`). Select the **Square** tool and click on water or outside the island. Both `Begin()` (`:228`) and `Mark()` (`:468-469`) flip `N.bSquares = true`, populate `N.Squares = GoodSquares(N)`, and set `N.bProven = false` *before* checking `Fits(...)` at `:476`. Even though `Mark()` returns `false`, `Next != D` is true, so `Change()` commits manual squares, wipes `bProven`, and `:229` sees `D.Squares.size() != Count` (`> 0 != 0`) and plays `ui_click` instead of `ui_back`.
- **Suggested fix:** Check validity (either hitting an existing square or passing `Fits` + spacing + `MostSquares`) before mutating `D.bSquares`, `D.Squares`, and `D.bProven`, and remove the redundant `if (!N.bSquares)` setup from `TideMakerShow.cpp:228`.

---

### M10. `FTideMaker::Past` undo stack is uncapped for Draw, Bend, Pond, and right-click Rub edits
- **Severity:** **Low** — minor memory growth in long Workbench sessions.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:280, 290, 375` vs `Remember()` at `:136-140`
- **How to trigger:** `Remember()` caps `Past` at 60 entries (`:139`), but `End()` (`:280, 290`) and right-click `Rub()` (`:375`) push directly via `Past.Add(Was)` without enforcing the 60-entry limit.
- **Suggested fix:** Add a helper `Remember(const Tide::Draft& Snap)` (or cap `Past` in one place) and use it at `:280, 290, 375`.
