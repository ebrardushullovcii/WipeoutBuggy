# Wipeout Buggy · Strike!

The mini evolution of the **sunscreen slick**. It comes at the last level, with the effect Speed is power.

**The joke:** whoever slips on the sunscreen becomes a bowling ball. His head turns into one, with the finger holes for eyes and the thumb hole for a mouth. He slides down the lane on his belly and knocks over everybody in his way, and STRIKE! pops up in big letters. The faster you drove, the farther he goes.

| In action | From the building view |
|---|---|
| ![In action](renders/strike.jpg) | ![From above](renders/strike-from-above.jpg) |

| The ball | The vampire's bat |
|---|---|
| ![The ball](renders/strike-ball.jpg) | ![The bat](renders/strike-sunshade.jpg) |

The lane, two balls, the pins and the sign:

![All pieces](renders/strike-up-close.jpg)

Level 5 and the evolution, same light and camera. The two vampires are drawn 1.5 times as large as they are:

![Level 5 and Strike!](renders/strike-next-to-level-5.jpg)

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z. Every piece has its own root empty. The roots stand in a row for inspection, so set the root position when spawning. The icon is `icons/strike.png`, 512 × 512, transparent: the old icon in the purple ring of the evolutions.

## Pieces

All clips run at 24 fps, like those of the sunscreen slick. They stay in place and loop on a copy of frame 1, unless they say once.

| Piece | What | Size, m | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `Lane_Mesh` | One tile of the lane: polished boards, two gutters, and kerbs of piped sunscreen. Takes the place of `Slick_Tile` | 8.4 × 2.0 × 0.97, of which 0.5 under the ground | On the ground, middle of the tile | 1,328 / 248 / 44 | 11 |
| `Lane_Arrows` | The same tile with the five arrows. Use it **instead of** `Lane_Mesh`, not on top | the same | the same | 1,328 / 248 / 44 | the same |
| `Lane_End` | Rounded end with the black foul line | 8.6 × 1.8 × 0.97 | Where it joins a tile, points along −Y | 1,410 / 180 / 180 | 1 |
| `StrikeBall` | The ball with a face, over the surfer's head | 0.84 across | Middle of the ball | 2,016 / 805 / 473 | 5 |
| `Pin` | A bowling pin that is scared | 0.97 high | Between its feet | 836 / 334 / 116 | 2 |
| `StrikeSign` | STRIKE! with a red splash and seven flying pins | 10.4 wide with pins, letters about 6.5 | Middle of the letters, faces −Y | 15,436 / 6,946 / 2,467 | 16 |
| `CountBall` | On the car: a bowling ball that is a bat, with two pins for fangs. It sits on the lid of his coffin, in a gold ring. His parasol goes | 1.2 × 0.5 × 0.5 | The origin of `Coffin` | 3,668 / 1,163 / 489 | 7 |

| Clip | Frames | |
|---|---:|---|
| `Lane_Land` | 17, once | The kerbs squirt out, and the boards drop in from the middle outwards |
| `Lane_Dry` | 25, once | The boards sink one after the other and the sunscreen melts away |
| `Lane_End_Land`, `Lane_End_Dry` | 17 and 25, once | The same for the end |
| `Ball_Pop` | 16, once | The ball pops up over his head |
| `Ball_Roll` | 13 | Rolls, eyes and mouth with it |
| `Ball_Dizzy` | 25 | He has come to a stop |
| `Pin_Wobble`, `Pin_Spin` | 25 and 13 | Trembles on the spot. Spins through the air |
| `Strike_Pop` | 49, once | The splash bursts, the letters jump out one after the other, the pins fly, and all of it is gone on the last frame |
| `CountBall_Idle`, `CountBall_Pump` | 97 and 25 | As long as `Count_Idle` and `Count_Pump`, play them together |
| `CountBall_Strike` | 33, once | Cheers for a strike |
| `Surfer_Bowl` | 13 | In `surfer-strike.blend`: slides on his belly. His own head is hidden |
| `Surfer_PinWobble` | 25 | Stiff as a pin and wobbling, for those who are nearly hit |
| `Surfer_PinFly` | 13 | Stiff as a pin and spinning in the air. The root is the middle of his body |

**Lighter versions.** The .blend holds them as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes them as `strike-lod1.glb` and `-lod2.glb`. The lighter tiles are built by hand, so the edges of two neighbours still meet. All pieces share one 2048 colour map and one 2048 map for roughness (green) and metal (blue).

## In the game

- **The lane.** Lay it where the trail of the slick would be. Tiles join front to back, 2 m each, with `Lane_End` at both ends. Every third tile is `Lane_Arrows`. Bend the tiles along the road as a spline mesh, as in the pictures: rigid tiles leave steps on hills. For another width, scale X by the width of the trail ÷ 8.2.
- **Direction.** The arrows point along −Y of the tile. Turn that towards where the car is going.
- **Land and dry.** Play `Lane_Land` on each new tile and `Lane_Dry` at the end of its time. A spline mesh has no bones, so scale its height there instead.
- **Who slips** plays `Surfer_Bowl`. Attach `StrikeBall` to the surfer's root at **(0, −0.98, 0.42)** and play `Ball_Pop`, then `Ball_Roll`. Hide the board. The game moves the root along the lane and on through the crowd. How far depends on the car's speed when he slipped.
- **Who gets hit** plays `Surfer_PinFly` until he lands, then a normal wipeout. The ones next to him play `Surfer_PinWobble`. The skeleton is the one of `surfers/crowd`, so all six looks can use the clips. The tower breaker, car hunter, kite surfer, small surfers and crowd carrier have other skeletons.
- **Bosses and surf vans are too heavy.** The ball bounces off, and plays `Ball_Dizzy`. So does everybody else who has come to a stop.
- **STRIKE!** pops up when one ball has knocked over several. One sign at a time, about 5 m above the last hit, turned to the camera. Use LOD1 or LOD2 of it unless it is very close.
- **On the car.** Put `CountBall` on the coffin's origin, raised by 0.496 m like the vampire at level 5. Hide his parasol by scaling the bone `shade` of `Count_Rig` to 0. Play `CountBall_Idle` with `Count_Idle`, `CountBall_Pump` with `Count_Pump`, and `CountBall_Strike` for each STRIKE!
- **Sounds it needs:** a ball rolling on wood, pins falling, and a cheer. They aren't in `sounds.csv` yet.

**For the F1 menu:** Strike! on and off, how far a ball rolls, how much of that comes from the speed, how many hits make a STRIKE!, the width of the lane, and the size of the letters.

## Where it sits on every car

The evolved part stands in the places of `Coffin` in each car's list from [`car-places`](../../car-places/README.md). With the bat it is 1.97 m high, about as high as with the parasol. All places turn it by 180° about Z, so he looks at the player.

| Car | Places, X, Y, Z in the space of the car |
|---|---|
| Buggy | Rear bumper (0, 2.62, 0.50), roof (0, 0.30, 2.18), rear fenders (±1.18, 1.80, 1.36), front bumper (0, −2.55, 0.60) |
| Motorcycle, **size 0.62** like all parts there, on its racks | Low rack (−0.01, 1.75, 0.50), side racks (0.99 and −1.01, 0.61, 0.86), rear racks (0.99 and −1.01, 1.25, 0.86), front racks (0.79 and −0.81, −0.43, 0.52), tail rack (−0.01, 1.73, 1.30) |
| Monster truck | Tailgate (0, 2.47, 2.31), behind the bumper (0, 3.25, 1.22), bed rails (±1.24, 2.10, 2.33), front fenders (±1.08, −1.02, 2.345) and (±1.06, −1.98, 2.345), roof (0, 0.16, 2.99) |
| Ice cream truck | Behind the spoon (0, 3.36, 0.54), right rear fender (−1.50, 1.56, 1.675), roof (0, 0.42, 2.325), left front fender (1.03, −1.60, 1.345), deck behind the seats (−0.24, 1.57, 1.485), left rear fender (1.14, 1.56, 1.675), right front fender (−1.03, −1.60, 1.345) |
| Tow truck | Left front fender (1.02, −1.70, 1.69), roof (0, −0.12, 2.425), hips (±1.14, 1.50, 1.83), right front fender (−1.02, −1.70, 1.69) |
| Shopping cart, on its crates | Rear crates (±0.50, 2.92, 1.50) and between them (0, 3.05, 1.50), pallet (0, −0.42, 2.98) and (0, 0.84, 2.98), front crates (±0.50, −2.88, 1.02) and between them (0, −3.00, 1.02). **Leave out the rim crates** |

**The player sees the road.** From the camera behind the car, he hides 8% of the road on average over all places of the six cars when he stands still. Before he evolves, it's 7%. On the shopping cart's rim crates he hides just over a quarter while he moves. When he evolves there, move him to the first free place. Everywhere else he can stay where he is.

**Any six weapons still fit.** `fit_cars.py` runs the test of `car-places` with both evolved parts, this one and the snowman of [It's Catching](../its-catching/README.md), in place of the old ones: 41 parts, 2,543,728 sets of six, swept through all their clips, against each car, its moving parts and all ten drivers. No set fails on any of the six cars. On the buggy that needs the snowman's two extra places, see there.

## Good to know

- In motion he hides the most, 21 to 24% of the road, on the buggy's rear fenders, the tow truck's hips, and the ice cream truck's left rear fender and deck. About half of that is the vampire and his coffin, without the bat.
- The surfer's neck ends inside the ball. Look at it from below and you see that there's no head in there.
- The lane is flat across. On a steep side slope one kerb digs in and the skirt of the other shows, up to 0.5 m.
- In the pictures the tiles are bent in Blender. Nothing here has been tried in Unreal, and the triangle advice isn't measured.
- `Lane_Dry`, `Ball_Dizzy` and `CountBall_Strike` were checked in motion, but aren't in the pictures.

## Build it again

Needs Blender 5.x, or the `bpy` module on Python 3.13, plus NumPy and Pillow. From `source`:

```
python paint.py                       # the maps
python run.py package.py strike       # strike.blend and three GLBs
python run.py surfer_strike.py        # surfer-strike.blend and .glb
python run.py verify.py strike        # reads the GLBs back and compares every clip
python run.py film.py strike          # every clip as pictures, into work
python run.py parts.py                # both evolved car parts, put together
python run.py sweeps.py               # the space every part needs, through all its clips
python run.py fit_cars.py shapes      # then with hero-buggy, monster-truck ... twice each: the car's shape, then the test
python run.py closeups.py strike-ball 1800 32
python run.py shot.py strike-all 100 32 work
```

`run.py` borrows the tools of `super-weapons/source` and changes nothing there. No downloaded models or generated images were used.
