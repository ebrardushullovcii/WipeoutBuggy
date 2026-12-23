# Go With the Flow

> "Let go. No, really. Let go of the board."

Max Volume and the whirlpool tower, linked: they have opened a wellness retreat. Gurgle sits in a hot tub with cucumber slices on his eyes, and Max whispers for the first time in his life. Every 7 seconds a calm, giant whirlpool opens in the thickest crowd. The surfers sit down in rubber rings, close their eyes and drift around and down.

![Go With the Flow on the coast map, with the lighthouse](renders/flow.jpg)

The design is in [docs/max-volume.md](../../../docs/max-volume.md).

**The new jokes, only when they stand together:**

- **Max's volume is on MIN.** There is a sign that proves it, and he keeps one hand on the knob so nobody turns it up.
- **LET GO. NO, REALLY. LET GO OF THE BOARD.** Five surfers already did. Their boards stand in a rack: BOARDS STAY OUTSIDE. SO DO WORRIES.
- **The whispering goes straight into Gurgle's ears,** from a studio microphone through a very long cord into headphones as big as armchairs.
- The surfers get cucumber slices too. That also solves how they close their eyes, because their faces have no eyelids.
- HIS MAJESTY has his own towel, his cistern keeps the stones hot, and one of the three ducks has a crown.

| | |
|---|---|
| ![Gurgle](renders/gurgle.jpg) | ![Max](renders/max.jpg) |
| ![The whirlpool](renders/pool.jpg) | ![A surfer who let go](renders/ring.jpg) |

## Files

| File | What it is |
|---|---|
| `go-with-the-flow.blend` | The tower, the whirlpool, ring and slices, two lighter versions, collision shapes and 11 clips. To watch a clip, run the text `play_clip.py` inside it |
| `surfer-flow.blend` | Two clips for the surfers, on their usual 20-bone skeleton |
| `parts.json` | For each part its parent, place, pivot, size and triangles. Also collision, the cord, the whirlpool and where the slices go |
| `moves.json` | All clips for the game. The moments for sounds are also in [`sounds.md`](../../speaker-tower/sounds.md) |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `python source/export.py` writes them from the .blend: the tower with its clips, `-road` with the whirlpool, ring and slices, `-lod1`, `-lod2` and `-collision`. `python source/surfers.py` writes `surfer-flow.glb`.

## Ground and size

**What I assumed:** the same as for Flume of Doom. A merged tower stands on the 28 × 10 m foundation of two linked squares, and the origin goes on the marker `TowerGroup_NN` in the middle. Both look to −Y, so turn −Y to the road.

| | |
|---|---|
| Whole tower | 33.7 m wide, 14 m deep, 28.1 m to the crown of the top duck |
| Below 3 m | X −14.9 to 16.1, Y −5.3 to 6.2. The tub and the console reach a bit past the foundation |
| Gurgle | In the middle at X −3, 1.32 times as big as on his own tower. The size is already in the meshes and in the clips |
| Max | At X 10, the size of his own tower, turned 14 degrees towards Gurgle |

- **There is one look,** whichever paths the two towers had before.
- Only pairs were looked at. With a third linked tower somebody has to look again.

## Parts

![Front](renders/front.jpg)

`GU_` is Gurgle, `MV_` is Max, `GF_` is new. Gurgle's names, UVs and materials are the same as on his own tower. Max keeps his head, and has new arms, a bathrobe and slippers.

| Part | What it is | Moves |
|---|---|---|
| `GF_Base` | Root of everything | - |
| `GF_Cucumber_L`, `_R` | On Gurgle's eyes. Pivot in the eyeball, so a slice slides up over it | In `Faster` and `KnockedOut` |
| `GF_Headphones` | On his lid, with a microphone | With the lid |
| `GF_Coconut` | In his right hand instead of the plunger. Always stays upright | Yes |
| `GF_Towel`, `GF_Stones`, `GF_Duck_3` | On his cistern | The stones wobble |
| `GF_Tub`, `GF_Water`, `GF_Duck_1`, `_2` | He sits in it | The water and the ducks |
| `GF_Dipper_1` to `_3` | The bamboo fountain, from top to bottom. Each fills up, tips over and knocks: tok | Yes |
| `GF_FX_Spout`, `GF_FX_Fall_1` to `_3`, `GF_FX_Steam_1` to `_6` | Water and steam as plain meshes. Swap them for real effects if you like | Yes |
| `GF_Cord` | From the jack to the headphones. Its own Z runs along it | Follows the lid |
| `GF_Knob` | The volume, on MIN | In `Idle` |
| `GF_Flames` | All candle flames in one part | Flicker |
| `MV_Hand_R_Point`, `_Open`, `_Thumb`, `MV_Hand_L_Open`, `_Thumb` | Shapes of his hands. The ones he doesn't need are scaled to almost nothing | Yes |
| Everything else in `GF_` | Signs, gate, candles, rack, microphone, plinth | - |

![The fountain, the tub and the stones](renders/tub.jpg)

**Materials:** `M_Gurgle_Paint` and `M_Gurgle_Glass` as before, `M_Max_Enamel` as on his own tower, `M_Flow_Paint` and `M_Flow_Glow` (2048 px, new). Gurgle's two pictures are read from `whirlpool-tower/source`. The others are packed.

## On the road

![Everybody lets go](renders/bliss.jpg)

| Part | What it is | Triangles |
|---|---|---:|
| `GF_Pool_Water` | The calm whirlpool, 10 m in radius at scale 1 | 1,872 |
| `GF_Pool_Petals` | Water lilies and petals. They turn with the water | 6,844 |
| `GF_Pool_Rim` | Foam and pebbles. Does not turn. 1.5 m outside the radius | 8,696 |
| `GF_Pool_Hole` | The golden plughole | 580 |
| `GF_Ring` | Rubber ring with a duck's head. Origin in its middle, −Y ahead | 1,448 |
| `GF_Surfer_Slices` | Cucumber for one surfer | 212 |

It lies on the road like Gurgle's own whirlpool, and nothing needs a hole in the ground. The outer edge is about 0.8 m high. On a slope, lay all four pieces along the ground and lift them until the rim is free. No collision: cars drive over it.

**What the game has to do**

1. Play `Flow`. At 0.65 s put the four pool pieces into the thickest crowd and play `PoolOpen`, then loop `PoolDrift`.
2. Every surfer in it loses the board, gets a `GF_Ring` and `GF_Surfer_Slices`, and loops `Surfer_Drift`. Start everybody at another frame. The root is the middle of the ring, about 0.1 m above the water.
3. Let them circle clockwise and slowly inwards. `drifting()` in `source/shots.py` is the way I did it in the pictures.
4. **While the car drifts around it,** loop `PoolFast` instead of `PoolDrift` and `Faster` on the tower. It is exactly twice as fast.
5. In the middle play `Surfer_DriftDown` once. He goes down feet first and waves. Leave the ring on the hole for a moment, then remove both.
6. When it's over: `PoolClose`, and `Gone` on the tower.

**The slices** hang on the bone `head`. In the rest pose they sit right when their pivot is at (0, -0.09, 1.313) in the surfer's own metres. All six looks have their eyes in the same place, so one part fits everybody.

## Clips

| Clip | Seconds | What happens |
|---|---:|---|
| `Idle` | 6, loop | Gurgle breathes and has a sip, Max whispers into the microphone, the bamboo tips over every 3 s |
| `Flow` | 4.4 | The attack. One long sigh, the whirlpool opens at 0.65 s, both sway along |
| `Faster` | 1.6, loop | While the car drifts around the whirlpool. Gurgle peeks, Max cheers as quietly as he can |
| `Shush` | 1.8 | Somebody was loud. Max points his finger at them at 0.36 s |
| `Gone` | 1.8 | The last one is down. A gulp at 0.55 s, a sigh, and Max waves goodbye |
| `KnockedOut` | 5 | So relaxed that nothing works any more. They stay in the last pose |
| `Revive` | 1.3 | Wide awake again, starts where KnockedOut ends |
| `PoolOpen` | 1.2 | The whirlpool opens, full size at 0.7 s |
| `PoolDrift` | 8, loop | One calm turn, clockwise from above |
| `PoolFast` | 4, loop | Twice as fast, while the car drifts around it |
| `PoolClose` | 1.4 | It runs dry |

| Clip | Moments for sounds and effects, in seconds |
|---|---|
| `Idle` | `tok_6` 0.06, `tok_1` 1.46, `tok_2` 2.26, `tok_3` 3.06, `tok_4` 4.46, `tok_5` 5.26 |
| `Flow` | `hush` 0.22, `sigh` 0.50, `open_whirlpool` 0.65, `tok_1` 1.06, `tok_2` 1.51, `tok_3` 1.96, `thumb` 3.40 |
| `Faster` | `tok_3` 0.46, `tok_1` 1.06, `tok_2` 1.56 |
| `Shush` | `shush` 0.36 |
| `Gone` | `gulp` 0.55, `sigh` 0.95 |
| `Revive` | `awake` 0.30 |

- `Flow` has 30 steps a second, the others 15. In Blender they start at frame 1 and play at 30 frames a second.
- Each clip moves the whole tower, Gurgle and Max together. `PoolOpen`, `PoolDrift`, `PoolFast` and `PoolClose` only move the four pool pieces, so they play beside the tower's clips.
- `Surfer_Drift` is 96 frames, a loop. `Surfer_DriftDown` is 48 frames, once.
- `moves.json`: place (`loc`), turn (`rot`, x y z w) and `size` of each part inside its parent, in Blender's axes. One value means it doesn't change.
- **If code turns Gurgle's lid,** let the cord follow: point the Z of `GF_Cord` at the headphones and set its Z size to distance ÷ `length`. Both ends are under `cord` in `parts.json`.

![Faster: he has to see this](renders/peek.jpg)

## Collision

Use only the shapes with `_Col_` in their name. All of them are convex. The signs at the front and the candles have none, so cars and surfers can go through.

## Distance

![Full, LOD1 and LOD2](renders/distance.jpg)

| Version | Tower | Whirlpool | Ring and slices | Good from |
|---|---:|---:|---:|---:|
| full | 145,604 | 17,992 | 1,660 | 0 m |
| LOD1 | 61,057 | 7,554 | 697 | 45 m |
| LOD2 | 24,639 | 2,461 | 400 | 110 m |

The lighter versions are in the same .blend, with `_LOD1` and `_LOD2` behind the names. With fifty surfers in the water, use the lighter rings and slices from about 25 m. The distances are a starting point.

## Checked

- `verify.py` opens the .blend and all GLBs again. Parts, pivots, parents, triangles, pictures and every step of every clip match the tables, and the collision shapes are closed.
- `check.py` tests both of them, the spa and the cord against each other in every clip. What is left is small: Max's finger and cuff touch his lips, which is the idea. His left sleeve brushes the console. In `KnockedOut` Gurgle's left arm brushes his headphones and Max's right arm the cord.
- **Not tested in Unreal.** The pictures are from Blender.

## Weak spots

- From the front the crown hides a part of HIS MAJESTY.
- Steam and falling water are solid shapes, made to be replaced.
- The surfers' brows can't move, so some look a bit strict about relaxing.
- How fast they drift inwards and how many fit is not decided. I drew 18.

## Rebuild

From `source`, with Python 3.13 and `pip install bpy==5.3.1 pillow numpy`:

```sh
python ../../../speaker-tower/source/paint.py      # Max's pictures, they aren't in Git
python paint.py                         # the spa's own
python surfers.py                       # the two surfer clips
python save.py && python export.py      # the tower
python verify.py blend                  # also tower, road, lod1, lod2, collision
python check.py
python shots.py coast && python shots.py studio && python icon.py && python pictures.py
```

`spa.py` is everything new, `robe.py` dresses Max, `clips.py` has the clips, and `towers.py` borrows both characters from their own scripts without changing them.
