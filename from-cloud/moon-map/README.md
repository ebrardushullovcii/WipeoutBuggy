# The moon map, imported in the cloud

**Files to fetch, not to merge.** The map from PR 165, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** T3's branch `after` at `96faec33`, which already has PR 175, then PR 177 at `6017f159` with its `fading-gravity.patch`, and PR 165 at `17e5d800`. The files were imported on `next` at `4dfb11a4`
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

**On `after` from 5704d066 on, skip steps 1 to 3 below.** The code, tables and ground are in it already. New are `edge-fix.patch` and `closer-squares.patch`.

## New: ten tower squares closer to the roads

Ten of the 35 squares were more than 36 m from any road, about as far as a normal tower reaches. Ten squares in four groups moved to the roads: the nose four, the chin bend pair, the brow pair and the hairline pair. Their numbers and groups stay the same.

1. From the top folder, on `after` at 5704d066 or newer: `git -c core.autocrlf=false am --3way from-cloud/moon-map/closer-squares.patch`. It's one commit with the map, the tables, the walking grid and the plan.
2. Unpack `moon-map.tar` in `Game/Content` again, over the old files. **Both belong together:** the game reads the squares from the level, so with the old level they stay where they were, and the walking grid no longer fits.

| | Before | Now | Coast |
| --- | ---: | ---: | ---: |
| Middle square to the nearest road | 31 m | 27 m | 17 m |
| Squares within 25 m of a road | 4 | 12 | 31 |
| Squares more than 36 m away | 10 | 3 | 0 |
| Metres of road within 36 m, all squares added up | 1,051 | 1,584 | 2,309 |

Checked: the ground is level under every square, road 2 got slightly steeper (13.4% instead of 12.1%), no other road did, a car still gets through everywhere, and surfers reach the tank from all 720 places round the edge. The new squares keep at least 10 m from the line where cars cut the bends.

**How it plays,** medium, new car, good setup, on `after` 5704d066 with the balance thread's newest tables: 32 of 40 won in the simulator (80%, range 65 to 90), with the old squares 17 of 24 (71%, range 51 to 85). In the real Unreal the robot won 2 of 4 rounds, and the new level loads and runs without a crash.

## Put it in

1. **First** `after`, then PR 165. It merges without conflicts.
2. **What PR 165 still lacks,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/moon-map/for-the-game.patch`. Other new maps add rows at the end of the same tables. If they clash, keep all rows.
3. **The ground:** copy `art/map-moon/data/ground-moon.bin.gz` to `data`. Without it the game still runs, but every surfer stays on the roads and only the log says so ("Walking grid: … is missing").
4. **The imported files:** unpack `moon-map.tar` in `Game/Content`. It only holds the moon's own files, see `moon-map-new-files.txt`.

It uses three things the game already has: `Art/Map/Water_tank` and `Water_tank_trim`, the coast's tank, and `Art/Materials/M_Sky` and the other shared materials. They aren't in here.

## What's in the patch

- `Game/Tools/maps/Moon.json`, the import settings: plain colours, a dark sky, no water, and the burp hole's speed from `launch.json`
- The moon's and Black Run's rows in the tables, and a `Race` row in `unlocks.csv`. **The moon opens after the dam for now,** because the ski valley isn't in the game yet. Later it should be `Ski`
- `build_content.py` no longer needs plants on a map without any
- `grid.py` knows the moon, and `ground-checked.json` says it passed: no place is too steep, and the grid is the same as in PR 165
- 84 test drives in `Game/Tests/drives-Moon.json`, and `-DriveAir=0.4 -DriveFlip=4` for `-DriveTest`. Without them the moon has normal gravity in test drives, because its trick only runs in a round

## Checked in the cloud, without pictures

- **It compiles** without errors, and `MoonTrick.cpp` has no name that hides another one
- **Nine rounds with the game's real content,** all 15 waves on Medium, played by the robot, and the same nine on the giant dam, which has the same waves. No crash. On the moon the robot's car stood still once and was put back on the road twice. That was before the 30 waves
- **Five earlier rounds without the content** ran through too. WHY came in wave 9 and its fall hurt surfers
- **84 test drives** with the moon's gravity: 171 clean landings, 2 crashes, never stuck. The burp hole throws 312 m far and 42 m high, in 9.3 seconds, into the right eye

## Fix the edge first

**Driving over the moon's edge never did anything.** `MoonTrick.cpp` works out which way is outwards from numbers so small that `GetSafeNormal` turns them into zero, so the edge never reacts. 35 m further on, the game puts the car back like anywhere else.

From the top folder, on `after` (fits 5704d066): `git -c core.autocrlf=false apply --ignore-whitespace from-cloud/moon-map/edge-fix.patch`. It changes one line.

- **Before:** in 8 rounds in Unreal, cars left the map 8 times
- **After:** 0 times in 3 rounds. In 40 rounds in the simulator, cars came in on the other side 66 times, at the same speed. One still got out, probably while gliding with the giant fan, which the edge leaves out

## The moon has waves of its own now

With the dam's 30 waves it was too hard: a good setup won 7 of 40 on Medium. Its roads are a fifth shorter, so everybody arrives sooner and the Surfer King faces the towers for less time.

**70% of the surfers, the same XP per wave, and 75% of the health in wave 30.** With that and the working edge, a good setup wins 42 of 80 (52%, range 42 to 63), and the goal is about 50. The robot in Unreal won 5 of 11. The rows come with the balance thread's next pull request, they aren't in here.

## Look at this on the PC

1. How it feels: 0.4 of gravity, the camera on long flights, the edge, WHY. None of that can be judged here.
2. The Visual Studio build, frame rate and packaging.
