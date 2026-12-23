# Surfboards under the cars

Drive onto deep water fast enough and a surfboard flips out from under the car. For surfing on all water and for the end of the giant dam, see [finale.md](../map-dam/finale.md#5-surfing-on-water). Every car has its own board.

![All six cars on the lake of the giant dam](renders/all-six.jpg)
![The buggy from behind](renders/chase.jpg)

| | |
|---|---|
| ![Buggy](renders/buggy.jpg) | ![Motorcycle](renders/motorcycle.jpg) |
| ![Monster truck](renders/monster-truck.jpg) | ![Tow truck](renders/tow-truck.jpg) |
| ![Ice cream truck](renders/ice-cream-truck.jpg) | ![Shopping cart](renders/shopping-cart.jpg) |

![All six from above](renders/top.jpg)
![All six from below](renders/under.jpg)

## What's in here

| File | What |
|---|---|
| `car-boards.blend` | Six boards, six wakes and six rigs with their clips |
| `car-boards-lods.blend` | Two lighter versions of each, `LOD1` and `LOD2`, on the same bones |
| `car-boards.json` | Size, ends, height above the water and triangles of each |
| `source/` | The scripts that make all of it |

Metres, Z up, front facing −Y. 30 frames a second. Color is painted into the layer `Dye`, there are no textures.

| Car | Its board | Size (W × L × H) | Wheels above the water | Triangles, near to far |
|---|---|---|---:|---:|
| Buggy | Teal with sunset stripes and its number 05. "NO BRAKES" | 3.24 × 7.76 × 1.72 m | 0.221 m | 11,585 / 7,357 / 1,124 |
| Motorcycle | Thin and black, with flames. "TOO HOT" | 1.72 × 6.60 × 1.48 m | 0.177 m | 10,824 / 7,322 / 1,816 |
| Monster Truck | Two boards held together with tape. "MAX LOAD: 1 SURFER" | 4.40 × 9.62 × 2.30 m | 0.287 m | 12,265 / 8,790 / 1,690 |
| Tow Truck | A bone with paw prints. "FETCH!" | 4.61 × 8.67 × 1.90 m | 0.265 m | 10,675 / 7,023 / 1,522 |
| Ice Cream Truck | An ice pop with a bite taken out. The stick says "TRY AGAIN" | 3.84 × 9.53 × 2.00 m | 0.287 m | 11,567 / 7,611 / 1,014 |
| Shopping Cart | An ironing board with a burn mark. "NOT A SURFBOARD" | 3.12 × 7.97 × 1.38 m | 0.144 m | 12,659 / 9,022 / 3,320 |

The height includes the fins. The undersides say "THIS SIDE DOWN", except the monster truck's ("OW.") and the cart's ("SIZE: XL"). Each wake has 7,808 / 3,060 / 840 triangles.

## Names, origin and bones

`Board Buggy`, `Wake Buggy` and `Buggy board rig`, and the same for the other five.

**The origin is where the car stands:** the wheels touch the deck at height 0, so the board goes in the same place as the car. Bones are `root`, `car`, `board`, `middle`, `wing.L`, `wing.R`, `nose`, `tail`, `fins`, `foam.L`, `foam.R` and `foam.back`. The names are the same for all six, but the bones sit in different places, so each board needs its own skeleton.

## Clips

| Clip | Frames | Use |
|---|---:|---|
| `Board_Flip_Out` | 1–18, once | Unfolds under the car and snaps flat. The car hops 0.34 m, highest on frame 10. The foam starts by itself |
| `Board_Surf` | 1–49, loop | Bobs and rolls. Frame 49 is frame 1 |
| `Board_Land` | 1–17, once | After a jump: dips 0.2 m and springs back. Lowest on frame 4 |
| `Board_Fold_In` | 1–16, once | Folds up and slips back under the car |

## What the game has to do

- **Put the car on the bone `car`,** or add that bone's movement to the car's body. Otherwise the board cuts through the wheels while it unfolds.
- **While surfing,** the ground for the wheels is the water plus the height in `car-boards.json`. The speeds come from finale.md: on above 9 m/s, off below 7 m/s.
- **Hide the board** when it isn't in use. In frames 1–3 of `Board_Flip_Out` and from frame 12 of `Board_Fold_In` it's small and tucked under the body.
- **Hide the wake in the air.** It's an object of its own, so the game's own spray can replace it.
- **No collision** on the board or the wake.
- **On the king's golden board** the cars need no board of their own. All six fit on it. Lift them by this much: buggy 0.02, motorcycle −0.02, monster truck 0.06, tow truck 0.07, ice cream truck 0.07, shopping cart 0.01 m.
- The buggy's trick with a surfboard can use this board and its clips too.

## Worth adding to the F1 menu

- Play each of the four clips on the car you're driving
- Any board under any car
- Wake on or off, and its size
- Height above the water
- The speeds where surfing starts and ends

## Checked

`python source/check.py` does this again for every car, with the finished cars from this repo.

- The wheels stand on the deck to within 3 cm
- The front wheels turn 30° each way without touching the board
- Nothing touches the car in any frame where the board is out, in all four clips
- `Board_Surf` closes. Flipping out, landing and folding in share one resting pose, and `Board_Surf` starts within 6 cm of it, so blend over a few frames
- Both files exported as GLB and loaded again: same meshes, bones and clips

## Not solved yet

- **Nothing here has been in Unreal,** and surfing itself doesn't exist in the game yet.
- **The wake is a stand-in.** It's solid foam balls that move only a little. Real spray from the game would look better.
- **The folded board is a cheat.** No board this big fits under a car, so it shrinks to a third while the body hides it. From very low you may see it pop.
- **The hinges show** as thin lines across the deck. That's on purpose, but not everyone will like it.
- The letters are coarser in `LOD1` and gone in `LOD2`.

## Build it again

With Blender 5.3.1 as a Python module, in `source/`:

```
python package.py                        # both .blend files and the .json
python check.py                          # or check.py "Tow Truck" for one car
python shots.py car "Tow Truck" 100 48   # add back for the other side
python shots.py top 100 48               # or under
python shots.py all 100 40               # or chase, on the lake
python shots.py film 75 8                # 120 pictures for the film
```

The boards use the tools of [`last-ride`](../map-dam/pieces/last-ride). Before the lake pictures, run its `source/props.py` once.
