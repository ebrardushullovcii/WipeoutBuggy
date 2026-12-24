# How smoothly the maps drive, and the ten fixes that matter most

Test drives by agents in the cloud, 23 December 2026. Numbers 1, 2, 4 and 5 are fixed and numbers 3 and 7 partly, the rest are suggestions. They change ground and objects, never how the cars drive.

**What drove:** all 11 cars, with the game's own driving code from `next`, for 136 hours. 40 hours on the coast, 30 in Redwater, 50 on the dam (half of it with the lake empty) and 120 runs of each race. Drivers were careful, fast, jumping and boosting everywhere, off the roads, or poking into corners. After 2 seconds without moving they reverse, so what counts here is what a player would feel too.

**Positions** are x and y in Blender meters. In Unreal, take x × 100 and −y × 100. All pictures are **cloud renders** of the map files with the game's camera, so light and effects differ from the game.

## The list, worst first

| | Where | What happens | Fix |
| --- | --- | --- | --- |
| 1 | **Pipe Dream** (261, 8), **fixed on 23 December** | The wooden ramp at the end of shortcut 1 lay across the main road. Cars on the road drove into its edge or under it: 64 of 120 runs, in every car | The shortcut now ends in a jump off its last roof, 47 m earlier and 4 m above the road. The road below is free. In a new run of 120, one car cut the corner into the last house, and nobody else had trouble there. `source/clearance.py` now also finds a ramp that lies in the road |
| 2 | **Garage, all three maps**, **fixed on 23 December**. Coast (24, 119), (40, 119), (24, 88), (40, 86), (46, 107), (18, 102). Redwater and dam (±8, ±14), (±13, ±7) | The red and white logs beside the four entrances are 0.9 m high. Cars that cut the corner hang on them or tip over: 220 of 960 drives on the coast, 140 of 720 in Redwater, 105 of 600 on the dam | The logs look the same, but cars now roll over a low, invisible hump there. Drives in which a car tipped over, was thrown up or got trapped at the garage: 120 before and 55 now of 960 on the coast, 59 and 26 of 720 in Redwater, 62 and 40 of 600 on the dam. Since 24 December, smooth, invisible walls that only cars feel also close the garage's two side rooms and the gaps between the outer columns (`TankGuards.cpp`, no import needed). In 1,008 drives of 8 cars into these gaps, cars that kept the gas down stood still in 452 before and 152 now, in the side rooms in 193 and 17 of 480. A careless driver stayed on one spot for more than 5 seconds in 101 and 30 of 1,008 |
| 3 | **Coast, geyser gully**, **partly fixed**, (8, 2), (−2, 7), (8, −14), (−4, −25), (−3, −42) | Narrow slots between rocks and wall, and walls that start steeply right at the water. A geyser or the waterfall pushes cars into them: 236 of 960 drives | The slot behind the two tall rocks is filled with something invisible: trapped cars there went from 12 to 3 in 40 hours. The walls and everything you can see stay as they are, because the owner likes the coast. Falling from the top still tips cars over. **Since 24 December** the creek below the first bridge is smoother too: both banks there climb right up to the boards, and cars drove up and got wedged under them, or landed on their roof. Now invisible walls that only cars feel stand at the foot of both banks under the bridge, and a slope closes the corner under the big rock at (12, −9) (`CreekGuards.cpp`, no import needed). In 360 drives in Unreal that ran into the banks and then turned back, 12 cars never got out before and 5 do now, and the game had to put 15 back on the road before and 4 now. In the fights the robot driver also took the boards above it for the ground and drove into the bank again and again. Now it drives out from under the bridge first |
| 4 | **Redwater, town**, **fixed on 23 December**, (−34, −107), (−2, −107), (14, −117), (26, −116) | Between the tall houses, the ground climbs more than 3 m in 8 m, right under the roof bridges. Cars wedge themselves between ground and roof: 106 of 720 drives | Both gaps under the roof bridges are closed, with rain barrels in front. Invisible blocks under the roofs' edges keep cars from getting wedged. Tipped over, thrown up or trapped in the gaps: 53 of 720 drives before, 5 now |
| 5 | **Pipe Dream**, **fixed on 23 December**, jump 4 (1301, −405) and jump 2 (685, −89) | Slow cars fall short: 17 and 9 of 120 runs. Mostly tow truck, lawnmower and a monster truck without upgrades, which leave the edge at 10 to 15 m/s | The gaps are now 20 instead of 26 m and 18 instead of 24 m. Falling short went from 17 to 7 and from 9 to 1 of 120 runs. What is left are the lawnmower and a monster truck without upgrades |
| 6 | **Coast, beach ball kicker** (112, 48) | Behind the kicker the ground turns up into a bank of about 25 degrees without a transition. Fast and careful drivers bump into it nose first: 24 of 960 drives | Fill the crease between kicker and bank with a 6 m curve, or move the kicker 8 m east |
| 7 | **Dam with the lake empty, town**, **partly fixed on 24 December**, (−19, 102), (−30, 105), (−14, 107), (−37, 147) | The slope runs up along the houses to the edge of their roofs. Cars get jammed under that edge: 89 of 600 drives | Fill the ground up to the roof edge, so you drive onto the roof, or pull the slope 5 m away from the wall. What was done instead: invisible walls that only cars feel stand as far out as the roofs do, and one closes the gap under the bridge between two roofs at (−48, 98), where the street climbs up to the boards (`TownGuards.cpp`, no import needed). In 290 drives in Unreal that kept the gas down, a car never got free again in 66 before and 19 now. The robot driver, set down beside these spots in waves 18 to 30, wedged itself below the bridge in 11 of 20 tries before and in none now. A piano, an armchair, a chest, a fridge and a sign stand in the closed gap, so everybody sees that it's closed. **The slopes are the same, and cars still tip over there.** Nine other shapes were tried on 24 December, 6 to 14 hours of test drives each: walls that lean over the car, walls that do so only at the height of a bumper, ground without a tilt beside the walls, and boards or level ground between the two middle houses. None made cars tip over less in the whole town. Only level ground from wall to wall at (−16, 104) helped at that spot: in 12 hours about 21 places where a car tipped over instead of 29, and 4 instead of 16 where it got trapped. That needs new ground in the map. **Take it along with the next change of the dam that needs an import anyway:** `python art/map-dam/source/level_gap.py write` moves the ground in `map-dam.blend`, as the last step before the import. It isn't in the file yet |
| 8 | **Redwater, mine** (−108, 58), (−167, 58), (−167, 75) | At the corners of both entrances, the side wall comes out of the ground within 4 m, and it's dark there: 63 of 720 drives | Move those corners 3 m outward, and put a lamp or bright boards on them. **Partly fixed on 24 December:** smooth, invisible walls that only cars feel stand along the mine's sides and corners, and at the pier (`data/map_guards.csv`, no import needed). In two simulator runs of 40 hours each, cars got trapped at the mine 47 times before and 24 now and had to hop free 129 and 78 times. They still tip over there about as often. In Unreal, 224 test drives into the mine, the town and the pier showed no clear difference yet. **Tried and left out:** walls along the houses of the main street (fewer hops, but more trapped cars), around the boat, the grandstand and under the rock arches |
| 9 | **Redwater, ferries** (117, 200) and (−189, 25) | The Sand Ferry's ramp has open sides and catches cars that come at an angle. Under the Express Ferry's bow a car falls over and can't get out: 32 of 720 drives | Pile sand up to both sides of the ramp for 5 m. Fill the space under the bow |
| 10 | **Salt Rush**, jumps 1 (353, −2) and 3 (1009, 52) | The lawnmower and a monster truck without upgrades fall short: 7 and 5 of 120 runs. They leave the edge at 10 to 12.5 m/s | Shorten both gaps by 3 m |

## The corn field and the moon

40 hours in the simulator on each map on 24 December, all 11 cars, places away from the tank. Nothing is changed there: round posts and walls around obstacles made it no better or worse.

- **Corn field, 31 places where a car got trapped.** The worst is the stranded ship, at (−327, 83) and (−313, 78): the hill climbs steeply right up to its hull, and cars slide down sideways and get wedged against it. Level ground for about 3 m along the hull should help. After that come the closed race gate (287, −2) and the posts at (209, 169), (229, −148) and (−113, 235).
- **Moon, none.** Cars sometimes have to hop free at the rockets' legs, such as (13, 234) and (−79, −227), but none stays trapped.

## Maps with the spots

| Coast | Redwater |
| --- | --- |
| ![Coast](map-smoothness/map-coast.jpg) | ![Redwater](map-smoothness/map-redwater.jpg) |

| Dam, lake empty | Salt Rush |
| --- | --- |
| ![Dam](map-smoothness/map-dam.jpg) | ![Salt Rush](map-smoothness/map-salt-rush.jpg) |

![Pipe Dream](map-smoothness/map-pipe-dream.jpg)

## Pictures

| | |
| --- | --- |
| ![1. Pipe Dream, end of shortcut 1.](map-smoothness/1-pipe-dream-ramp-over-road.jpg) **1. Pipe Dream, end of shortcut 1.** Half a second before the crash, as it was | ![1. Pipe Dream, fixed.](map-smoothness/1-pipe-dream-fixed.jpg) **1. Fixed.** The same place now, with the last house on the right |
| ![2. Garage.](map-smoothness/2-garage-barriers.jpg) **2. Garage.** Hanging on the log |
| ![3. Geyser gully.](map-smoothness/3-geyser-gully-rocks.jpg) **3. Geyser gully.** Stuck between rock and wall | ![3. Geyser gully.](map-smoothness/3-geyser-gully-wall.jpg) **3. Geyser gully.** The wall starts right at the water |
| ![4. Redwater, town.](map-smoothness/4-redwater-town-gaps.jpg) **4. Redwater, town.** The ground climbs up to the roof | ![5. Pipe Dream, jump 4.](map-smoothness/5-pipe-dream-jump-4.jpg) **5. Pipe Dream, jump 4.** Too short |
| ![5. Pipe Dream, jump 2.](map-smoothness/5-pipe-dream-jump-2.jpg) **5. Pipe Dream, jump 2.** Too short | ![6. Beach ball kicker.](map-smoothness/6-coast-bank.jpg) **6. Beach ball kicker.** Nose first into the bank |
| ![7. Dam, town.](map-smoothness/7-dam-town-slope.jpg) **7. Dam, town.** The slope between the houses | ![7. Dam, town.](map-smoothness/7-dam-town-roof-edge.jpg) **7. Dam, town.** Jammed under the roof edge |
| ![7. The gap under the bridge, closed.](map-smoothness/7-dam-gap-closed.jpg) **7. The gap under the bridge, closed.** The sign and the lost things show it |  |
| ![8. Mine.](map-smoothness/8-redwater-mine.jpg) **8. Mine.** The corner of the entrance | ![9. Sand Ferry.](map-smoothness/9-sand-ferry.jpg) **9. Sand Ferry.** Caught by the open side |
| ![9. Express Ferry.](map-smoothness/9-express-ferry.jpg) **9. Express Ferry.** Under the bow | ![10. Salt Rush, jump 1.](map-smoothness/10-salt-rush-jump-1.jpg) **10. Salt Rush, jump 1.** Too short |
| ![10. Salt Rush, jump 3.](map-smoothness/10-salt-rush-jump-3.jpg) **10. Salt Rush, jump 3.** Too short |  |

### The seconds before, for the worst three

| 1. Pipe Dream | 2. Garage | 3. Geyser gully |
| --- | --- | --- |
| ![Ramp](map-smoothness/1-pipe-dream-ramp-over-road.gif) | ![Garage](map-smoothness/2-garage-barriers.gif) | ![Gully](map-smoothness/3-geyser-gully-wall.gif) |

## What went well

- **Every run of both races reached the finish.** Outside the spots above, no jump gave trouble to a car faster than 15 m/s.
- **No holes in the ground.** The only cars that left a map drove over its outer edge, where the game puts them back.
- **Small edges don't throw cars into trouble.** At speed you get one second of air at the garage's hill on the coast (37, 140) and at the dam's hills (−92, 7), (−52, 26) and (18, 70), and you land on your wheels. That's fun and should stay.
- **Hardly any long stretch without something to do** on the coast. They showed up in 150 of 720 drives in Redwater, most of them in the south around (0, −200), and in 120 of 600 on the dam's empty lake bed. There were no surfers in these drives.

House corners and awnings on the coast aren't on the list, because a fix for them is already being made.

## What didn't help on the ski valley and the airport

Tried on 24 December, so nobody has to try it again. Invisible walls that only cars feel, as in the dam's town, don't work here:

- **Thicker posts make it worse.** Invisible posts 0.6 m wider than the real ones, around everything that stands on posts. Places per drive in 40 hours of test drives on each map, before and after:

| Around | Hops to get free | Tipped over | Trapped |
| --- | ---: | ---: | ---: |
| Ski valley, station posts | 7, 25 | 6, 25 | 0, 5 |
| Ski valley, lift masts | 9, 26 | 14, 28 | 0, 4 |
| Airport, hall posts | 6, 15 | 8, 16 | 1, 5 |
| Airport, control tower | 2, 15 | 2, 11 | 0, 0 |

- **The ski valley's giant snowman at (−60, 262) is the worst spot of both maps.** The slope above him has 28 degrees. A car that slides down against him can't reverse up again. A wall around him helped a little: 68 instead of 84 times trapped in 20 hours of driving only there. A pointed wall above him that should lead cars past made it worse, with 103 and 362. What's left to try is level ground, about 5 m wide, around his upper side. That needs new ground in the map.
- **The closed race gate at the airport:** walls in front of it made it slightly worse, 14 instead of 10 times trapped in 20 hours of driving only there.
- **A hop towards open space** instead of the way the gas points, when a car hangs: tested only in the simulator, around the snowman, the airport's gate and the cruise ship's water slide. Cars tipped over less at the first two, but were trapped about as often everywhere.

## What only a real drive can judge

- How a bump feels, the camera, the light, and whether you see an obstacle in time.
- **The rivals.** Their own code didn't run here: every car was driven by our test drivers. The spot at number 1 lies on the road's own middle line, so look at them there first.
- Bumping into other cars, surfers and towers. They weren't there.
- The cars' bodies hit things in a rebuilt version of Unreal's physics. Close, but not the same.

## For the Mac: the same moments in the real game

- [moments.json](map-smoothness/moments.json) has every picture's map, car, upgrades, position, direction, speed and time.
- The folder [moments](map-smoothness/moments) has the ones on maps in the format of [moments.md](moments.md) (in `next`). `-RoundFrom=` opens the whole folder. Each starts one second before the bump. The dam's need the lake empty.

[sim/drive](../sim/drive/README.md) is the tool. It runs on new maps too.
