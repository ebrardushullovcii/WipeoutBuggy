# Pipe Dream's canyon pieces

![The falling pipe at DROP 1](renders/drop.jpg)

The finished pieces for the canyon half of the second race. They replace the plain shapes in **../../race-canyon.blend** by name. The pipes of Pipe Dream turn out to be alive, and none of them had a say in this.

[Next to finished pieces from Redwater](renders/compare.jpg) · [Its face](renders/face.jpg) · [The plumber](renders/plumber.jpg) · [Once it's down](renders/fallen.jpg) · [Open Pipe from the road](renders/entrance.jpg) · [In through the mouth](renders/mouth.jpg) · [Inside](renders/inside.jpg) · [The leak](renders/leak.jpg) · [Up close](renders/spit.jpg) · [Over the arch](renders/arch.jpg) · [Under it](renders/under.jpg) · [Where the pipe crosses the road](renders/gates.jpg) · [The cliffs beside the arch](renders/cliffs.jpg) · [The road through the canyon](renders/canyon.jpg) · [A ramp](renders/ramp.jpg) · [The wall across the gap](renders/gap.jpg) · [Pool Roofs](renders/roofs.jpg) · [Its boardwalk from the side](renders/deck.jpg)

- **The pipe that falls** knows what's coming. LOOK UP, it says. A mole sits next to it with a very large spanner: PLUMBER AT WORK. After the drop it lies on the road with the same face.
- **Open Pipe** is a mouth you drive into, with a tongue and good teeth. Inside: SAY AAAH, a dry CAR WASH (BRING YOUR OWN WATER), and on the floor WATER, COMING, SOON, SINCE 1911.
- **The burst pipe** spits a waterfall into the gorge at the third jump, under a sign: LEAK? WHAT LEAK? Somebody hung up a bucket.
- **The rock arch** is made of broken layers of sandstone. MAX. HEIGHT: 1 WHALE.
- **The water main** beside the road now matches. It wasn't on the list, but it touches the falling pipes.
- **The cliffs** have Redwater's layers of sandstone, right up to the arch and under it. The loose rocks beside the road are stacked layers too.
- **The first three jumps** have ramps of planks with big arrows. On the wall across the gap, where it no longer helps: MIND THE GAP, TOO LATE NOW, SPLASH ZONE.
- **The red boards** say a little more: LEAP, look first. LONG WAY DOWN, enjoy the view. LEAK AHEAD, bring a towel. LAST JUMP, we promise.
- **Pool Roofs** has a thick wooden edge, ladders and lanes: DEPTH 0.0 M, NO DIVING, DEEP END.

## The files

Metres, Z up. Paint is in the colour layer `Dye`, without textures. The materials are the five from Redwater's finished map, by the same names: Redwater enamel, brass, cedar, stone and drop.

| File | Mesh | Collection | Stops cars | Triangles | Far away |
| --- | --- | --- | --- | ---: | ---: |
| **drop-pipe.blend** | `Breakaway • cargo span` | 09 | yes | 4,887 | 1,705 |
| | `Breakaway • trestle` | 07 | yes | 6,648 | 2,326 |
| | `Breakaway • trim` (new) | 07 | no | 2,233 | 775 |
| **open-pipe.blend** | `Open Pipe • boardwalk` | 02 | yes, you drive on it | 13,568 | |
| | `Open Pipe • quay` | 07 | yes | 2,596 | |
| | `Open Pipe • bents` | 07 | no | 6,740 | 2,696 |
| | `Open Pipe • trim` (new) | 07 | no | 9,076 | 3,601 |
| **burst-pipe.blend** | `Water main 6` | 07 | no | 6,438 | 2,253 |
| | `Water main • broken end` | 07 | no | 4,942 | 1,724 |
| | `Leak • falls 1` | 03 | no | 1,178 | |
| | `Leak • splash` (new) | 03 | no | 4,152 | |
| **water-main.blend** | `Water main 1` to `5`, `7`, `8` | 07 | no | 62,208 | 21,766 |
| **rock-arch.blend** | `Rock arch • bridge` | 04 | yes | 4,008 | |
| | `Rock arch • rim` | 04 | yes | 236 | |
| | `Rock arch • trim` (new) | 07 | no | 10,171 | 4,065 |
| **cliffs.blend** | `Cliff • layers` (new) | 07 | no | 58,184 | 23,272 |
| | `Ironstone 0` to `3` | 04 | yes | 544 to 1,104 | |
| **roadside.blend** | `Kick 1` to `3 • deck` | 02 | yes, you drive on it | 2,400 each | |
| | `Kick • trim` (new) | 08 | no | 5,004 | |
| | `Timber face 0` to `2` | 07 | no | about 5,150 each | 2,050 |
| | `Pool Roofs • boardwalk` | 02 | yes, you drive on it | 12,224 | |
| | `Pool Roofs • bents` | 07 | no | 2,376 | 950 |
| | `Pool Roofs • trim` (new) | 07 | no | 4,275 | 1,573 |
| | `Sail 0` | 08 | no | 270 | |
| | `Course sign • LEAP` and three more | 08 | no | about 570 each | |

The far versions are hidden in the same files and end in ` • far`. They aren't called "light", because the race export makes everything in 07 solid that has `light` in its name.

**Where they stand:**

- **Falling pipe:** origin 7.5 m above the middle of the road, as before. The game lets it down by 7.35 m. −Y looks at the cars that arrive.
- **Trestle and its trim:** both have their origin on the road. The trim needs one copy at each of the three DROP signs.
- **Broken end:** origin in the middle of the mouth, +Z is where it spits, +Y is up.
- **Loose rocks and flags:** origin on the ground. The race puts out many copies, and they keep their places.
- **The red boards:** each one takes the place and the mesh name of the plain `Course sign` that stands there.
- **Everything else:** in the race's own coordinates, with the origin at 0.

## Put them into the race

```
python source/place.py                     # race-canyon.blend with the finished pieces, as work/race-canyon-finished.blend
python source/place.py in.blend out.blend
```

It swaps meshes by name and adds the new ones to their collections. **race-canyon.blend itself is unchanged by this folder,** and `source/build.py` still makes the plain shapes. To have the finished ones every time, run `place.py` after it.

**When the route changes,** rebuild the race first, then run these again. They read `route.py` and the ground from race-canyon.blend. The falling pipe doesn't need it, because it is the same everywhere.

```
python source/drop_pipe.py
python source/open_pipe.py
python source/water_main.py
python source/rock_arch.py
python source/cliffs.py
python source/roadside.py
python source/check.py
python source/photo.py
```

If the points of the water main change in the race's `build.py`, change them in `water_main.py` too.

## What stayed the same, measured

`check.py` compares every piece with the plain one:

- **Open Pipe's floor and walls** lie within 0.1 mm of the plain ones.
- **The arch's edge** is the plain one's strip. The kerb stones on it are 5 cm of trim. Under the arch there are 13.5 m of air.
- **The falling pipe and trestle** have the plain ones' length, width and height. Only the sledge under the falling pipe reaches 24 cm lower, so it no longer floats above the road when it's down.
- **Over the road,** the lowest thing is the PLUMBER sign at 5.1 m. In Open Pipe it's a tooth at the side, at 4.8 m.
- **The three ramps and the Pool Roofs boardwalk** have the plain ones' surface, to less than 0.1 mm.
- **The loose rocks** are as high as the plain ones and nowhere wider.
- **The cliff layers** never come within 2 m of the road. Beside it they stand at most 1 m out from the wall that's there.
- **All 62 meshes** survive a trip through a GLB with size, triangles and colours.

On the finished track, the race's own `clearance.py` says clear and `verify.py` says all good. `pack.py` gives the same result in 43 of 46 tests. The other three are full laps with shoves: 37 instead of 34 arrive at 95 km/h, 19 instead of 20 at 99 km/h, and 5 instead of 4 at 104 km/h.

## Changed on purpose

- **The burst pipe's last 10 metres** bend over the gorge and look at the arriving cars. Before, the opening faced away from them. The water falls into the same river.
- **Three posts of the water main** stood in the middle of the road near the first fork, at stations 200, 222 and 244. Wide wooden frames carry it over the road there now.

## For the game

- **The falls** have a UV layer, `Flow`: U runs around the stream, V down it, 1 is 4 m. Move V to make the water run. The waves in the shape stand still.
- **Nothing has bones or clips.** The falling pipe could shake a little during the warning, and the splash could pulse.
- **For the F1 menu:** drop the pipe at the nearest DROP sign and hang it up again, the speed of the waterfall, and the cliff layers on and off to see what they cost.

## Weak spots

- **Not tried in Unreal yet.** Neither were the frame rate or how the pipe falls.
- **From the road, CAR WASH and PLEASE RINSE hide behind each other** until you're inside.
- **The words on the floor** are long and flat. They read well from a car and look stretched from above.
- **The cliff layers don't stop cars.** The ground behind them does, so a car can dip into the rock by up to 1 m.
- **They are the heaviest piece here,** one mesh for the whole canyon. Cutting it into stretches would help if the frame rate drops.
- **The slopes above and between the cliffs** are still the race's own painted ground, and close up it looks soft.
- **The big teal signs** at the two shortcuts and the small red and white posts are still the plain ones.
- **At the third jump** the land is already green and grey. The face is in Redwater's colours there and stands out.
