# Sandcastle approaches and landings

## The rim

The wooden stairs and the soft towers have no collision. The hill has a smooth approach up to its 15 m radius, then a steep skirt that should stay underground. On uneven ground the height under the centre can leave the skirt sticking out of the road. Changing wheel travel or making every wall slippery would leave that edge in place.

At setup the game measures the ground around the foot. The collision and visible sand move together. The hill grows at most 10% taller to avoid turning the entrance into a jump. The crown and objective follow the summit. The soft towers follow the new slope. The Dam has its own hill. The nest and the wheel sink as one piece where their bases would otherwise stick out. The switch on F1's Finds page puts all three back for comparison.

Giant mode changes the picture, the camera and the reach of attacks. The wheels and chassis keep the same dimensions so the car still fits through gates. The bumper car alone has an extra kick off a wall.

## Keeping the spring

A new buggy has half the damping of a fully upgraded one. At the end of travel a second spring helps it avoid bottoming out. Both springs can send the car back up. A fan nearby can prolong the next flight.

On the first wheel contact after at least 0.18 seconds in the air, measure the car's speed along the surface and into it. Keep that reading through compression and rebound for 0.45 seconds. The dampers give full help below 60% of the incoming normal speed and ease off smoothly up to 160%. The two speeds are capped at 5 and 14 m/s. A fast car or a car skimming a slope gets its usual bounce. The Moon keeps its low-gravity suspension. Air steering, takeoff and explicit launch impulses are unchanged.

An upright car rising or falling can no longer get an extra kick from the roof recovery timer. A car hanging still on an edge can still get help. Big air needs a clean jump of 1.4 seconds and 15 m of horizontal displacement. Flips still count on their own.

F1's Driving page sets the landing strength, both speed caps, the upright recovery rule and the distance for Big air. To compare with the old settings put the strength and distance at zero and turn off the upright rule.

## Repeating the tests

- The harness case `calm_landings` compares a buggy, a motorcycle and a monster truck on level ground and two slopes. It checks the same launch with and without extra damping.
- `python Game/Tools/landing_drives.py Coast > Coast.json` prepares the Unreal drives. Run the Coast with `-RoundTest=drives -DriveFile=<absolute path to Coast.json> -DriveTag=Coast -CarStage=0 -benchmark -UseFixedTimeStep -FPS=60`. A round includes the real finds. Repeat with the other map names. `python Game/Tools/landing_drives.py Coast Game/Saved/DriveTests/Coast` reads both output files and flags misses. Start with an isolated test profile.
- On the Dam some tower sites open only as the lake empties. Generate the extra runs with `python Game/Tools/landing_drives.py DamDry` and drive the Dam again with `-DriveTest=all -DriveWater=-50 -Car=new -DriveTag=DamDry` and that file. Pass the path to the DamDry result as the final argument when scoring Dam. The scorer prints each flooded start before using its dry run.
- The first run can include `towers` as a list of [kind, square, path, tier] or [kind, x, y, path, tier] and any run can include `give` as a list of [card, level]. For race comparisons add `-RaceOldLandings` to one of two otherwise identical race tests.

## Unreal results

On Coast, 72 approaches with the starting buggy used six starting speeds, four sizes and three lines. 28 reached the summit before the change and all 72 did afterwards. All 16 vehicle types crossed the stair entrance at 15 m/s in all four sizes. The giant buggy and the regular one have the same contact points.

The table shows the lowest horizontal speed in the six metres around the foot, divided by the speed entering those six metres, with the accelerator down. Each entry is the range over the four sizes, rounded to whole percentages. Above the car's normal top speed it also slows on level ground.

| Start, m/s | Stairs before → after | Sand before → after | Diagonal before → after |
|---:|---:|---:|---:|
| 5 | 18–20 → 100 | 100 → 100 | 31–32 → 100 |
| 10 | 1 → 99 | 96 → 97 | 29 → 100 |
| 15 | 1–2 → 89 | 87 → 91 | 20 → 92 |
| 20 | 8–9 → 84 | 82 → 89 | 20 → 87 |
| 25 | 14–16 → 84 | 79 → 88 | 22 → 87 |
| 30 | 17 → 88 | 74 → 88 | 25 → 93 |

For the landing test the buggy starts above a flat plate with 8.5 m/s upward velocity. Each entry gives every rebound peak in metres above normal ride height, before → after. A dash means no rebound. Count only flights with all wheels off the ground for at least 0.08 seconds. The initial launch is excluded.

| Start, m/s | Normal | 1.25× | 1.5× | 1.8× |
|---:|---:|---:|---:|---:|
| 0 | 1.43, 0.38 → — | 1.42, 0.38 → — | 1.52, 0.40 → — | 1.43, 0.38 → — |
| 5 | 1.13 → — | 1.13 → — | 1.13 → — | 1.13 → — |
| 10 | 1.11 → 0.38 | 1.11 → 0.38 | 1.11 → 0.39 | 1.11 → 0.38 |
| 15 | 1.11 → 1.11 | 1.11 → 1.11 | 1.11 → 1.11 | 1.11 → 1.11 |
| 20, 25 and 30 | 1.10 → 1.10 | 1.10 → 1.10 | 1.10 → 1.10 | 1.10 → 1.10 |

The giant buggy also drove 12 lines towards the castle, four each towards the wheel and the duck nest, and one across each marked tower site on all eight maps. The 296 tower sites include the Dam's three starts that needed a drained lake. Every approach cleared. The lowest horizontal speed on a 15 m/s approach to any nest or wheel was 12.1 m/s. On a separate test plate on each level it kept at least 14.2 m/s over a 12 cm kerb and a 25 cm step, and 11.7 m/s over a 20° ramp. These are samples of approaches, not a survey of every edge on the maps.

With a new buggy, a steady solo driver and the same seed at 60 fps, Salt Rush took 155.51 → 155.64 seconds and Pipe Dream took 171.90 → 171.66. Both differences are below 0.15%. One pair per course checks for a large change and cannot establish identical times.
