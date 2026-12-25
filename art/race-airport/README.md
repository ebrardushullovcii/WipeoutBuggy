# Final Boarding Call · the race from the airport to the ski valley

Your holiday plane is already rolling. You race through the whole airport, catch it on the runway and drive in through its back door. Then you see the sign inside: THIS ONE GOES SKIING.

![The plane that goes skiing](renders/look/15-the-plane.jpg)

**race-airport.blend** is the track in plain gray shapes, and **look/look.blend** is its finished look. The game's import puts the look in on its own, see [The look](#the-look). Everything drives the same with and without it.

![The route from above, with its jumps, shortcuts and heights](renders/0-map.jpg)

One unit is one metre, Z is up. The race starts at the origin along +X. The road is 2,469 m long and 20 to 30 m wide between its kerbs, more where cars land. Collections and marker names are the same as in [race-coast](../race-coast/README.md) and [race-canyon](../race-canyon/README.md), so the game's race export reads it as it is.

**In Unreal it has run in the cloud:** 18 races against seven rivals with the finished look, all to the end. A careful driver needs 2:19 to 2:32, a good one 2:10 to 2:25. The player came first in 15 of 18, so the rivals are probably too slow here. All other results below come from a simple simulated car.

## The best moments

| | |
| --- | --- |
| ![Start](renders/look/1-check-in.jpg) **Start.** Through the check-in hall | ![Duty Free](renders/look/2-duty-free.jpg) **Duty Free, shortcut 1.** Straight through the shop, with two hops. Saves 42 m |
| ![Baggage sorter](renders/look/5-baggage-sorter.jpg) **The baggage sorter.** Five flaps lift one half of the road, right and left in turn. Weave, or take them and fly | ![Oversize baggage](renders/look/6-oversize-baggage.jpg) **Jump 2, oversize baggage.** The road goes on 18 m lower |
| ![Carousel](renders/look/7-carousel.jpg) **The carousel.** Half a circle around the suitcases. The outer belt helps you, the inner one is shorter but runs against you | ![Jet Bridge](renders/look/9-jet-bridge.jpg) **Jet Bridge, shortcut 2.** Through a passenger bridge with round sides. Saves 55 m |
| ![Jump 3](renders/look/10-over-a-plane.jpg) **Jump 3.** Over a plane that is stuck in a ditch | ![Last jump](renders/look/13-last-jump.jpg) **The last jump.** 20 m down onto the runway, with the plane in view |
| ![Chase](renders/look/14-runway.jpg) **The chase.** The plane rolls ahead of you with its door open | ![Aboard](renders/look/16-aboard.jpg) **Aboard.** Up the ramp and into the net |

## Where everything is

Stations are metres along the road. `source/route.py` holds the whole route, with the same functions as the other two races.

| Thing | Station | Details |
| --- | ---: | --- |
| Duty Free | 110 to 353 | 201 m instead of 243. 13 m wide, 24 at both ends |
| Belt, check-in | 363 to 422 | Runs with you |
| Jump 1 | 486 | 9 m gap |
| `DROP 1` | 630 | |
| Baggage sorter | 700 to 784 | Five flaps, 1.7 m high |
| Jump 2, oversize baggage | 847 | 9 m gap |
| Carousel | 977 to 1134 | Two belts, 985 to 1128 |
| `DROP 2` | 1149 | |
| Belt, wrong way | 1188 to 1288 | Runs against you. 7 m wide in the middle, so there is room on both sides |
| Jet Bridge | 1328 to 1593 | 210 m instead of 265. 13 m wide, 24 at both ends |
| Jump 3 | 1637 | 8.5 m gap |
| `DROP 3` | 1800 | |
| Last jump | 1915 | 9 m gap |
| `Plane • call` | 2107 | The plane starts to roll |
| `Plane • waits` | 2207 | Its tail stands here until then |
| `Plane • last call` | 2457 | Its tail is here when the door closes |
| Last line | 2469 | The fixed finish, for when the plane doesn't roll |

There are 23 crests to hop over between the jumps, painted with a pale stripe.

## The look

A pink spring morning at the airport. Frost lies on the grass from the third jump on, and the last hill and the runway are deep in snow, because somebody left the snow cannons on in May. So the sign in the plane is no surprise any more: THIS ONE GOES SKIING.

More pictures: [the garden road](renders/look/3-garden-road.jpg) · [first jump](renders/look/4-no-liquids.jpg) · [the belt that runs the wrong way](renders/look/8-wrong-way.jpg) · [first snow](renders/look/11-first-snow.jpg) · [winter](renders/look/12-winter.jpg). The same places in plain shapes are in `renders`. `renders/1-start.jpg` is the picture for the race's card in the menu, so it shows the finished start.

**How it gets into the game.** `Game/Tools/races/FinalBoardingCall.json` names `look/place.py` under `pieces`. While the import has the plain race open, that script paints the ground, takes the gray shapes away and puts `look/look.blend` in, only in memory. Without that line the race comes in gray, as before.

- **Nothing about driving changes.** What stops a car is still the plain race's shape. It's only called `... Solid` now, and the game never draws it. `look/check.py` compares the exports of both: the driving surface, all 20 solid things, 1.28 million triangles of ground with their grip, 449 markers, the route, and the places of the plane and the containers are identical.
- **The grip doesn't come from the paint.** The plain ground's colors live on in a second layer called `Kind`, and `export_race.py` prefers it.
- **The new pieces have no collision.** Off the road you can drive through snowmen, trees and suitcases. Trees only grow where the road's shoulder has ended.
- **It follows the layout.** `look/look.py` takes every place from `source/route.py` and from the plain race's own objects. After a change of the track, run it again.
- **Pieces from two maps.** Halls, planes, tower, bags, signs, clouds, blossom trees and flowers are the airport's (`map-airport/look/pieces.py`). Chalets, church, hotel, firs and the jokes in the snow are the ski valley's (`map-ski/look`). About 45 pieces are the race's own (`look/scenes.py`, `look/flight.py`).

| What | Number | Triangles |
| --- | ---: | ---: |
| Ground, as before | 76 tiles | 1,280,936 |
| Road, belts, jumps, shop floor | 15 parts | about 370,000 |
| Buildings, planes, signs, bags, snow | 964 of 128 kinds | about 514,000 |
| Flight 10 | 2 parts that move | 23,600 |
| Mountains, village, clouds | 77 of 22 kinds | about 217,000 |
| Trees and firs | 1,071 | 956 to 2,640 each up close, far fewer from far away |
| Flowers, bushes, grass | 3,519 | 196 to 884 each up close, gone after 120 to 220 m |

There are no textures and nothing is see-through. **Only the plane and the three containers move, as before,** and the plane casts no shadow. Plants, posts, flags, course signs, the chairlift and the far land cast none either.

**In the F1 menu**, page "Final Boarding Call, the look": trees, flowers, small things, winter things, and mountains with the village, each on and off. Also whether the plane casts a shadow, and whether buildings and planes beside the road do.

**To measure on the PC:** frames per second at the start, at the carousel and on the runway while the plane rolls, first as it is, then with each line of that page switched off. If it has to get cheaper, begin with the shadows of buildings, then with the trees.

**Weak:** small second lines on signs are hard to read at speed, and the carousel stands still.

## The belts

Whoever drives on a belt is carried along at 5 m/s, you like every rival. The yellow arrows run with you, the red ones come towards you.

- **Where they are** is in [data/race_belts.csv](../../data/race_belts.csv), in metres along the road. Any other race can have belts, too: add rows, and nothing else.
- **The code** is `RaceBelts.h` and `RaceBelts.cpp`. It uses the airport map's belts from PR 175: your wheels only know the belt, and in the air you simply keep your speed.
- **Rivals** move off a belt that runs against them. Three of four look for the one that helps.
- **In the F1 menu**, page "Race belts": on or off, their speed, whether rivals look for the better one, and a race from just before any of them.

The map tricks from PR 175 are in `next`. The separate belt changes follow them.

```
git -c core.autocrlf=false apply --3way --ignore-whitespace art/race-airport/game/belts.patch
```

Without the patch everything compiles, and the belts only lie there with their arrows running. Its lines for `RaceRival.h` are the same as in Black Run's `fading-gravity.patch` (PR 177). Either can go in first.

**What the tests say** (`source/belts.py`, all numbers in **belt-results.json**). The test car can't feel a belt, so it drives with the belt's speed on top of its own:

- At 62 and 76 km/h all 480 rides over the four belts arrive, with shoves.
- Holding full boost all the way around the carousel's outer belt, 38 of 60 stay on the road. On the other three belts it's 180 of 180.
- Jump 1 right after the check-in belt works from every line and angle, 135 of 135, even with all of the belt's speed left.

## The rolling plane

Flight 10 waits with its tail 100 m past the call. When the first racer reaches the call, it speeds up by 2.5 m/s² to 7 m/s (25 km/h). Its tail is the finish. 37.1 seconds after the call the door closes and the plane takes off.

- **Getting aboard.** Whoever crosses the tail has finished, over the whole width of the runway. They drive up the ramp and brake into one of eight seats, the first one right at the front. Cars beside the door, or not in their seat after eight seconds, fly there in a bow.
- **Rivals** less than 70 m behind the tail steer for the door.
- **On the screen:** "FINAL BOARDING CALL!" when it starts, "LAST CALL!" eight seconds before the door closes, and "TOO LATE!" if you aren't on it. The sign with the course counts the metres to the plane.
- **Missed it.** Three seconds after the door closes the race is over, with your place, the normal pay for a lost race and no time. Rivals who missed it drive on to the last line.
- **Switched off** in the F1 menu, the plane stands right behind the last line with its door open, and the race ends at that line. The same happens as long as a patch is missing, or if the plane isn't in the list of things that move.

**In the F1 menu**, page "Final Boarding Call": the plane rolls or not, race from just before the runway, start the plane now (shows what it's doing), its speed, how quickly it gets there, its head start, the seconds until the door closes, and how hard it takes off. Whether it rolls and its head start count from the next race on if somebody is already close to it.

### The code

| File | What it does |
| --- | --- |
| `RacePlaneRules.h` | How the plane moves, its seats, and the boxes cars bump into. Without anything from Unreal, so it can be tested alone |
| `RacePlane.h`, `RacePlane.cpp` | Moves the plane, brings everybody to their seat, asks the race to end, and the F1 page |
| [game/plane.patch](game/plane.patch) | The hooks in the race: a finish that moves, ending without you, steering for the door, the words on the result sign |

**To put it in:** the belts first (see above), then

```
git -c core.autocrlf=false apply --3way --ignore-whitespace art/race-airport/game/plane.patch
```

`Flight 10 • floor` and `Flight 10 • hull` are in collection 09 like the bridges, so the import makes them something that moves and that you can't bump into. The code brings its own solid boxes. So the race needs the code, or cars drive through the parked plane behind the line.

**Not tried in Unreal.** Please look at these first: whether cars stay calm on the moving ramp and floor, how the camera feels in the hold, and whether the eight seats are wide enough for the monster truck.

### What the tests say

`source/plane_code.py` compiles the game's own `RacePlaneRules.h` and compares it with `plane(t)` in `source/route.py`, at 20 to 144 frames a second. It also checks that the floor you drive on is the one you see, and that the plane clears the hill behind the runway.

`source/boarding.py` drives cars into those same boxes while they move. All numbers are in **boarding-results.json**.

| Speed of the car | 40 km/h | 62 km/h, new car | 76 km/h, today's car | 95 km/h, boost |
| --- | ---: | ---: | ---: | ---: |
| First at the call: drives to its seat, of 36, steering for the door | 36 | 36 | 36 | 36 |
| The same without steering | 36 | 36 | 36 | 36 |
| Seconds from the call to the tail | 22 | 8.9 | 6.4 | 4.7 |
| Seconds from the tail to standing in the seat | 6.3 | 5.3 | 4.2 | 3.6 |
| How late you can be at the call and still get in | 5 s | 16 s | 20 s | 23 s |

- **108 km/h:** the same, all 72 drive to their seat. **130 km/h:** all 72 cross the line, but most bounce around in the hold, and 60 are flown to their seat.
- **Whole races with eight cars, 80 of each kind:** in a close pack everyone gets in. With rivals up to 120 m ahead, the player always gets in. All eight do too, except in 12 of 80 races at 62 km/h.
- **Far behind:** if the rivals are 120 to 260 m ahead, a player at 62 km/h gets in only 2 of 80 times. At 76 and 95 km/h it is 80 of 80.
- **Being late is fair.** In every tested race at least one car got aboard, and only first place wins. So whoever misses the door had already lost. Nobody got stuck.

The cars in this test drive at a steady speed and pass through each other. Pushing and shoving at the door has to be tried in the game.

### Rows for the shared tables

They are not in `data/` yet, because the ski valley has no map name in the game so far. `<ski map>` stands for it.

```
race_tracks.csv
FinalBoardingCall,Final Boarding Call,<ski map>,race-airport/race-airport.blend,1,You caught the plane. It goes to the wrong place.,"You got on, but not first. Catch it faster next time."

race_places.csv
FinalBoardingCall,The start,0
FinalBoardingCall,"Duty Free, first shortcut",90
FinalBoardingCall,Baggage sorter,680
FinalBoardingCall,Oversize baggage jump,800
FinalBoardingCall,Carousel,960
FinalBoardingCall,"Jet Bridge, second shortcut",1310
FinalBoardingCall,Jump over the plane,1600
FinalBoardingCall,Last jump,1860
FinalBoardingCall,The rolling plane,2080
```

**Game/Tools/races/FinalBoardingCall.json** has the import settings, like Pipe Dream's.

## How it fits between the maps

The race has its own ground and does not use the airport's or the ski valley's. The airport map's exit heads west, and the race starts along +X. To join the two, the airport has to be turned by 180 degrees. At the other end nothing has to fit, because you arrive by plane.

## Driving tests

A simulated car drives on exactly the shapes that the game's race export makes solid (`source/pack.py`, all numbers in **drive-results.json**). Drivers weave and get shoved sideways five times per lap.

| Speed | New car, 62 km/h | Today's car, 76 km/h | Boost held all lap, 95 km/h |
| --- | ---: | ---: | ---: |
| Laps finished, of 100 | 100 | 99 | 69 |
| Lap time without shortcuts | 2:23 | 1:58 | 1:35 |

- **Both shortcuts:** 960 of 960 runs get through, from 36 to 104 km/h.
- **All four jumps**, from 45 lines and angles each, at eight speeds from 36 to 104 km/h: all 1,440 get across and keep driving. The gaps used to be 16 to 26 m, and in the game slow cars fell in. The slopes are the same, so fast cars fly just as far as before.
- **Every crest at 95 and 104 km/h:** nobody leaves the road.
- **Past the last line into the parked plane:** 38 of 38 stop inside.
- **A car that holds full boost through every bend** often flies off, as in the other races. At 104 km/h only 26 of 100 finish. Boost lasts about three seconds, so nobody drives like that.
- **Space:** no ground or building sticks into the road or the shortcuts (`source/clearance.py`).
- **Steepness:** road and shoulders stay under 36 degrees, except for one small spot of 40 degrees near station 320, 3 m beside the road. The walls of the four gaps are steeper. Whoever falls in gets put back.

## The forks

**Nothing of a shortcut hangs over the main road.** Until then both floors rose right at the fork and crossed the road 0.3 to 2 m above it, at stations 310 to 335 and 1550 to 1581. In the game a floor stops a car only from above, so cars on the road came up through those floors, and the floor filled the driver's view.

Since 25 December a shortcut leaves and joins the road like a slip road. On the road its floor runs 25 cm under it, out of sight. It comes up through the road's edge, is level with it at the kerb, stays level for 2 m and has its own height 14 m farther out at Duty Free and 18 m at Jet Bridge. Both keep their shape in the middle. Their far ramps begin 16 and 24 m earlier, so that they are down before they reach the road.

![The forks before and after, from the driver's camera in Unreal](renders/forks-before-after.jpg)

**Three arrows on the road lead into the Jet Bridge,** at 1332 to 1348 m. Its red floor used to lie across the road and showed the way. Now that floor is under the road there, so a new player could miss the entrance. `turn_in()` in `look/tarmac.py` paints them. They are yellow like the word STAFF before them, and the middle line stops for them: the first ones were a dark red that the driver's camera barely showed on the purple road, with the line running through. Seen from above here. From the driver's camera they have to be looked at on the PC: the software graphics card here draws a road's paint only in slivers.

![The three arrows before the Jet Bridge from above, before and after they turned yellow](renders/jet-bridge-arrows.jpg)

`deck()` in `source/route.py` does it, and `own()` is the shortcut away from the forks. The ground follows the floor across its whole width (`source/land.py`). The game's export keeps the whole road solid on a course that has `DIP` (`Game/Tools/export_race.py`); without that it lowered the outer 2.5 m of the road by up to 29 cm.

- **Room over the road,** on the shapes the game makes solid (`Game/Tools/road_room.py`): before, 780 square metres of floor between 0.25 and 2 m above it. Now none.
- **Time:** the driving test needs 21.95 s for Duty Free and 19.69 s for Jet Bridge on average, 0.00 and 0.03 s more than before. All 960 runs still get through.
- **In Unreal 5.9 on Linux,** twelve races with the test player and seven rivals: 8 cars got stuck, as many as on the old track, and none at a fork.
- **Not checked:** how the forks look on the PC, where Unreal thins the pieces out with the distance. If the floor shows through the road's edge from far away, raise `DIP`.

## Solid or not

**Solid:** the ground, the road, and every object in collection 07 whose property `solid` is on, like the posts, gantries and parked planes. Roofs, signs, flags and kerb posts are only to look at. Flight 10 gets its solid parts from the code.

**Losing a jump:** `Jump n • catch volume` and **recovery.json** say who gets put back where, as on the coast.

## Rebuild and test

Run in this folder with Blender's Python (`bpy` 5.3.1), numpy, scipy, numba and Pillow. Scratch files go to `work`, which stays out of Git.

```
python source/route.py          # prints the route and checks it
python source/land.py           # the terrain
python source/build.py          # race-airport.blend and recovery.json
python source/plane_code.py     # the game's own code for the plane. Needs clang++ or g++
python source/verify.py         # runs the game's race export, checks markers, colours and names
python source/clearance.py
python source/pack.py           # the driving test
python source/belts.py          # the same car on the belts
python source/boarding.py       # the rolling plane
python source/render.py         # pictures, then source/label.py for the map
```

The look, after the route and the land. The ski valley's look folder has to be at `../map-ski/look`, or `SKI_LOOK` names it:

```
python look/paint.py            # the ground's colors, look/ground.png
python look/firs.py             # once: the ski valley's firs without solid trunks
python look/look.py             # look/look.blend, about two minutes
python look/photo.py            # the pictures in renders/look. They land in work/look, OUT names another folder
python look/check.py <plain export> <finished export>      # does it still drive the same?
```
