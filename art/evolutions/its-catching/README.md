# Wipeout Buggy · It's Catching

The mini evolution of the **frost exhaust**. It comes at the last level, with the effect Speed is power.

**The joke:** the snowman's cold is contagious. The tiny germs from his sneeze are now as big as surfers. They wear woolly hats, hold a frozen surfer by the cheeks, rub noses with him and hop on to the next one, three times in a row. After that the germ catches his own cold and sneezes himself to bits. Only his hat is left.

| In action | The three hats |
|---|---|
| ![In action](renders/its-catching.jpg) | ![The three hats](renders/its-catching-hats.jpg) |

| From nose to nose | The one on the snowman |
|---|---|
| ![From nose to nose](renders/its-catching-up-close.jpg) | ![The passenger](renders/its-catching-passenger.jpg) |

Level 5 and the evolution, same light and camera. The two snowmen are drawn 1.9 times as large as they are:

![Level 5 and It's Catching](renders/its-catching-next-to-level-5.jpg)

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z. Each piece has its own root empty. The roots stand in a row for inspection, so set the root position when spawning. The icon is `icons/its-catching.png`, 512 × 512, transparent: the old icon in the purple ring of the evolutions.

## Pieces

All clips run at 24 fps, like those of the frost exhaust. They stay in place and loop on a copy of frame 1, unless they say once.

| Piece | What | Size, m | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `Germ_Mesh` | The big germ: angry eyes, a red nose that runs, mittens and snow boots | 1.1 wide, 1.7 high with a hat | Between his feet | 9,008 / 3,231 / 959 | 19 |
| `Germ_Hat_1` | Red bobble hat, for the first jump | | On the germ's skeleton | 1,158 / 370 / 89 | |
| `Germ_Hat_2` | Yellow and navy hat with ear flaps, for the second | | the same | 2,688 / 860 / 235 | |
| `Germ_Hat_3` | Purple and pink nightcap, far too long, for the third | | the same | 1,920 / 613 / 157 | |
| `Passenger` | A small one on the snowman's head, in place of the ice bag. Faces +Y like the snowman | 0.65 wide, 0.57 high | The origin of `Snowman` | 7,890 / 3,149 / 997 | 18 |

| Clip | Frames | |
|---|---:|---|
| `Germ_Pop` | 19, once | Shoots out of a sneeze as a ball, grows arms and legs, lands, and the hat comes down after him |
| `Germ_Idle` | 49 | Hops from one foot to the other, rubs his mittens and looks for the next nose |
| `Germ_Leap` | 25, once | Ducks, off the ground on frame 7, a star in the air, down on frame 20 |
| `Germ_Nose` | 31, once | Holds on to the other one's cheeks, rubs noses three times and pushes off |
| `Germ_Melt` | 31, once | Aah, aaah, and on frame 18 he bursts. The hat sails down |
| `Passenger_Sniffle`, `Passenger_Sneeze` | 73 and 29 | As long as `Snowman_Sniffle` and `Snowman_Sneeze`, play them together. The sneeze throws him up on frame 11 |
| `Surfer_Achoo` | 31, once | In `surfer-achoo.blend`: aah, aaah, and the sneeze is on frame 17. Start `Germ_Pop` there |

**Lighter versions.** The .blend holds them as `Germ_LOD1`, `Germ_Hat_1_LOD1` and so on, on the same skeleton. `package.py` also writes them as `its-catching-lod1.glb` and `-lod2.glb`. All pieces share one 2048 colour map and one 2048 map for roughness (green) and metal (blue).

## In the game

1. The frost exhaust works as at level 5. Hide the old small germs, `FrostCloud_Germs`.
2. A surfer who freezes plays `Surfer_Achoo`. On frame 17 spawn a `Germ` at **(0, −1.80, 0)** in front of him, facing the same way, with `Germ_Pop` and hat 1. Then the surfer plays `Surfer_Frozen` with `IceBlock`, as before.
3. The germ plays `Germ_Leap`. The game moves his root in an arc from frame 7 to 20, about 1.5 m high, to the nearest surfer who isn't frozen.
4. He lands on the surfer's face: root at **(0, −1.20, 0.78)** in the surfer's space, turned 180°, and plays `Germ_Nose`. The surfer freezes on frame 12.
5. Hop on with hat 2, then with hat 3. The hat shows which jump it is.
6. After the third jump he plays `Germ_Melt` and is gone.

- Show one hat at a time. The bones `hat`, `tail` and `drops` hold the hat, what swings from it, and the bits of the burst.
- **Bosses and surf vans** can't be frozen. The germ skips them.
- The skeleton of `Surfer_Achoo` is the one of `surfers/crowd`, so all six looks can use it. The tower breaker, car hunter, kite surfer, small surfers and crowd carrier have other skeletons and other head heights, so step 4 needs its own offset for them.
- **On the car.** Attach `Passenger` to the bone `head` of `Snowman_Rig`, keeping its place: at rest his origin is the snowman's. Hide the ice bag by scaling the bone `bag` to 0. Both exhausts have one.
- **How many triangles:** the nearest three germs full, LOD1 up to 30 m, then LOD2. The passenger is LOD1 while driving. This is a suggestion, not measured in Unreal.
- **Sounds it needs:** a surfer's sneeze, a hop, a squeaky nose rub and a wet pop. `frost_sneeze` still fits the snowman. They aren't in `sounds.csv` yet.

**For the F1 menu:** It's Catching on and off, the number of jumps, how far a germ can jump, how long the new ones stay frozen, and the size of the germs.

## Where it sits on every car

The snowman stays where he is, in the places of `Snowman` in each car's list from [`car-places`](../../car-places/README.md). The passenger makes him 0.6 m taller, but he fits in every one of them. **Only the buggy needs two more places.**

| Car | Places, X, Y, Z in the space of the car | Turn |
|---|---|---:|
| Buggy | Exhausts (±0.56, 1.835, 0.78), and **new, 16 cm further back: (±0.56, 1.995, 0.78)** | 0° |
| Motorcycle, **size 0.62** like all parts there, on its racks | Tail rack (−0.01, 1.73, 1.46), low rack (−0.01, 1.75, 0.66), side racks (0.99 and −1.01, 0.61, 1.02), rear racks (0.99 and −1.01, 1.25, 1.02), front racks (0.79 and −0.81, −0.43, 0.68), shelf (−0.01, 1.91, 2.18) | 180° |
| Monster truck | Tailpipes (±0.56, 2.60, 1.41) | 0° |
| Ice cream truck | Exhausts (±1.02, 2.70, 0.64) | 0° |
| Tow truck | Tail step (1.34, 3.06, 0.81), hips (±1.14, 1.50, 1.99), corners (±1.30, 2.10, 1.76), front fenders (±1.02, −1.70, 1.85), roof (0, −0.12, 2.585), hood (0, −1.45, 1.78) | 180° |
| Shopping cart | Nozzles (±0.45, 2.60, 0.84), and closer in at Y 2.52 and 2.44 | 0° |

The new places on the buggy are for when the bathtub or the T-Rex mortar (`BathTub`, `RexMortar`) stands on the fender beside him, because the passenger would touch them. The last 7 cm of the ring are still on the pipe there. Without these two places 9,193 sets of six weapons don't fit, with them all do.

**Any six weapons still fit.** `strike/source/fit_cars.py` runs the test of `car-places` with both evolved parts, this one and the vampire of [Strike!](../strike/README.md), in place of the old ones: 41 parts, 2,543,728 sets of six, swept through all their clips, against each car, its moving parts and all ten drivers. No set fails on any of the six cars.

## Good to know

- `Germ_Nose` is fitted to `Surfer_Frozen`. The heads of the six looks differ a little, so his mittens sink up to a few centimetres into big hair.
- The frozen surfers keep smiling, because the shared surfer has one painted mouth.
- The arms are simple tubes that stretch a little when he reaches.
- Between two jumps the pictures show the germ in the air. The arc itself is the game's job.
- Nothing here has been tried in Unreal yet.

## Build it again

Needs Blender 5.x, or the `bpy` module on Python 3.13, plus NumPy and Pillow. From `source`:

```
python paint.py                             # the maps
python run.py package.py its-catching       # its-catching.blend and three GLBs
python run.py surfer_achoo.py               # surfer-achoo.blend and .glb
python run.py verify.py its-catching        # reads the GLBs back and compares every clip
python run.py film.py its-catching          # every clip as pictures, into work
python run.py shot.py its-catching 100 40 work
```

The kit, the fit tests and the close-ups are shared with Strike! and live in [`strike/source`](../strike/source). `parts.py`, `sweeps.py`, `fit_cars.py` and `closeups.py` there cover both. No downloaded models or generated images were used.
