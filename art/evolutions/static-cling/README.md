# Wipeout Buggy · Static Cling

The mini evolution of **lightning link** (level 5 + Bounce). Surfers no longer just get a shock when they walk through the lightning. **They stick to it,** like socks from the dryer, hang in a row until the link breaks, and then all drop. The design is in [`docs/weapon-evolutions.md`](../../../docs/weapon-evolutions.md). The finished [lightning link](../../last-weapons/README.md) isn't changed.

**The joke:** rub a cat with balloons for five levels and she goes POOF. She's now a ball of fur with a face, and all four paws stick straight out. Her new sign has a washing label and says DO NOT TUMBLE DRY. The lightning is a washing line, and the pegs on it bite. Somewhere on every line hangs one odd sock, because there always is one.

![Static Cling on the coast](renders/static-cling.jpg)

| Close-up | Level 5 and the evolution, same scale |
|---|---|
| ![The cat](renders/cat.jpg) | ![The cat at level 5 and puffed up](renders/level-5-and-static-cling.jpg) |

![Surfers, a sock and a tower breaker on the line](renders/washing-line.jpg)

| From behind | A peg |
|---|---|
| ![The cat from behind](renders/cat-back.jpg) | ![A peg with teeth](renders/peg.jpg) |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 24 fps and stay in place, and loops end on a copy of frame 1. The roots stand in a row for inspection, so set the root position when spawning. The icon is `icons/static-cling.png`, the weapon's own icon in the purple ring.

## Pieces

| Piece | What | Size, x × y × z | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `FluffCat` | On the car, **instead of `Cat`** | 1.35 × 1.8 × 1.65 m with all clips | Middle of the cushion | 17,694 / 6,092 / 2,165 with four balloons | 21 |
| `ClingLine_1` to `_4` | Two metres of washing line in the colour of the link: red, teal, yellow, pink | 2 m along −Y | One end | 794 / 268 / 69 | –, it turns as a whole |
| `ClingPeg` | A peg that bites. One per surfer | Hangs 1.1 m down | On the line | 3,520 / 1,195 / 336 with one bow | 5 |
| `OddSock` | The sock | 1.1 m long | Where the peg holds it | 934 / 317 / 93 | 3 |

Reused as they are from `last-weapons/lightning-link.blend`: `Link_Paw` with its balloon at the tower, and `Spark_Mouse`.

| Clip | Frames | What |
|---|---:|---|
| `Fluff_Puff` | 25, once | **The moment she evolves:** a normal cat for a blink, then POOF. Ends on frame 1 of `Fluff_Grumble` |
| `Fluff_Grumble` | 73, loop | No tower nearby |
| `Fluff_Zap` | 13, loop | While she's linked |
| `Line_Hum` | 13, loop | The two strands turn, so the line seems to run |
| `Peg_Snap` | 13, once | Opens wide and bites **on frame 7** |
| `Peg_Hold` | 49, loop | Swings, looks around, very pleased with itself |
| `Peg_Let_Go` | 13, once | Lets go **on frame 3** |
| `Sock_Flap` | 49, loop | |

`surfer-cling.blend` and `breaker-cling.blend` hold what happens to them, on the finished skeletons:

| Clip | Frames | Root |
|---|---:|---|
| `Surfer_Cling_Toe` | 49, loop | The peg's bite. Hangs upside down by one foot |
| `Surfer_Cling_Shorts` | 25, loop | The peg's bite. Hangs by the seat of the shorts and still tries to swim |
| `Surfer_Plop` | 37, once | On the ground. Lands on the head, tips over and sits there dizzy |
| `Breaker_Cling` | 73, loop | The peg's bite. The tower breaker hangs by the scruff like a kitten, and doesn't move a finger |

![Surfer_Plop](renders/plop.jpg)

The .blend files hold the lighter meshes as `_LOD1` and `_LOD2`. `package.py` also writes the .glb files. They aren't in Git, because they can be made again in a few seconds.

## In the game

- **When it evolves,** hide `Cat`, show `FluffCat` in the same place and play `Fluff_Puff`.
- **Balloons:** `FluffCat_Balloon_1` to `_4`, one for each linked tower, as before. Line 1 starts at `Cling_Spot_1`, and so on.
- **The line:** put `ClingLine` pieces end to end from the spot to the paw, and stretch Y a little so that a whole number fits. Give all pieces of one line **the same frame**, or the twist jumps at the joints. X and Z: 1.1 looks right.
- **Hang it higher than the lightning.** In the picture the paw sits 5.4 m up on the tower instead of 2.6 m, or heads would scrape over the ground. Let the line sag 0.3 m in the middle.
- **Catching:** whoever touches the line gets a `ClingPeg` at that spot. Play `Peg_Snap`, and from frame 7 the surfer hangs from the bone empty `Peg_Grip` in `Surfer_Cling_Toe` or `Surfer_Cling_Shorts`, without the board. Then `Peg_Hold`, started at a different frame for each. Turn the peg's face towards the camera.
- **Sizes in the picture:** pegs at 1.55, and at 2.0 for the tower breaker. Surfers always stay at 1, so undo the peg's scale for them. Show only the bow in the colour of the line.
- **Keep pegs at least 1.3 m apart.** When there's no room left, the next surfer only gets the normal shock.
- **The tower breaker can stick,** because he can be held (`PushTaken` 0.5). Let the line sag another 0.75 m where he hangs. **Bosses and surf vans don't stick.** They get the shock, as before.
- **Letting go:** when the link breaks, and after 6 seconds at the latest, play `Peg_Let_Go`. From frame 3 they fall, and `Surfer_Plop` starts when they touch the ground. Letting them go one after the other, 0.05 s apart along the line, looks best. After that the usual rules count: one second dizzy, and 6 seconds in which nobody can hold them again.
- **The sock** is only there to be found. One per line is enough, at a random spot. It never takes a surfer's place.
- **Many at once:** a full line with 10 surfers is about 35,000 triangles in pegs. Use LOD1 from about 15 m and LOD2 from about 35 m. That's a suggestion, not measured in Unreal.
- **F1 menu,** suggestions: evolve now, height and sag of the line, size of the pegs, how many can hang on one line, seconds until they drop, sock on or off, and a button for each clip.

## Where the cat sits, on every car

The lightning link was only fitted to the buggy so far, so here are places for the other cars too. Metres and degrees about Z, in each car's own space. [`places.json`](places.json) has the same list for the game, and says for each place which parts of other weapons block it. **Take the first free one from the top.**

| Car | | Place | Position, m | Turn | Scale |
|---|---:|---|---|---:|---:|
| Buggy | 1 | Roof, middle | 0, 0.3, 2.18 | 180° | 1 |
|  | 2 | Left rear fender | 1.16, 1.46, 1.34 | 180° | 1 |
|  | 3 | Front bumper | 0, −2.4, 0.6 | 180° | 1 |
|  | 4 | Rear bumper | 0, 2.46, 0.5 | 180° | 1 |
|  | 5 | Hood, middle | 0, −1.02, 1.045 | 180° | 1 |
|  | 6 | Left running board | 1.74, 0, 0.42 | 90° | 1 |
|  | 7 | Right rear fender | −1.22, 1.46, 1.34 | 180° | 1 |
|  | 8 | Right running board | −1.74, 0, 0.42 | −90° | 0.8 |
|  | 9 | Left rear fender, small | 1.16, 1.46, 1.34 | 180° | 0.65 |
| Motorcycle, Scorchfin | 1 | Rear fin | 0, 1.02, 1.46 | 180° | 0.62 |
| Monster truck, Cannonball | 1 | Roof, middle | 0, 0.16, 2.99 | 180° | 1 |
|  | 2 | Right front fender | −1.08, −1.02, 2.345 | 180° | 1 |
|  | 3 | Left front fender | 1.08, −1.02, 2.345 | 180° | 1 |
| Ice cream truck | 1 | Roof, middle | 0, 0.42, 2.325 | 180° | 1 |
|  | 2 | Hood | 0, −1.12, 1.4 | 180° | 1 |
|  | 3 | Right front fender | −1.03, −1.6, 1.345 | 180° | 1 |
|  | 4 | Left front fender | 1.03, −1.6, 1.345 | 180° | 1 |
| Tow truck | 1 | Roof | 0, −0.12, 2.425 | 180° | 1 |
|  | 2 | Hood | 0, −1.45, 1.62 | 180° | 1 |
|  | 3 | Left hip | 1.14, 1.5, 1.83 | 180° | 1 |
|  | 4 | Right hip | −1.14, 1.5, 1.83 | 180° | 1 |

![The cat and the mirror ants on all five cars](../hall-of-mirrors/renders/cars.jpg)

- The old `Cat` is smaller, so she should fit in all of these places too. That wasn't tested.
- On the buggy, the old cat's two places on the rear wing are gone, because the fur went through the roof surfboard. On the right running board she's at 80%, or she'd poke Nana. The small one on the left rear fender is only needed in very full sets.
- **On the motorcycle there's only the rear fin,** and she leans with it if you attach her to `Scorchfin_Lean`. A second weapon that wants the fin has no room.

## What I made up

The design says washing line, huge pegs and a cat puffed up into a ball. These are my own additions and easy to leave out: the pegs have eyes and bite, the odd sock, the text on the sign, and that the tower breaker is carried by the scruff like a kitten.

## Materials

`M_Bounce_Paint`, `M_Bounce_Glow` and `M_Bounce_Hot` share one 2048 colour map and one 2048 roughness/metal map (green is roughness, blue is metal). Hall of Mirrors uses the same two maps and adds `M_Bounce_Glass`. They're in `source/maps/` and packed in the .blend files.

## Checks

- Every GLB was imported again. Triangles, materials, weights, skeleton and every clip match the .blend, with 0.000 m difference, and every loop closes.
- The cat was tested in all her clips, on real triangles, against each car, its driver and the parts of the other weapons. Nothing reaches a driver. The cushion and the tips of the fur touch the roof rack, the hood and the fenders.
- On the buggy, all 287,212 sets of six weapons with one of the two evolutions were tried. **Every set fits.** On the other cars only the single places were tested, not whole sets.

**Not done, and weak spots:** Unreal isn't tested, and there are no collision shapes. The fur is 14,000 triangles of solid tufts, and they cut through each other while she puffs up. From close by you can see that a peg doesn't quite close around the foot or the shorts, it only covers the spot. From far behind the car the pegs are small, and mostly the hanging surfers tell you what is going on. No sounds were made: a POOF, a snap of wood and a plop are missing.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). The tools and the colour maps here also make [Hall of Mirrors](../hall-of-mirrors/README.md). Run from `source/`.

```sh
python paint.py                                    # both maps
python package.py static-cling                     # static-cling.blend and three .glb files
python surfers.py static-cling                     # surfer-cling and breaker-cling
python check.py static-cling
python fit.py sweep && python fit.py cars          # places.json for both evolutions
python fit.py sets                                 # every set of six on the buggy
python stage.py static-cling static-cling 100 24   # on the coast
python studio.py static-cling cat washing-line     # on a plain background, all views are listed in the file
python ../../tools/evolution_icon.py ../../../last-weapons/icons/lightning-link.png ../icons/static-cling.png
```

`fit.py` needs the shapes that `more-weapons/source/places.py` and `last-weapons/source/places.py` leave in their `work` folders, so run those two first.
