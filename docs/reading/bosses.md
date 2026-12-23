# Reading review: boss pull requests #183 and #185

Bigger or uncertain issues found while reading pull requests **#183** (`claude/project-thread-u2dbax`) and **#185** (`claude/project-thread-kzow2v`) against `next` without compiling in Unreal.

Certain, small fixes were committed directly:
- **#183 fixes:** on `read-bosses` (branched from #183)
- **#185 fixes:** on `read-bosses-185` (branched from #185)

---

## Pull request #183 (Kite Captain, Shark Rider, Surfer King)

1. **`Game/Source/WipeoutBuggy/BossMoves.cpp:397-402` and `Game/Source/WipeoutBuggy/Crowd.cpp:556` — Kite Captain takeoff height transition depends on how `Take_Off` is authored**
   - **What goes wrong and when:** During `Fall`, `Crash`, `Down`, and `TakeOff`, `S.Lift` stays `0.f` and `S.Pos.Z` sits on the ground. When `TakeOff` finishes, `EndAct(S)` sets `S.DownUntil = Now`, and on the next frame `ACrowd::Move()` interpolates `S.Lift` from `0.f` back to `430.f` (`CaptainHeight`) at rate `1.8f` (~2 s). If the `Take_Off` clip already lifts the mesh from ground level up to 4.3 m (the inverse of `WipeoutA`, which starts up in the air while standing on the ground), he will snap 4.3 m down to the ground on the frame `TakeOff` switches to `Run` and then float slowly back up.
   - **Certainty:** Uncertain until `kite-captain.glb`'s `Take_Off` clip end height is checked in Unreal.

2. **`Game/Source/WipeoutBuggy/BossMoves.cpp:14-18` — `FBossMoves::Table()` caches `boss_moves.csv` once in a `static const TMap`**
   - **What goes wrong and when:** Unlike `FFreshBosses::Usual()`, which reads `FGameData::Get().Table("boss_moves")` dynamically, `FBossMoves::Table()` copies all rows into a `static const` local map on first call. If `FGameData::Reload()` is called during a session after editing `data/boss_moves.csv`, the five older bosses keep using the old table values until the game restarts.
   - **Certainty:** Certain when `FGameData::Reload()` is used.

3. **`Game/Source/WipeoutBuggy/BossMoves.cpp:547-549` — Surfer King's `BigWave` tower hit has no vertical (`Z`) check**
   - **What goes wrong and when:** When the wave launches, every standing tower within `WaveTowers` (25 m) in 2D (`FVector::Dist2D`) takes `WaveKnock` damage, with no height check (unlike `StrikeAhead()`, which requires `FMath::Abs(At.Z - Floor) < 600.`). On the Giant Dam, where King's Road runs 10–20 m below upper ledges and tower platforms, or on high cliffs on Coast/Redwater, towers far above the wave still take damage.
   - **Certainty:** Certain on multi-level maps; whether intentional is a design call.

4. **`Game/Source/WipeoutBuggy/BossMoves.cpp:434,445,509` and `Game/Source/WipeoutBuggy/Bosses.cpp:191` — `LaneRoom` (400 cm) gate on narrow Dam and Redwater roads**
   - **What goes wrong and when:** Shark Rider refuses to dive when `Room(S.Road, S.Along) < 400 cm`, and `FindWayUp()` skips towers and landing spots with `Room < 400 cm`; Surf Van also keeps its doors shut below `400 cm`. If long stretches of Redwater's canyon or the Dam's roads measure under 4 m half-width in `MeasureRoads()`, Shark Rider may rarely dive and Surf Van may hold its doors shut along those stretches.
   - **Certainty:** Uncertain without the actual `MeasureRoads()` widths from Unreal on Redwater and Dam.

5. **`Game/Source/WipeoutBuggy/Crowd.cpp:1` and `Game/Source/WipeoutBuggy/Crowd.cpp:415` — Merge conflict with `next`**
   - **What goes wrong and when:** `next` added `#include "ProfilingDebugging/CpuProfilerTrace.h"` and `TRACE_CPUPROFILER_EVENT_SCOPE(WB_ACrowd_Advance)` at the same two lines PR #183 edits in `Crowd.cpp`. Merging #183 into `next` will require keeping both sides in those two hunks.
   - **Certainty:** Certain (verified with `git merge-tree`).

---

## Pull request #185 (Lord Thermidor, Big Brenda, Excess Baggage, Cuckoo Klaus, Planet Gouda + `hooks.patch`)

1. **`Game/Source/WipeoutBuggy/FreshBosses.cpp:316` and `Game/Source/WipeoutBuggy/FreshFights.cpp:1010` — Freezing or forcing a stop on Planet Gouda mid-`Air` or Excess Baggage mid-`Hang` aborts the move mid-air**
   - **What goes wrong and when:** When `Now() < S.StopUntil && !M.bDown`, `FFreshBosses::Move()` calls `Over(S, M)`. If a tower freezes Planet Gouda while she is 15 m up in `Air` (mid-hop), `Air` is aborted without setting `S.Along = M.Landing`, so she freezes in mid-air and then pulls backwards toward her pre-hop `S.Along` while falling when unfrozen. Same for `Float` (Moon weightlessness) and for Excess Baggage's `Hang` if frozen while the car is mid-jump.
   - **Certainty:** Certain when frozen during `Air`, `Float`, or mid-jump `Hang`.

2. **`Game/Source/WipeoutBuggy/FreshFights.cpp:917,1028` and `Game/Source/WipeoutBuggy/FreshBosses.cpp:316` — Stunning Planet Gouda during her post-`Belly_Out` refill `Inhale` sends her straight back into an 8 s `Belly_Loop`**
   - **What goes wrong and when:** After `Belly_Loop` (8 s, 1.5x damage) -> `Belly_Out`, `M.Asked = "Inhale"` and `M.bRefills = true` start `Inhale` to refill her ring (`Left(M) < 4`). `Do(S, M, "Inhale")` clears `M.Asked` and sets `M.bDown = false`. If a freeze or The Big Hunk interrupts `Inhale`, `Over(S, M)` cancels it; on the next unfrozen frame, `Left(M) < 4` with `M.Asked != "Inhale"` immediately puts her back into `Belly_In` -> `Belly_Loop` for another 8 s at 1.5x damage.
   - **Certainty:** Certain when frozen or wrestled during a refill `Inhale`.

3. **`Game/Source/WipeoutBuggy/FreshBosses.cpp:316` and `Game/Source/WipeoutBuggy/WhistlerAct.cpp:699` — The Big Hunk wrestling a fresh boss while `M.bDown` is true fights over pose and state**
   - **What goes wrong and when:** `FFreshBosses::Move()` skips the `Now() < S.StopUntil` branch while `M.bDown` is true (`Tip`/`Belly_Loop`, `Stare_In`/`Stare_Loop`, `Timber_Loop`, `Dizzy`, `Stopped`). The Big Hunk uses `Stop(S, 0.3f, false, ..., true)` and `Pose(S, ESurferClip::Wrestled, ...)` to wrestle a boss. Because `M.bDown` skips `StopUntil`, the boss keeps running its down state and `FFreshBosses::Pose()` overrides `Wrestled` with `M.Clip` until the boss starts standing up (`M.bDown = false`), at which point `StopUntil` cuts the getup short.
   - **Certainty:** Certain whenever The Big Hunk grabs a downed fresh boss.

4. **`Game/Source/WipeoutBuggy/FreshBosses.cpp:270-312` and `Game/Source/WipeoutBuggy/RoundSave.cpp:654-658` — Restoring a saved moment (`PutMoment`) mid-fight loses `FFreshBosses` state**
   - **What goes wrong and when:** `RoundSave.cpp` does not save `FMind` or field state (`Stage`, `Ring`, `Eggs`, `Puddles`, `Hushed`, `Ramps`, `Hand`, `Strikes`). Restoring a moment where Excess Baggage is below 50% or 18% health spawns it at `Stage = 0`, so on the first tick it immediately plays `Burst_1` (and then `Burst_2` if below 18%) and spawns new ramps; Lord Thermidor and Cuckoo Klaus re-drop stage litter; Planet Gouda restores with a full 10-piece ring even if her ring was broken or she was below 33% (14 pieces); packed towers unpack.
   - **Certainty:** Certain on F3 moment restore during a fight with any of the five bosses.

5. **`Game/Source/WipeoutBuggy/FreshFights.cpp:229` — Lord Thermidor's roll wall-stop requires `Crowd->Grid.CanWalk(S.Flat())` to be true**
   - **What goes wrong and when:** During a roll, `bSolid` checks `(Crowd->Grid.CanWalk(S.Flat()) && !Crowd->Grid.CanWalk(Ahead))`. On a map without a baked `WalkGrid` (such as a new map before its grid is generated) or when starting a roll on a narrow bridge where `CanWalk(S.Flat())` is already `false`, walls and drop-offs never stop or tip him, so he rolls off edges.
   - **Certainty:** Certain on maps without a `WalkGrid` or from bridges where `CanWalk` is `false`.

6. **`Game/Source/WipeoutBuggy/FreshBosses.cpp:190,228,243` and `Game/Source/WipeoutBuggy/FreshFights.cpp:792` — Tower damage, packing, and Midnight silence have no vertical (`Z`) check**
   - **What goes wrong and when:** `Strike()`, `Blast()`, `ClosestTower()`, and Cuckoo Klaus's `Midnight` check 2D distance to towers without checking height (`Z`), unlike their car checks (`FMath::Abs(Z) < 700.f`). On multi-level maps (Dam, Redwater, Ski), a boss on a lower road can damage, pack, or silence towers standing on high ledges above them.
   - **Certainty:** Certain on multi-level maps; design call.

7. **`Game/Source/WipeoutBuggy/RoundGame.cpp:580` and `Game/Source/WipeoutBuggy/FreshBosses.cpp:398` — Fresh bosses play both generic `"Wipeout"` and their own beaten sound on death**
   - **What goes wrong and when:** `ARoundGame::SurferBeaten()` looks up boss death cues in its local `Ends` map and falls back to `"Wipeout"` (`surfer_wipeout` + `surfer_voice_wipeout`). Because the five new bosses are not in `Ends`, dying plays `"Wipeout"` in `Beat()` and then plays `Kind.Beaten` in `FFreshBosses::After()` on the same frame.
   - **Certainty:** Certain.
