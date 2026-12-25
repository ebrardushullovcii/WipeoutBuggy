# Headless race simulator

Runs full 7- or 8-car races on Salt Rush and Pipe Dream without Unreal, compiling the game's own `BuggySim.cpp`, `RaceTrack.cpp`, `RaceBrain.cpp`, and `RaceHunt.cpp` with the tables in `data/` and the exported 3D track geometry.

## What it needs

- Python 3 and a C++20 compiler with pthreads. The build uses `clang++` by default. Set `CXX=g++` to use GCC. No Unreal or GPU.
- To export track geometry (once per track change): Blender 5.3 (or Python 3.13 with `bpy` 5.3 and `numpy`) and the `.blend` files under `art/`.

## Make the tracks' geometry

The exported meshes are ~68 MB (`SaltRush.bin`) and ~73 MB (`PipeDream.bin`), so they are not in Git. Generate them once into `work/race-sim`:

```sh
for t in SaltRush PipeDream; do
  python3 -I sim/drive/export_world.py "$t" work/race-sim
done
python3 Game/Tests/race-sim/prep_race.py work/race-sim
```

If `bpy` lives inside Blender instead of `python3`, replace the `python3 -I ...` line with:

```sh
blender -b --python-expr "import runpy, sys; sys.argv = ['export_world.py', '$t', 'work/race-sim']; runpy.run_path('sim/drive/export_world.py', run_name='__main__')"
```

## Run races on both tracks

From the repo root (builds against the current `Game/Source/WipeoutBuggy` and runs 100 races on each track on 2 threads):

```sh
python3 Game/Tests/race-sim/build_sim.py work/race-sim && for t in SaltRush PipeDream; do nice work/race-sim/race_sim . work/race-sim/$t.race.txt work/race-sim/$t.bin 100 2 1 5 1; done
```

Arguments: `race_sim <repo> <world.race.txt> <world.bin> <num_races> [threads=2] [seed0=1] [dump_stuck=10] [with_player=1]`.
Set `with_player=0` for 7 rivals only (every rival runs to the finish; with `with_player=1`, a `RaceBrain` car with `Human` plays the player's slot).

## What the numbers mean

- **Stuck total / Rivals only**: how many times `Watch()` triggered a `"stuck"` rescue (no 3 m forward progress within `StuckSeconds`), plus per-start and per-race rates.
- **Falls/Rescues total (stuck share)**: every rescue (`stuck`, `missed the jump`, `off the course`, `fell off the shortcut`) and what share of them were `"stuck"`.
- **Wipeouts / Cuts / Self back-outs**: knockouts from damage, shortcut runs started, and times `RaceBrain` triggered its own back-out maneuver without needing a rescue.
- **Finished / Avg winner time / Avg finish time**: cars that crossed the finish before `GiveUpSeconds` after the leader, average winning time, and average finishing time of finishers.
- **Stuck by cause bucket / by `|U|` / by racer / Top hit pieces**: breakdown of stuck events by diagnosed pattern, lateral distance from the road centreline (`|U|`), rival, and last solid/trunk piece touched before getting stuck.
- **Sample stuck event timelines**: 0.2 s snapshots leading up to the first `dump_stuck` stuck events (`S`, `U`, speed, forward speed, heading offset `off`, throttle/steer, grounded wheels, uprightness `up`, spin/slip/cut state, `MarkAge`, and recent hit).

## What it can't show

- **Chaos physics**: rigid-body contacts, car-to-car pushes, flips, and wheel friction are simplified in `race_sim.cpp` and `sim/drive/world.h`, not Unreal's Chaos solver.
- **Track surprises & dynamic props**: no Pipe Dream surprises (bathtub, sneaking forest, toll booth), moving obstacles, or visual/camera/audio issues.
- **Real human driving**: `with_player=1` uses `RaceBrain` with `Human`, not a real player's lines or item timing.
- **Exact Unreal parity**: treat trends and stuck-cause traces as a fast filter, then confirm changes in Unreal's own `RaceTests`.
