# Wipeout Buggy · The springboard and the aim marks

The pool springboard on the car that throws items like a catapult, and everything you see while you aim: the arc, the ring, the mark in its middle and the column of light. The plan is in [docs/road-items.md](../../docs/road-items.md). Built with Blender in a cloud session, with the tools of [`super-weapons`](../super-weapons) and [`road-items`](../road-items).

![Let go: Grandpa is on his way](renders/fling.jpg)

| The button is held, with Grandpa's real ring of 16 m | Hero buggy with six weapons |
|---|---|
| ![Held](renders/hold.jpg) | ![On the buggy](renders/on-hero-buggy.jpg) |

| Held, with a small Grandpa | Held, empty | Folded | It lets go |
|---|---|---|---|
| ![Held](renders/held.jpg) | ![Empty](renders/held-empty.jpg) | ![Folded](renders/folded.jpg) | ![Fling](renders/fling-close.jpg) |

| From above | The duck | The spring |
|---|---|---|
| ![Top](renders/top.jpg) | ![Duck](renders/duck.jpg) | ![Spring](renders/spring.jpg) |

| The aim marks, and red for places where nothing can stand | The clips |
|---|---|
| ![Aim marks](renders/aim.jpg) | ![Clips](renders/clips.jpg) |

On the other cars, each with six weapons: [monster truck](renders/on-monster-truck.jpg), [ice cream truck](renders/on-ice-cream-truck.jpg), [tow truck](renders/on-tow-truck.jpg), [motorcycle](renders/on-motorcycle.jpg), [shopping cart](renders/on-shopping-cart.jpg). Folded on the buggy: [picture](renders/folded-on-hero-buggy.jpg). The three levels of detail: [picture](renders/lods.jpg).

## Files

1 unit is 1 m, Z up, the car's front is −Y and its right side is −X. 30 frames a second. Git ignores the GLBs, `package.py` writes them.

| File | What |
|---|---|
| `springboard.blend` | The board with its bones and clips, and two kinds of bars that hold it on the car |
| `aim.blend` | The floats, the marks and the column |
| `places.json` | Where it goes on each of the six cars |
| `source/maps` | `Springboard_Paint` (colour) and `Springboard_ORM` (roughness in green, metal in blue), 2048², shared by the board and the marks. `Aim_Column`, 64 × 512 with alpha |

| Object | Size, m | Triangles: full / LOD1 / LOD2 |
|---|---|---:|
| `Springboard_Mesh` | Board 0.45 × 1.6, with frame 0.73 × 1.72 | 3,192 / 1,308 / 416 |
| `Springboard_Bars` | 1 long, stretched to fit the car | 152 / 88 / 56 |
| `Springboard_BikeBars`, only on the motorcycle | 0.40 × 1.40 × 0.74 | 744 / 248 / 72 |
| `Aim_Float`, `Aim_Float_White`, `Aim_Float_No` (red) | 0.33 thick, 0.31 long | 164 / 64 / 20 each |
| `Aim_Mark`, `Aim_Mark_No` (red) | 2.48 across, 0.2 high | 96 / 54 / 30 each |
| `Aim_Column` | 1.24 across, 6 high | 40 / 24 / 16 |

The board is slightly over the 3,000 / 1,000 / 350 of the plan, because the round corners and the spring need it. There is only ever one on screen.

**Materials:** `M_Springboard_Paint` for the board, `M_Aim_Glow` for the marks (the same picture, and it glows a little by itself), `M_Aim_Column` for the column (see-through, glowing, seen from both sides).

**Pivots:** the origin of `Springboard` is the front end of its long hinge. The floats have theirs in the middle, with −Y along the rope. The marks and the column have theirs on the ground.

**Bones:** `root`, `hinge`, `spring`, `board_1`, `board_2`, `board_3`. The empty `Item_Spot` hangs on `board_3`. It's where the item stands, with the item's own origin.

## Clips

| Clip | Frames | What |
|---|---|---|
| `Board_Out` | 1–8 | Rolls out of its place like the leaf of a table and wobbles. Frame 1 is folded, frame 8 is straight and ready |
| `Board_Hold` | loop 48 | Bent back as deep as it goes, with a light tremble. Frame 49 is a copy of frame 1 |
| `Board_Fling` | 1–12 | From the first frame of `Board_Hold`. **The item leaves on frame 4.** Ends straight |
| `Board_Flick` | 1–10 | For a tap. The end dips behind the car and **the item slides off on frame 4** |
| `Board_Away` | 1–15 | Folds away again. Ends on frame 1 of `Board_Out` |

## Where it sits

**Behind the right rear wheel, not in front of it.** In front there was no room: the wave taps, the tsunami flippers, the sawfish and other parts on the running boards need that space. The plan allows moving it back.

Folded, the board stands on its long edge along the side of the car, with NO DIVING facing out. It rolls out by 90° and points up and backwards.

| Car | Origin X, Y, Z | Size | Bars | Highest point | Farthest from the car's middle |
|---|---|---:|---|---:|---:|
| Hero buggy | −1.475, 1.55, 0.50 | 1 | `Springboard_Bars` × 0.87 | 1.91 m | 2.17 m |
| Monster truck | −1.775, 2.525, 0.75 | 1 | `Springboard_Bars` × 0.94 | 2.16 m | 2.47 m |
| Ice cream truck | −2.05, 2.20, 0.625 | 1 | `Springboard_Bars` × 1.09 | 2.04 m | 2.74 m |
| Tow truck | −2.15, 2.15, 0.775 | 1 | `Springboard_Bars` × 0.59 | 2.19 m | 2.84 m |
| Motorcycle | −0.65, 1.80, 0.42 | 0.62 | `Springboard_BikeBars` | 1.29 m | 1.08 m |
| Shopping cart | −1.60, 1.95, 0.75 | 1 | `Springboard_Bars` × 1.14 | 2.16 m | 2.29 m |
| Lawnmower | −1.10, 1.30, 0.55 | 0.62 | `Springboard_Bars` × 1.05 | | |
| Bumper car | −1.02, 1.25, 0.56 | 0.62 | `Springboard_Bars` × 0.76 | | |
| Swan boat | −1.42, 1.65, 0.65 | 0.62 | `Springboard_Bars` × 1.16 | | |
| Dragster | −1.25, 2.75, 0.70 | 0.62 | `Springboard_Bars` × 1.0 | | |
| Stretch limo | −1.50, 2.50, 0.50 | 1 | `Springboard_Bars` × 0.55 | | |

The last five were fitted with boxes around the board's whole swing: it touches no part of the car, and of about 1,900 weapon places only 22, among them the first place of the tsunami flippers on the bumper car and the swan. No turn on any car. The number behind the bars stretches them along their own X, so their ends disappear in the car. The heights are for the whole swing, so the board itself stays under 2.3 m even after you let go.

**Checked on real triangles,** through every frame of every clip: the board and its bars touch nothing on any car. That's 2,393 weapon places, at every level, with the super weapons, the racks, the turning wheels, all ten drivers, the [surfboards that flip out under the cars](../car-boards) and the mini evolutions that add something to the car. The mirror ants weren't tested, they stand on the headlights. The board covers none of the road ahead in the game's camera while it's held.

**The item itself is a different story.** At a quarter of its size, compared as a simple box:

- On the monster truck and the tow truck it touches nothing.
- **On the buggy, Grandpa brushes most weapons on the right rear fender,** the goat only `JudgeDesk`, `LaserCat` and `FluffCat`.
- On the motorcycle he brushes large parts on the right rear rack, the conga drum also on the low rack, and the tsunami flippers when they sit at the back.
- On the shopping cart he brushes `JudgeDesk` and `LaserCat` on the right rim crate and the conga drum on the right rear crate. On the ice cream truck, the scoops when they swing.

It only shows while the button is held. If it bothers you, make the item smaller on those cars before moving anything.

## What the game has to do

1. **Put it on the car** with `places.json`: the board, and the right kind of bars. The bars never move. Show both all the time, folded in frame 1 of `Board_Out`.
2. **Button down:** `Board_Out`, then `Board_Hold`. Put the item on `Item_Spot` at a quarter of its size. The spot turns with the board, so the item leans with it.
3. **The farther the ring, the deeper it bends.** Mix `Board_Hold` with the last frame of `Board_Out`: 0 for the shortest throw, 1 for the longest.
4. **Let go:** `Board_Fling` from the same mix. On frame 4, take the item off `Item_Spot` and let it fly from there. Let it grow to full size in the first third of the flight.
5. **Tap:** `Board_Out` twice as fast, `Board_Flick`, item off on frame 4.
6. **Cancelled, or done:** `Board_Away`.

**The arc** is one float about every 0.7 m along the flight, starting 1 m after the board. **The ring** is one float about every 0.55 m around the reach of the item, on the ground: height of the ground + 0.17 m. Every fourth one is white. So every ring is equally thick, no matter how large. Grandpa's 16 m need 183 floats, the goat's 3 m need 34. Use one instanced mesh for each colour, with LOD1 for everything farther than about 15 m.

- Let the floats run slowly towards the goal, about 1 m/s. Then even a still picture shows the direction.
- `Aim_Mark` lies in the middle, turned to the camera. `Aim_Column` stands on it.
- **Red:** swap to `Aim_Float_No` and `Aim_Mark_No` and hide the column. Yellow and red also differ in the picture on the mark, a star and a cross, so it doesn't depend on seeing colours.
- No shadows for all of them, and nothing may collide with them.
- The bright outline of everyone in the ring isn't a model. The game has to draw it.

**Sounds** are ready in [`sound`](../sound): `board_out`, `board_bends_loop`, `board_fling`, `board_flick` and `board_away`.

**F1 menu:** lines for the page "Items" that belong to these models: show the springboard (off, on), try each clip (Enter), how deep it bends (0 to 150%), size of the item on it (10 to 50%), distance between the floats (0.4 to 2 m), size of the floats (50 to 200%), speed of the floats (0 to 5 m/s), column of light (0 to 12 m high), always red (off, on).

## What I made up

The plan left the look of the aim marks open. **They are the lane rope of a swimming pool,** yellow and white floats with dark ends, so they belong to the springboard and stay visible on sand, grass and road. Also mine: the place behind the wheel, the way it folds, the NO DIVING sign, MAX. 1 ~~PERSON~~ GRANDPA, the little wheel at the side, the bars, the footprints on the mat and the mark in the middle of the ring.

## Known limits

- Not tested in Unreal. There are no collision shapes, and it doesn't need any.
- **Folded, it sticks out behind most cars:** 1.3 m on the buggy, 1.4 m on the monster truck and the motorcycle, 1.2 m on the shopping cart, 0.9 m on the ice cream truck and nothing on the tow truck. That's the price for the place behind the wheel. It doesn't change the driving as long as nothing collides with it, but it can poke into a wall when you back up.
- From the driver's camera the item hides most of the board while you hold. You see the board best when it lets go.
- The nearest floats of the arc look large, because they start next to the camera's car. If they get in the way, start the arc later.
- On steep slopes a float can sink into the ground by a few centimetres.
- The bars end inside the car's body without a bracket.
- The goat wasn't finished yet, so he's only tested as a box.

## Build it again

Needs Blender 5.3 as the Python module `bpy`, NumPy and Pillow. In `source`:

```
python paint.py                                   the pictures
python package.py springboard                     springboard.blend and its GLBs
python package.py aim                             aim.blend and its GLBs
python verify.py springboard                      compares .blend and GLB, clip by clip. Also: aim
python studio.py [name ...] [pixels]              close-ups
python stage.py hold 100 32                       the pictures on the coast map. Also: fling
python on_cars.py hero-buggy Board_Hold:1 grandpa 52 14 6.6 900 SawFish Octopus    on a car, with weapons
python pictures.py                                small JPGs into renders
```

To test the places again, run `car-places/source/cars.py` for all cars, the monster truck first, then `shapes.py` and `places.py`. `places.py <car> find` lists all free spots on a car.
