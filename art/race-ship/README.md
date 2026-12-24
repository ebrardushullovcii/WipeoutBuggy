# Abandon Ship · the race from the cruise ship to the corn field

The ship is sinking, the band keeps playing, and everybody leaves by car: through the kitchen and the ballroom, down a slide, over the car deck and out of the door in the bow.

**race-ship.blend** holds the layout in plain grays, and stays that way. Open it in Blender 5.3.1. [The look](#the-look) goes over it when the race is exported or photographed. Orange arrows show what throws you up, teal is a shortcut.

![The route from above, with its jumps, shortcuts and heights](renders/0-map.jpg)

One unit is one metre, Z is up, the sea is at 0. The race starts at the origin along +X. The road is 2,241 m long, 20 m wide between its kerbs and wider where cars land. Collections and marker names are the same as in [race-coast](../race-coast/README.md) and [race-canyon](../race-canyon/README.md).

## The best moments

| | |
| --- | --- |
| ![Start](renders/1-start.jpg) **Start.** On the sun deck, straight into the ship | ![Room Service](renders/2-room-service.jpg) **Room Service, shortcut 1.** Straight through the kitchen. Saves 36 m |
| ![Ballroom](renders/3-ballroom-jump.jpg) **Jump 1, the ballroom** | ![Chandelier](renders/4-chandelier.jpg) **DROP 1.** The chandelier comes down behind you |
| ![Adjoining Rooms](renders/5-adjoining-rooms.jpg) **Adjoining Rooms, shortcut 2.** From cabin to cabin. Saves 36 m | ![Stairwell](renders/6-stairwell-jump.jpg) **Jump 2, the stairwell** |
| ![Slide](renders/7-slide.jpg) **The slide.** Half a circle round the stern, 15 m down | ![Hole](renders/8-hole-in-the-ship.jpg) **Jump 3, the hole in the ship** |
| ![Bow door](renders/9-bow-door.jpg) **Jump 4, out of the bow door** and onto the beach | ![Corn](renders/10-corn.jpg) **Finish.** Through the first corn |

## The look

The race and the [cruise ship](../map-ship/README.md) are the same ship: the same kit of parts, paints and words. The ship says for days that everything is fine. The race admits a little more.

| Where | What you see |
| --- | --- |
| Sun deck | The funnel counts what has passed since the ship sank. DAYS is crossed out for MINUTES, and it says 04 |
| Kitchen | Blue tiles, a butter-coloured road, towers of plates, King Kelvin doing the dishes, and a buffet the shortcut drives over |
| Ballroom | A red carpet on quiet parquet, red walls, round windows, pianos on their way downhill, champagne, and a quartet that plays whatever happens |
| Cabins | Doors 701 to 706, luggage trolleys, and beds and bathtubs where the shortcut goes through people's cabins |
| Stairwell and slide | The first six ships, each on its best day, a staircase that ends in the air, then the slide round the stern |
| Hole in the ship | The iceberg was a giant rubber duck. It still looks in |
| Car deck | Parked cars, and windows that have given up, with a bucket under each |
| Beach and field | The queue for the buffet, which has moved ashore in good order, a castle, wrecks one to six, and corn. Beside the last 150 m and behind the line it's mown, so nothing hides the finish |

`look/place.py` puts it over the plain race, in memory. The game's export calls it (`"pieces"` in `Game/Tools/races/AbandonShip.json`), and so does `look/photo.py`. Take that line out, and the race is gray again.

- **One clear colour for the road of each room,** with kerbs, and a quiet floor beside it. The game's material draws both, pixel by pixel (`Game/Tools/ship_floor.py`). Painted squares smeared into each other from far away, and the floor came through the road. The colours are in `"floor"` in `Game/Tools/races/AbandonShip.json`, and the pictures here use the same ones.
- **It finds every place by itself,** through `route.py`, `rooms.py` and the plain shapes. After a change of the layout nothing in it has to be moved. Only the places in `"floor"` have to be copied: `look/check.py` says which.
- **Nothing you drive on changes.** `look/check.py` compares ground, road, solid shapes, drops and markers with the plain race, 451 things in all. Only the drawn shoulder of the road is lower where it runs beside a shortcut. It used to stick out through the planks, up to a metre above what the car really drives on.
- **Everything new stands beside the road and never stops a car.** Nothing of it moves.
- **`look/ship_kit.py` and `look/king-window.npz` are copies** of the cruise ship's kit. Changes belong there first.
- **The outer wall has no holes.** The plain walls leave eight between the road's wall and a shortcut's, up to 3.7 m wide. The look fills them, but only for the eye.
- **2.5 million triangles** with the look. Paint lies as thin strips 7 cm above the road, with no picture and nothing see-through.
- **Switches:** the F1 page "Abandon Ship: what you see" turns every group of things off, and says how strong planks and tiles are.

## Where everything is

Stations are metres along the road. `source/route.py` holds the whole route, with the same functions as the other two races.

| Thing | Station | Details |
| --- | ---: | --- |
| Room Service | 78 to 297 | 183 m instead of 219. 16 to 24 m wide |
| Jump 1, Ballroom | 347 | 16 m gap |
| `DROP 1` | 588 | Chandelier |
| Adjoining Rooms | 775 to 994 | 183 m instead of 219. 16 to 24 m wide |
| Jump 2, Stairwell | 1044 | 18 m gap |
| The slide | 1146 to 1311 | From 21 m above the sea to 6 |
| `DROP 2` | 1335 | Lifeboat |
| Jump 3, Hole in the ship | 1666 | 16 m gap |
| `DROP 3` | 1764 | Parked car, under the front of the upper decks |
| Jump 4, Bow door | 1875 | 20 m gap |
| Finish | 2241 | The corn's gate stands 40 m behind the line |

There are 25 crests to hop over between the jumps. **No wall is near the road:** the floor curves up at both sides to a low shelf, and the walls stand on that. No floor is steeper than 43 degrees.

## How it fits between the maps

It takes the look and the size of the [gray cruise ship](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/153), 300 m wide, and none of its shapes, so that map can change freely. The ship's exit is the bow door. The [corn field](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/150) begins at the gate behind the finish. Beach, sea and corn in this file are stand-ins, not the ground of those maps.

**The lean is not in here.** Some straights are tilted about 3 degrees, and the track works without more. For the code that turns gravity, the marker `ShipLean` says which part belongs to the ship: `first_m` to `last_m`, in stations.

## Test results

A simulated car drives on exactly the shapes that the game's own race export makes solid (`source/drive.py`, all numbers in **drive-results.json**). Drivers weave and get shoved sideways.

| Speed | New car, 62 km/h | Today's car, 76 km/h | Boost held all lap, 95 km/h |
| --- | ---: | ---: | ---: |
| Laps finished, of 100 | 100 | 100 | 60 |
| Lap time without shortcuts | 2:09 | 1:46 | 1:25 |

- **Pushed about as by a leaning ship:** 100 of 100 at 62 and at 76 km/h. That is a stand-in for the lean, not its real code.
- **Both shortcuts:** 720 of 720 runs get through, from 55 to 104 km/h.
- **All four jumps**, from 45 lines and angles each, at the same six speeds: all 1,080 get across and keep driving.
- **Slowest speed that still gets across:** 48, 50, 46 and 46 km/h.
- **Every crest at 95 and 104 km/h:** nobody leaves the road.
- **The chase camera has room inside the ship:** in every lap its view of the car is free at least 99.9% of the time, and there are at least 2.9 m of air above it.
- **Space:** nothing sticks into the road, the shortcuts or the 8.5 m above them (`source/clearance.py`).
- **The game's race export**, unchanged from `next`, takes the file, and its parts come back the same size (`source/verify.py`).

## Only a test drive can show

- how the landings, the slide and the curved floor feel with the real car
- whether the real camera shakes or clips under the beams
- how dark it is inside. The lamps in the ceiling glow, but light nothing. Sun falls in between the beams
- how rivals take the shortcuts and the slide
- the course crossing under itself at station 1758, where the game must not mix up the two decks
- the real lean

## Still weak

- **Holding boost through every bend** goes wrong in 40 of 100 laps. Mostly the car stops at a wall, in the bends beside the shortcuts and round the front of the ship. Boost lasts about three seconds, so nobody drives like that.
- **The upper decks stay between 24 and 32 m high** for the first kilometre. The big drop only comes after the stairwell.

## Try it in the game

The rows are in `data/race_tracks.csv` and `data/race_places.csv`, so F1 will list the race under **Go racing** and twelve places under **Race → Start from**. The level still has to be made once, on a computer with Unreal:

```
Game\Tools\Import-Race.ps1 -Only track,map -Track AbandonShip
```

The first half of that opens Blender. Where Blender mustn't run, do that half elsewhere with `-ExportOnly`, copy `Game/ArtCache/race_AbandonShip`, and add `-NoExport`. F1 shows the race as soon as its level is there. A packaged build also needs the level in `MapsToCook` in `Game/Config/DefaultGame.ini`. The race opens the map `Corn`, which isn't in `data/maps.csv` yet. Until it is, a win leads back to the maps.

## Solid or not

**Solid:** the ground and everything in collection 04, which is floor and walls. Roofs, hull, signs, gates, posts, flags and corn are only to look at. Chairs, pots, suitcases and cones fly when you hit them.

**Losing a jump:** `Jump n • catch volume` and **recovery.json** say who gets put back where, as on the coast.

## Rebuild and test

Run in this folder with Blender's Python (`bpy` 5.3.1), numpy, scipy and numba. Scratch files go to `work`, which stays out of Git.

```
python source/route.py          # prints the route and checks it
python source/land.py           # sea floor, beach and corn land
python source/build.py          # race-ship.blend and recovery.json
python source/solids.py         # the game's own export, read back
python source/clearance.py
python source/drive.py          # the driving test, "quick" for fewer laps
python source/verify.py         # markers, colours and parts
python source/render.py         # pictures of the plain race, then source/label.py for the map
python look/check.py            # the look changed nothing you drive on, and nothing stands in the way
python look/photo.py            # pictures with the look
```
