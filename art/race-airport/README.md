# Final Boarding Call · the race from the airport to the ski valley

Your holiday plane is already rolling. You race through the whole airport, catch it on the runway and drive in through its back door. Then you see the sign inside: THIS ONE GOES SKIING.

Open **race-airport.blend** in Blender 5.3.1. It is a **layout in plain gray shapes** for the first test drive. The finished art comes once the track is fun.

![The route from above, with its jumps, shortcuts and heights](renders/0-map.jpg)

One unit is one metre, Z is up. The race starts at the origin along +X. The road is 2,469 m long and 20 to 30 m wide between its kerbs, more where cars land. Collections and marker names are the same as in [race-coast](../race-coast/README.md) and [race-canyon](../race-canyon/README.md), so the game's race export reads it as it is.

**Nothing here has been tried in Unreal.** All results below come from a simple simulated car. The code for the belts was compiled only against a stand-in for Unreal.

## The best moments

| | |
| --- | --- |
| ![Start](renders/1-start.jpg) **Start.** Through the check-in hall | ![Duty Free](renders/2-duty-free.jpg) **Duty Free, shortcut 1.** Straight through the shop, with two hops. Saves 42 m |
| ![Baggage sorter](renders/3-baggage-sorter.jpg) **The baggage sorter.** Five flaps lift one half of the road, right and left in turn. Weave, or take them and fly | ![Oversize baggage](renders/4-oversize-baggage.jpg) **Jump 2, oversize baggage.** The road goes on 18 m lower |
| ![Carousel](renders/5-carousel.jpg) **The carousel.** Half a circle around the suitcases. The outer belt helps you, the inner one is shorter but runs against you | ![Jet Bridge](renders/6-jet-bridge.jpg) **Jet Bridge, shortcut 2.** Through a passenger bridge with round sides. Saves 55 m |
| ![Jump 3](renders/7-over-a-plane.jpg) **Jump 3.** Over a plane that is stuck in a ditch | ![Last jump](renders/8-last-jump.jpg) **The last jump.** 20 m down onto the runway, with the plane in view |
| ![Chase](renders/9-chase.jpg) **The chase.** The plane rolls ahead of you with its door open | ![Aboard](renders/10-aboard.jpg) **Aboard.** Up the ramp and into the net |

## Where everything is

Stations are metres along the road. `source/route.py` holds the whole route, with the same functions as the other two races.

| Thing | Station | Details |
| --- | ---: | --- |
| Duty Free | 110 to 353 | 201 m instead of 243. 13 m wide, 24 at both ends |
| Belt, check-in | 363 to 422 | Runs with you |
| Jump 1 | 486 | 18 m gap |
| `DROP 1` | 630 | |
| Baggage sorter | 700 to 784 | Five flaps, 1.7 m high |
| Jump 2, oversize baggage | 847 | 24 m gap |
| Carousel | 977 to 1134 | Two belts, 985 to 1128 |
| `DROP 2` | 1149 | |
| Belt, wrong way | 1188 to 1288 | Runs against you. 7 m wide in the middle, so there is room on both sides |
| Jet Bridge | 1328 to 1593 | 210 m instead of 265. 13 m wide, 24 at both ends |
| Jump 3 | 1637 | 16 m gap |
| `DROP 3` | 1800 | |
| Last jump | 1915 | 26 m gap |
| `Plane • call` | 2107 | The plane starts to roll |
| `Plane • waits` | 2207 | Its tail stands here until then |
| `Plane • last call` | 2457 | Its tail is here when the door closes |
| Last line | 2469 | The fixed finish that today's code uses |

There are 23 crests to hop over between the jumps, painted with a pale stripe.

## The belts

Whoever drives on a belt is carried along at 5 m/s, you like every rival. The yellow arrows run with you, the red ones come towards you.

- **Where they are** is in [data/race_belts.csv](../../data/race_belts.csv), in metres along the road. Any other race can have belts, too: add rows, and nothing else.
- **The code** is `RaceBelts.h` and `RaceBelts.cpp`. It uses the airport map's belts from PR 175: your wheels only know the belt, and in the air you simply keep your speed.
- **Rivals** move off a belt that runs against them. Three of four look for the one that helps.
- **In the F1 menu**, page "Race belts": on or off, their speed, whether rivals look for the better one, and a race from just before any of them.

**To put it in:** first PR 175 with its `docs/new-maps-code/hooks.patch`, then

```
git -c core.autocrlf=false apply --3way --ignore-whitespace art/race-airport/game/belts.patch
```

Without the patch everything compiles, and the belts only lie there with their arrows running. Its lines for `RaceRival.h` are the same as in Black Run's `fading-gravity.patch` (PR 177). Either can go in first.

**What the tests say** (`source/belts.py`, all numbers in **belt-results.json**). The test car can't feel a belt, so it drives with the belt's speed on top of its own:

- At 62 and 76 km/h all 480 rides over the four belts arrive, with shoves.
- Holding full boost all the way around the carousel's outer belt, 38 of 60 stay on the road. On the other three belts it's 180 of 180.
- Jump 1 right after the check-in belt works from every line and angle, 135 of 135, even with all of the belt's speed left.

## The rolling plane

Flight 10 waits with its tail 100 m past the call. When the first racer reaches the call, it speeds up by 2.5 m/s² to 7 m/s (25 km/h). Its tail is the finish. 37.1 seconds after the call the tail is at the last call: the door closes and the plane takes off.

`plane(t)` in `source/route.py` gives the tail's station and speed, `t` seconds after the call.

### What the tests say

`source/boarding.py` moves the plane and drives cars into it. All numbers are in **boarding-results.json**.

| Speed of the car | 40 km/h | 62 km/h, new car | 76 km/h, today's car | 95 km/h, boost |
| --- | ---: | ---: | ---: | ---: |
| First at the call: in the hold, of 36, steering for the door | 36 | 36 | 36 | 36 |
| The same without steering | 36 | 36 | 36 | 36 |
| Seconds from the call to the tail | 22 | 8.9 | 6.4 | 4.7 |
| How late you can be at the call and still get in | 5 s | 16 s | 20 s | 23 s |

- **108 km/h:** all 36 get in, with and without steering. **130 km/h:** all 36 with steering. Without it, 6 of 36 fly over the side of the plane. They are over the line by then.
- **Whole races with eight cars, 80 of each kind:** in a close pack everyone gets in. With rivals up to 120 m ahead, the player always gets in. All eight do too, except in 12 of 80 races at 62 km/h.
- **Far behind:** if the rivals are 120 to 260 m ahead, a player at 62 km/h gets in only 2 of 80 times. At 76 and 95 km/h it is 80 of 80.
- **Being late is fair.** In every tested race at least one car got aboard, and only first place wins. So whoever misses the door had already lost. In every test the late car could drive on to the last line, and nobody got stuck.

The cars in this test drive at a steady speed and pass through each other. Pushing and shoving at the door has to be tried in the game.

### What it needs in code

**Without any new code the race still works.** It ends at the last line, and Flight 10 stands right behind it with its door open. The rolling plane needs this:

1. **A plane that moves.** `Flight 10 • floor` (solid) and `Flight 10 • hull` (only for looks) start at `Plane • waits` and move together along the road by `plane(t)`. The clock starts when the first racer, player or rival, passes `Plane • call`. In the file they stand at `Plane • parked`, so the import has to keep these two apart from the fixed parts.
2. **A finish that moves.** From the call on, a racer has finished when it reaches the tail's station, over the whole width of the runway. Today `Watch()` in `RaceDirector.cpp` compares with the fixed `Track->Length`.
3. **Getting aboard.** Whoever crosses that line is fixed to the plane and brakes against it, not against the ground. Cars beside the door are put into the hold. Today a finished rival brakes to a stop on the road.
4. **Rivals that aim for the door.** Less than 70 m from the tail they steer for its middle, up to half their normal distance to the side.
5. **The door closes** when the tail is at `Plane • last call`. Whoever is over the line stays aboard. The plane speeds up by 4 m/s² and lifts off.
6. **Missed it.** If the player isn't aboard then, the race ends about three seconds later with their place, its own text and the normal retry. Without this a late player keeps driving to a line that no longer means anything.

**For the F1 menu:** start the plane now, its speed, its head start, and the seconds until the door closes.

### Rows for the shared tables

They are not in `data/` yet, because the ski valley has no map name in the game so far. `<ski map>` stands for it.

```
race_tracks.csv
FinalBoardingCall,Final Boarding Call,<ski map>,race-airport/race-airport.blend,1,You caught the plane. It goes to the wrong place.,The plane left without you. Catch it next time.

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
| Laps finished, of 100 | 99 | 97 | 65 |
| Lap time without shortcuts | 2:23 | 1:58 | 1:41 |

- **Both shortcuts:** 720 of 720 runs get through, from 55 to 104 km/h.
- **All four jumps**, from 45 lines and angles each, at six speeds from 55 to 104 km/h: all 1,080 get across and keep driving.
- **Every crest at 95 and 104 km/h:** nobody leaves the road.
- **Past the last line into the parked plane:** 38 of 38 stop inside.
- **A car that holds full boost through every bend** often flies off, as in the other races. At 104 km/h only 19 of 100 finish. Boost lasts about three seconds, so nobody drives like that.
- **Space:** no ground or building sticks into the road or the shortcuts (`source/clearance.py`).
- **Steepness:** road and shoulders stay under 36 degrees, except for one small spot of 40 degrees near station 320, 3 m beside the road. The walls of the four gaps are steeper. Whoever falls in gets put back.

## Solid or not

**Solid:** the ground, the road, and every object in collection 07 whose property `solid` is on, like the posts, gantries, parked planes and the floor of Flight 10. Roofs, signs, flags, kerb posts and the hull of Flight 10 are only to look at.

**Losing a jump:** `Jump n • catch volume` and **recovery.json** say who gets put back where, as on the coast.

## Rebuild and test

Run in this folder with Blender's Python (`bpy` 5.3.1), numpy, scipy, numba and Pillow. Scratch files go to `work`, which stays out of Git.

```
python source/route.py          # prints the route and checks it
python source/land.py           # the terrain
python source/build.py          # race-airport.blend and recovery.json
python source/verify.py         # runs the game's race export, checks markers, colours and names
python source/clearance.py
python source/pack.py           # the driving test
python source/belts.py          # the same car on the belts
python source/boarding.py       # the rolling plane
python source/render.py         # pictures, then source/label.py for the map
```
