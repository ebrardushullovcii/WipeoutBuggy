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
- The first run can include `towers` as a list of [kind, square, path, tier] or [kind, x, y, path, tier] and any run can include `give` as a list of [card, level]. For race comparisons add `-RaceOldLandings` to one of two otherwise identical race tests.
