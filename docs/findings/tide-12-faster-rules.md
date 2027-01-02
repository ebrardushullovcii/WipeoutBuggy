# Tower Defense Job 12: Faster rules

- **Branch:** `tide-jobs/12-faster-rules-vm3`
- **Base commit:** `befa6b4a` (`origin/claude/project-thread-u5ix0m`)
- **Final code commit:** `7e635a59` (plus this report commit)
- **Hands-off files touched:** None (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand` untouched; `harness/tide/play.cpp` untouched and still passes `Seed` to `Game.Begin`).

## Summary of results

All measurements use the exact standalone C++20 build command (`g++ -std=c++20 -O3 -march=native -pthread -Werror=shadow`):

```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -Werror=shadow -I$S \
  harness/tide/profile_rules.cpp \
  $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp \
  -o /tmp/profile_rules
/tmp/profile_rules bench 5
/tmp/profile_rules check 500
```

### 500-game bit-exact checksum (all 13 islands, all 4 difficulties, twists, heroes, prizes, workshop)

| Build | Games | Wins | Exact checksum | Total time | ms / game | Speedup |
|---|---:|---:|---|---:|---:|---:|
| Baseline (`befa6b4a`) | 500 | 409 | `0x5cb185c957f4802a` | 382,063.89 ms | 764.128 ms | 1.00× |
| After Commit 2 (`863f480c`) | 500 | 409 | `0x5cb185c957f4802a` | 198,378.00 ms | 396.756 ms | 1.93× |
| After Commit 3 (`0c32bc33`) | 500 | 409 | `0x5cb185c957f4802a` | 185,510.29 ms | 371.021 ms | 2.06× |
| Final (`7e635a59` / `a1c26ccb`) | 500 | 409 | `0x5cb185c957f4802a` | **151,687.58 ms** | **303.375 ms** | **2.52× (-60.3%)** |

### 20-tower late-wave benchmark (quiet machine, median of 5 runs each)

| Scenario (20 maxed towers + hero + prizes) | Steps | Peak units | Peak traps | Baseline (`befa6b4a`) | Final (`7e635a59`) | us/step (before -> after) | Speedup | Exact hash |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Sunscreen Bay W25 | 955 | 9 | 26 | 15.32 ms | 7.04 ms | 16.05 -> 7.38 | 2.18× | `0x93fff38419e1f623` |
| Lazy River W30 | 1,206 | 15 | 26 | 18.38 ms | 7.28 ms | 15.24 -> 6.04 | 2.52× | `0x08182d8fd397feee` |
| Four Winds W30 | 1,148 | 18 | 20 | 10.47 ms | 3.87 ms | 9.12 -> 3.37 | 2.71× | `0x3378f35026a96cff` |
| King's Stage W30 | 1,144 | 12 | 43 | 10.41 ms | 3.83 ms | 9.10 -> 3.35 | 2.72× | `0x8c93226b3d09dadb` |
| King's Stage W40 | 1,784 | 36 | 43 | 31.62 ms | 15.20 ms | 17.72 -> 8.52 | 2.08× | `0x85a1a48a0c8de440` |
| Four Winds W45 | 2,458 | 47 | 29 | 40.24 ms | 23.13 ms | 16.37 -> 9.41 | 1.74× | `0x380c126f9be7fc8c` |
| King's Stage W65 | 2,400 | 48 | 43 | 51.35 ms | 22.38 ms | 21.39 -> 9.32 | 2.29× | `0x060872b33af0c35d` |
| Four Winds W75 | 1,724 | 49 | 28 | 31.54 ms | 19.08 ms | 18.29 -> 11.06 | 1.65× | `0xcf95d8044b36c4cf` |
| **Total (8 waves)** | **12,819** | | | **209.33 ms** | **101.81 ms** | | **2.06× (-51.4%)** | **`0x94408cc6e68a9926`** |

## What was slow (profile breakdown)

`gprof` on the baseline 20-tower late waves showed:
1. **`Match::Route` + `Distance` (72.8M calls) + `Segment` (19.8M calls) + `Trail::From` (431k calls): ~67% of CPU.** Every hero drive request rebuilt the entire 96×54 `Open` grid (or 192×108 fine grid) from scratch, cleared 40–160 KB of A* `Cost`/`Back` arrays, scanned all cells for `First` even when the local 5×5 neighborhood already seeded the heap, and probed long blocked sightlines step-by-step from `K = 1..N`.
2. **`Match::Elbow` + `std::sort`: ~14% of remaining CPU.** Sorted `Queue` with `std::sort` every tick across all roads even though `Pack` is already nearly ordered along each road.
3. **`Match::Move(Thing&, float)` + `Owner()`: ~11% of remaining CPU.** Scanned the full `Pack` and linear-scanned `Towers` via `Owner()` for every trap/thing on every tick (4.47M `Move` calls in 15 bench runs), even when no unit was near the trap's road segment.
4. **`Trail::At` (1.4M calls) + `Trail::Side` (376k calls) + `Spot` + `TideEvents`: ~7–8%.** Binary-searched `Lengths` on every `Trail::At`, called `Trail::Side` even when `U.Lane == 0`, re-walked `Roads[R].At(S)` on every trap placement in `Match::Spot`, and rebuilt `ShortCut(Road)` / `Ring` path every tick during those events.
5. **Per-call heap allocations in `Near`, `Pick`, `Group`, `Fire`, `Mingle`: ~4–5%.** Allocated and freed temporary `std::vector<Unit*>` objects on every tower shot and splash query.

## What changed (one commit per finding)

1. **`5db3f0ba` — `harness/tide/profile_rules.cpp`**: Added the 500-game bit-exact checksum harness (`check 500`) and 8-scenario 20-tower late-wave benchmark (`bench`).
2. **`863f480c` — `TideHeroes.cpp`**: Cached the `RouteCell=20` and `FineCell=10` `Open` grids keyed by roads and tower positions, stamped tower clearances only over each tower's bounding box, added squared-distance pre-filters, and reused `thread_local` search buffers in `Match::Route`. (500-game: `764.128 -> 396.756 ms/game`, 1.93× faster.)
3. **`0c32bc33` — `TideIslands.h`, `TideIslands.cpp`, `TideAttack.cpp`**: Inlined `DistSq` and `Distance` in `TideIslands.h`, added 128-bucket O(1) segment lookup to `Trail::At`, and precomputed `SegDelta`/`SegLenSq` with squared-distance skips in `Trail::From`. (500-game: `396.756 -> 371.021 ms/game`.)
4. **`37cda04c` — `TideHeroes.cpp`**: Skipped the full-grid `First` scan in `Match::Route` when the 5×5 local seed already populates `Heap`, checked `Past(P)` before `Dry(P)`, cached `Inland()` in `RouteDry`/`CanSqueeze`/`Rolls`, and probed `N/2`, `N/4`, `3N/4` first in `Sees()` to reject blocked sightlines early. (Late-wave bench: `130.33 -> 117.90 ms`.)
5. **`cb2fd161` — `TideDefense.cpp`**: Bucketed `Match::Elbow` by road in reverse `Pack` order and sorted each nearly-sorted bucket with insertion sort (preserving the exact `(Way, Along, ptr)` order and global `J % 2` tie-breaker), and skipped `Trail::Side()` in `Match::Step` when `LaneShift == 0.f`. (Late-wave bench: `126.73 -> 116.08 ms`.)
6. **`f0fae20e` — `TideHeroes.cpp`**: Replaced per-call `Cost.assign`/`Back.assign` (40–160 KB writes) in `Match::Route` with a generation counter (`Stamp`/`Gen`) and cached `Distance(MidAt(J), To)` per visited cell. (Late-wave bench: `119.97 -> 116.09 ms`, 50-game: `342.31 -> 329.09 ms/game`.)
7. **`7e5496fa` — `TideDefense.h`, `TideDefense.cpp`, `TideAttack.cpp`**: Added `Match::StepThings(float Dt)` to build a compact per-road index of active units (`{Along, Unit*}`) with min/max `Along` bounds once per tick, cached consecutive `Owner()` lookups, and skipped `Owner()` for `Butter`/`Swell`. (Late-wave bench: `116.01 -> 104.65 ms`.)
8. **`7e635a59` — `TideDefense.h`, `TideIslands.h`, `TideIslands.cpp`, `TideAttack.cpp`, `TideRiders.cpp`, `TideEvents.cpp`**: Replaced heap-allocated `std::vector<Unit*>` returns in private `Match::Near`/`Match::Pick` and `Fire`'s `Group`/temp vectors with a re-entrant stack-allocated `Match::UnitList` (64-pointer inline buffer + `operator std::vector<Unit*>() const` so callers such as `TideLegends.cpp` compile seamlessly), precomputed `Trail::Spots` for `Match::Spot`, reused buffers and skipped empty `Butter` scans in `Match::Mingle`, and cached `ShortCut(Road)` and the `Ring` polyline in `TideEvents.cpp`. (Final: `101.81 ms` on 20-tower bench, `303.375 ms/game` on 500-game check.)

## How it was proven

- **Bit-exact 500-game checksum**: `0x5cb185c957f4802a` (`409` wins of `500`), identical bit-for-bit to baseline `befa6b4a`.
- **Bit-exact 8-scenario 20-tower late-wave hash**: `0x94408cc6e68a9926`, every scenario identical to baseline `befa6b4a`.
- **Shadow warning check**: compiled cleanly with `-Werror=shadow`.
- **`OUT=/tmp/tide-check bash harness/tide/check.sh`**: all 6 checks passed (`good towers`, `good merges`, `good fuzz`, `good level 1: 80%`, `good level 2: 56%`, `good level 3: 18%`).

## What stays unproven

- MSVC / Windows Unreal editor compilation and in-game frame timing with the full Slate/3D board rendering (`TideBoard`, `TideWorld`, `TideCrew`).
- Performance on the three newer islands and legend/talent mechanics merged later on `origin/claude/project-thread-u5ix0m` (`c8a61824`); `UnitList` includes `operator std::vector<Unit*>() const` for compatibility with `TideLegends.cpp`, but that merge was not compiled inside this branch to preserve the clean `befa6b4a` baseline comparison.
