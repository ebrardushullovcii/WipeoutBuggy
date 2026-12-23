# Norbert 14 · the signpost

> "TRUST ME. IT'S LEFT."

![Norbert next to Glare on the coast](renders/coast.jpg)

A narwhal who works as a tourist guide. He stands on his tail in a bucket of concrete, wears a guide's vest with an ASK ME badge, and carries eight signs on his tusk. He has never been wrong, as far as he knows. He looks at his map, turns it upside down, and nods.

| That's him | He explains it | Spaghetti Junction | Rush Hour |
|---|---|---|---|
| ![His face](renders/face.jpg) | ![He explains](renders/explain.jpg) | ![Spaghetti Junction](renders/spaghetti.jpg) | ![Rush Hour](renders/rush-hour.jpg) |

![The last tier of each path, side by side on the coast](renders/last-tiers.jpg)

| The number 9 comes through | From behind the buggy, 58 m away |
|---|---|
| ![The bus](renders/bus-coast.jpg) | ![From the seat](renders/seat.jpg) |

More pictures: [front](renders/tower.jpg), [back](renders/back.jpg), [arrows](renders/arrows.jpg), [iron arrows](renders/iron.jpg), [his map](renders/map.jpg), [pointing](renders/point.jpg), [telescope](renders/telescope.jpg), [Roundabout](renders/roundabout.jpg), [Coach parties](renders/coach-parties.jpg), [in the junction](renders/spaghetti-close.jpg), [shelters](renders/shelter.jpg), [Request stop](renders/request-stop.jpg), [bus station](renders/station.jpg), [clocks](renders/clock.jpg).

- **Size:** 17.5 m high as built, 23.9 m at Spaghetti Junction, 25.1 m at Rush Hour
- **Room:** near the ground everything stays on the 8 × 8 m square, except for the flat white line of paint (8 m out), the ticket machine (21 cm over), the stop button's foot (up to 35 cm) and the feet of the motorway pillars (55 cm at the corners). From 2.7 m up the shelter, its stairs and the lowest road reach over the edge. High up nothing is further than 9 m from the middle
- **Units:** metres, Z up, front −Y, origin on the ground in the middle

## Files

| File | What it holds |
|---|---|
| `signpost-tower.blend` | Every part, two lighter versions (`_LOD1`, `_LOD2`), the loose pieces and the collision shapes. Opens on the tower as built |
| `parts.json` | Which part shows when, parents, pivots, triangles, collision |
| `moves.json` | The moves, as keys per part |
| `icon.png` | The sticker, 512 × 512 |

For another tier, open the text `show_tier.py` in the .blend, set the two numbers and press Run. `play_move.py` puts a move on the timeline. `python source/export.py` writes the GLB files (tower, lod1, lod2, collision, pieces). They aren't in Git.

Three pictures: `Norbert_Paint` (4096), `Norbert_Signs` (4096, everything with words on it) and `Norbert_ORM` (2048, green is roughness, blue is metal). Four materials: `M_Norbert_Paint`, `M_Norbert_Signs`, `M_Norbert_Glow` (lamps, no light of its own) and `M_Norbert_Glass` (see-through, only at Rush hour 3 to 5).

<!-- triangles -->
| | Full | LOD1 | LOD2 |
|---|---:|---:|---:|
| As built | 27,288 | 15,594 | 5,716 |
| Scenic route 6, Rush hour 2 | 52,018 | 26,106 | 9,024 |
| Scenic route 2, Rush hour 6 | 58,126 | 29,416 | 10,156 |
| Heaviest mix: Scenic route 5, Rush hour 2 | 65,738 | 32,787 | 11,348 |
<!-- /triangles -->

![Full, lighter and lightest](renders/distance.jpg)

## Which parts each tier shows

**Take the list in `visible` in `parts.json`,** for example `"3,1"` for Scenic route 3 and Rush hour 1. The tables show the same for one path alone. Where both paths meet, a few parts give way, so don't just add the two tables up.

**One extra step at Rush hour 6:** move `NB_Bucket`, `S1_Machine`, `S2_Post` and `S2_Rack` up by 4.6 m. Everything else hangs on them and goes along.

### Scenic route

<!-- scenic -->
| | Does | Looks like | Show | Hide | Triangles |
|---|---|---|---|---|---:|
| 1 | Group ticket | A ticket machine, and a paper roll that has wrapped itself round the bucket | `S1_Machine`, `S1_Tickets` | - | 28,978 |
| 2 | Scenic view | A coin telescope 6 m long and a tall rack of postcards. They all show car parks | `S2_Cards`, `S2_Post`, `S2_Rack`, `S2_Telescope` | - | 31,974 |
| 3 | Roundabout | **His arrows become a merry-go-round** with a striped roof, 11 m across. Flower bed round the bucket, and a turning ring of blue arrows | `S3_Carousel`, `S3_Island`, `S3_Posts`, `S3_Ring` | `NB_Arrow_1` to `8`, `NB_Grass` | 48,498 |
| 4 | Guided tour | Headset on, six closed umbrellas and an open one in his fin, and headsets on every arrow | `S4_Arm_L`, `S4_Fin_L`, `S4_Headset`, `S4_Headsets`, `S4_Open`, `S4_Umbrellas` | `NB_Arm_L`, `NB_Fin_L`, `NB_Umbrella` | 56,454 |
| 5 | Coach parties | A motorway sign across his back. WIDE LOADS THIS WAY, with an arrow each way | `S5_Sign` | - | 58,918 |
| 6 | Spaghetti Junction | **A knot of little motorways, 24 m high,** with three shortcuts, lamps, 18 tiny cars with luggage, and an end that isn't finished | `NB_Arm_L`, `NB_Fin_L`, `NB_Grass`, `NB_Umbrella`, `S6_Cars`, `S6_Lamps`, `S6_Pillars`, `S6_Roads` | `S1_Machine`, `S2_Cards`, `S2_Post`, `S2_Rack`, `S2_Telescope`, `S3_Carousel`, `S3_Island`, `S3_Posts`, `S3_Ring`, `S4_Arm_L`, `S4_Fin_L`, `S4_Headsets`, `S4_Open`, `S4_Umbrellas`, `S5_Sign` | 48,846 |
<!-- /scenic -->

![Scenic route 1 to 3](renders/scenic.jpg)
![Scenic route 4 to 6](renders/scenic-late.jpg)

### Rush hour

<!-- rush -->
| | Does | Looks like | Show | Hide | Triangles |
|---|---|---|---|---|---:|
| 1 | Heavy signs | Thick rusty iron arrows with bolts. QUIET BEACH hangs on its last chain | `R1_Arrow_1` to `8`, `R1_Rim`, `R1_Swing` | `NB_Arrow_1` to `8` | 30,456 |
| 2 | Wet paint | A paint bucket on each fin, a roller 5 m long on his back, and a white line that leaves the square | `R2_Bucket_L`, `R2_Bucket_R`, `R2_Line`, `R2_Roller` | - | 32,988 |
| 3 | The Number 9 | **A glass bus shelter on his back,** with a bench, two waiting fish and a timetable that has been crossed out. And a conductor's cap | `R3_Cap`, `R3_Shelter` | `R2_Roller` | 36,260 |
| 4 | Request stop | A glowing red button as big as a car | `R4_Button`, `R4_Post` | - | 37,574 |
| 5 | Double-decker | A second shelter on top of the first, with a spiral staircase | `R5_Deck` | - | 40,806 |
| 6 | Rush Hour | **He stands on a bus station.** Three buses look out of it, and he carries a clock tower with four wrong clocks. 25 m high | `R6_Hour_1` to `4`, `R6_Minute_1` to `4`, `R6_Buses`, `R6_Clock`, `R6_Station` | `R1_Arrow_1` to `8`, `NB_Grass`, `R1_Swing`, `R3_Shelter`, `R4_Button`, `R4_Post`, `R5_Deck` | 53,440 |
<!-- /rush -->

![Rush hour 1 to 3](renders/rush.jpg)
![Rush hour 4 to 6](renders/rush-late.jpg)

## The big arrow

`NB_Big` is the one that counts. It's 6 m long, green and white, says WATER TANK on both sides, and never changes from tier 0 to 6. **Turn it about its own Z.** At 0 it points to +X. It can go all the way round in every mix: I turned it in steps of 10° against everything that can stand there, and nothing touches it.

He turns it with a flick of his fin: play `Point`, turn the arrow to its new direction between 0.24 and 0.45 s, and add the turn from the move on top. That's the wobble. `KnockedOut` and `KnockedOut_Big` take the arrow over completely, so blend from wherever it points.

## Moves

![He falls over](renders/fall.jpg)
![Flat on his back](renders/knocked-out.jpg)

`moves.json` has every move as keys per part, 20 a second: position in metres, rotation as w, x, y, z and scale, all inside the part's parent, in Blender's axes. Set the values as they are. A part that isn't listed stays where `parts.json` puts it. Skip parts that are hidden.

<!-- moves -->
| Move | Seconds | What happens | Which mixes | Events |
|---|---:|---|---|---|
| `Idle` | 6.0 | Nods, looks at his map, turns it upside down, nods again. Loops | all | - |
| `Point` | 0.8 | Flicks the big arrow with his fin. The arrow gets to the place the game gives it and wobbles to a stop | all | `big_arrow_turns` 0.24 |
| `Explain` | 3.0 | He points left and says right | all | `talk_starts` 0.30, `talk_ends` 2.45 |
| `Hail` | 1.2 | One fin up: he sends the next bus. Request stop: the big button goes down at bus_leaves | all | `bus_leaves` 0.55 |
| `KnockedOut` | 1.6 | Falls over like a sawn-off road sign, onto his back. The tusk sticks in the ground. Stays in the last pose | Scenic route 0 to 2 with Rush hour 0 to 2 | `hits_the_ground` 1.05, `sign_pops_up` 1.30 |
| `KnockedOut_Big` | 1.5 | With this much on him he can't fall over. He nods off standing up, and the big arrow gives up. Stays in the last pose | every other mix | `wheel_stops` 0.80, `sign_pops_up` 1.20 |
| `Revive` | 2.0 | Eyes open, and he comes back up like a spring | Scenic route 0 to 2 with Rush hour 0 to 2 | - |
| `Revive_Big` | 1.2 | The same for the big mixes | every other mix | - |
<!-- /moves -->

- **`Explain` and `Hail`** swap `NB_Mouth` with `NB_Mouth_Talk`, so show `NB_Mouth_Talk` during these two. Hide it otherwise.
- **Knocked out:** show `NB_KO_Sign` (NOT LOST. JUST RESTING.) and hide it after `Revive`. In small mixes he really falls, on his back and to the back left, and reaches 19.4 m from the middle of his square, so a neighbour 18 m away on that side gets a tusk in the ground next to him. His collision should go away for that time. With a carousel, a motorway or a clock tower on him he can't fall, so he [nods off standing up](renders/knocked-out-big.jpg).
- **At Rush hour 6** the 4.6 m come on top of what the moves say for `NB_Bucket`. No move that goes with that tier moves the bucket, so nothing clashes.

**For code instead of keys:**

| Part | How it moves |
|---|---|
| `S3_Ring` | Turns on Z all the time, slowly |
| `S3_Carousel` | Turns on Z the other way. Headsets and weights go along. Stop it when he's knocked out |
| `R1_Swing` | The loose iron arrow. Swings on its own Y, about ±10°. A little is already in `Idle` |
| `R4_Button` | Goes in by 0.30 m along `press` in `parts.json`, at `bus_leaves` in `Hail` |
| `R6_Hour_1` to `4`, `R6_Minute_1` to `4` | Turn round their clock face, the direction is in `hands`. Each at its own speed, one of them backwards |
| `S2_Cards` | A quarter turn on Z now and then |
| `NB_Eye_L`, `NB_Eye_R` | Turn freely, up to 25° each way. They already look two slightly different ways, please keep that |
| `NB_Cord_L`, `NB_Cord_R` | Only if you move the map yourself: point their Z at the map's corner and scale Z to distance ÷ `length` |

## Loose pieces

![Signs and umbrella](renders/pieces.jpg)

| The number 9 | The driver sees nothing | The double-decker |
|---|---|---|
| ![Bus](renders/bus.jpg) | ![Driver](renders/bus-driver.jpg) | ![Double-decker](renders/bus-double.jpg) |

<!-- pieces -->
| Piece | What | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `Sign_Ground` | HERE, an arrow on a stick, 2 m high | 162 | 64 | 64 |
| `Sign_Ground_2` | The same with YOUR MUM | 162 | 64 | 64 |
| `Sign_Ground_3` | The same with SHORTCUT (LONG) | 162 | 64 | 64 |
| `Guide_Umbrella` | Open umbrella, 1.5 m across. The origin is under its tip, 1.1 m above the end of the handle | 356 | 116 | 39 |
| `Bus` | The number 9, 9.8 × 4.1 × 4.4 m with bumper and mirrors | 13,134 | 4,316 | 1,421 |
| `Bus_Double` | With a second deck, open at the top. 6.9 m high with the flag | 19,910 | 6,540 | 2,144 |
<!-- /pieces -->

- **`Bus` and `Bus_Double`** drive to −Y, their origin is on the ground in the middle. Turn the four `_Wheel_` parts on X, one round every 4.8 m. For the ride, move `_Body` up and down by about 6 cm twice a second and roll it by 1.5°, while the wheels stay down.
- **`Sign_Ground`** comes with three different texts, so that a rain of signs doesn't look like a copy. The stick goes 30 cm into the ground.
- **`Guide_Umbrella`** floats. Let it sway by about 8° and sink slowly.

## Collision

Use only these shapes. Arrows, fins, roads, signs, shelter and umbrellas have none.

<!-- collision -->
| Shape | When |
|---|---|
| `Norbert_Col_Bucket` | Always, except at Rush hour 6 |
| `Norbert_Col_Body` | Always, except at Rush hour 6 |
| `Norbert_Col_Bucket_Up` | Rush hour 6 |
| `Norbert_Col_Body_Up` | Rush hour 6 |
| `Norbert_Col_Machine` | Scenic route 1 to 5, not with Rush hour 6 |
| `Norbert_Col_Telescope` | Scenic route 2 to 5, not with Rush hour 6 |
| `Norbert_Col_Rack` | Scenic route 2 to 5 with Rush hour 0 to 2 |
| `Norbert_Col_Rack_Low` | Scenic route 2 with Rush hour 3 to 5 |
| `Norbert_Col_Stop` | Rush hour 4 and 5 |
| `Norbert_Col_Station` | Rush hour 6 |
| `Norbert_Col_Pillar1` | Scenic route 6 |
| `Norbert_Col_Pillar2` | Scenic route 6 |
| `Norbert_Col_Pillar3` | Scenic route 6 |
| `Norbert_Col_Pillar4` | Scenic route 6 |
<!-- /collision -->

## A place for hats

The sleeping cap and Max Volume's sweatband go in the same place: middle at (0, −0.05, 8.55), 1.05 m radius, tilted 4° on X and 5° on Y. **The tusk comes out of the middle,** so both need a hole of 0.45 m radius there. Hide `R3_Cap` while he wears one. At Rush hour 6, 4.6 m higher. It belongs to `NB_Head`, so it nods along. His lids close completely.

## For the F1 menu

A page for Norbert with: Scenic route 0 to 6 and Rush hour 0 to 6, a button for each move, the big arrow's direction (0 to 360°), "arrow follows my car" on and off, speed of the merry-go-round, speed of the blue ring, speed of the clocks, how far the bus body bounces, and buttons for a falling sign, a bus and a double-decker.

## What I made up

The brief has the narwhal, the bucket, the texts on the signs and every tier. These are mine and easy to change: the merry-go-round roof at Roundabout (the brief says a spinning wheel of arrows), the sleepy headlights of the buses and 9 LEFT over the windscreen, the postcards of car parks, NOT LOST. JUST RESTING., the unfinished end of the motorway, two more texts for the falling signs, a low postcard rack that fits under the bus shelter, and the two different ways to be knocked out.

## Weak spots

- **Not tested in Unreal.** I exported the GLBs, opened them again and compared parts, pivots, parents and triangles. Import, lights and the see-through glass still need a look in the game.
- **The moves have been checked in still pictures and numbers,** not as a film. Timing may need a touch.
- **The roads of Spaghetti Junction hide part of him** from some sides, and the big arrow is behind a road from high up at the front. From the car it reads well.
- **At Coach parties** THIS WAY is partly behind the umbrellas from the front. From the side and further away you can read it.
- **In `KnockedOut` the tusk and the tips of some arrows are up to 1.3 m in the ground.** On a slope it will be more.
- **At Rush hour 2 and up the paint bucket touches his belly** for a moment while he turns the map.
- **A few soft touches stay:** knocked out in a big mix, a paint bucket and his umbrella rest on the blue ring for a moment.
- **The bus has no glass,** and with 13,134 triangles it's a bit over the 12,000 of the brief.
- **At LOD2 the roads of Spaghetti Junction get visible corners,** and the roof of the merry-go-round loses its golden rim. All words stay whole.

## Build it again

Blender 5.x as a Python module (`pip install bpy pillow numpy`), everything runs without a window.

```
cd source
python paint.py          # the three maps, 20 seconds
python save.py           # the .blend, parts.json and moves.json, 10 seconds
python export.py         # the GLB files
python verify.py blend   # also tower, lod1, lod2, collision, pieces and moves
python check.py turn     # also mix, room and moves: does anything bump into anything
python studio.py face    # a picture. stage.py for the coast map, icon.py for the sticker, pictures.py for the small JPGs
python readme.py         # the tables on this page
```

`look.py` shows a quick picture of any mix and any moment of a move without saving anything.
