# Flume of Doom

> "That was a six. Next!"

The whirlpool tower and the ramp tower, linked: a water slide 25 m high. Kicker yanks the chain, Gurgle opens wide, and eight surfers at a time go up his tongue, out at his back, once round the tower and out of her megaphone. She gives them a six.

![Flume of Doom on the coast map, next to the lighthouse](renders/ride.jpg)

**The new jokes, only when they stand together:**

- **"You must be THIS TALL to ride."** The mast in the middle is a ruler, 25 m long. Surfers reach the first tick, and a small sign says so: YOU. Gurgle lent his glove to point at the 25.
- **His tongue is the way in,** with golden posts and velvet ropes, because he is posh. The sign beside it: KEEP ARMS AND LEGS INSIDE THE TOILET AT ALL TIMES.
- **She holds his flush lever on a rope.** Every now and then he looks across to see what she is up to.
- She and her kid are dressed for the pool: armbands, and a snorkel that is much too long.

![From above](renders/riders.jpg)

## Files

| File | What it is |
|---|---|
| `flume-of-doom.blend` | The tower, two lighter versions, collision shapes and 13 clips. To watch a clip, run the text `play_clip.py` inside it |
| `surfer-flume.blend` | Two clips for the surfers, on their usual 20-bone skeleton |
| `parts.json` | For each part its parent, place, pivot, triangles, and when it is hidden. Also collision, ride times and the rope |
| `moves.json` | All clips for the game |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `python source/export.py` writes them: the tower with its clips, `-lod1`, `-lod2` and `-collision`. `python source/surfers.py` writes `surfer-flume.glb`.

## Ground and size

**What I assumed:** a merged tower stands on the 28 × 10 m foundation of two linked squares. On the coast map their middles are 18 m apart, and the origin goes on the marker `TowerGroup_NN` in the middle. **Gurgle stands at X -9, Kicker at X +9,** exactly on their squares. Both look to -Y, so turn -Y to the road.

| | |
|---|---|
| Lip of the slide | 25.0 m above the ground |
| Whole tower | 33.9 m wide, 17.9 m deep, 30.2 m to the top of the megaphone |
| Below 3 m | X -15.0 to 16.9, Y -8.3 to 7.3. The tongue, the queue, the ramp and her tail reach past the foundation, like the ramp and tail do on her own tower |
| Under the ground | The posts go 1.4 m deep, which hides small slopes |
| Her ramp | Still works. The slide passes behind it, at least 11 m up, so a car in the air has room |
| The trough | 3.2 m wide inside. The buggy (2.5 m) would fit, but **nothing is built for that:** it is only an idea so far |

- **Three linked towers:** only pairs were looked at. In a triangle, the slide's back posts and the third tower would need a look.
- There is one look, whichever paths the two towers had before.

## Parts

![Front](renders/front.jpg)

`GU_` is Gurgle and `KK_` is Kicker. **Names, pivots, UVs and materials are the same as on their own towers.** `FD_` is new.

| Part | What it is | Moves |
|---|---|---|
| `FD_Base` | Root of everything | - |
| `FD_Slide`, `FD_Elbow` | The slide, 80 m long, and the pipe behind Gurgle | - |
| `FD_Megaphone` | The exit. Pivot where it sits on the slide | Swells with every surfer |
| `FD_Tongue` | Pivot at his lip | Trembles while he sucks |
| `FD_Rope` | From her hand to his lever. Pivot in her hand, its own Z runs along it | Follows both ends |
| `FD_Armband_L`, `_R`, `FD_Snorkel` | On her arms and on the kid's head | With them |
| `FD_Posts`, `FD_Ruler`, `FD_Sign`, `FD_Glove`, `FD_Queue` | Everything that stands still | - |
| `FD_FX_Splash`, `FD_FX_TongueWater` | Frozen water. Swap it for real effects if you like | Only in `Ride` |
| `FD_Ride_1` to `_8` | Empty points that travel along the slide. **Hang the surfers here** | Only in `Ride` |
| `FD_Ring_1` to `_8` | Swimming rings, one mesh, already hanging on those points | Only in `Ride` |

- **Hidden except in `Ride`:** the two `FX` parts, the rings, `KK_Card` and `KK_Card_06`. In `Ride` their size goes to almost nothing when they aren't needed.
- **Gone:** the small megaphone in her hand, because the big one is the exit now, and `GU_Tongue`.
- **Changed on the originals:** the two pipes behind Gurgle stand further apart, so the elbow fits between them.
- **Water:** `M_Flume_Water` repeats every 5 m along the slide. Move the picture along V to let it flow. The clips don't do that.

**Materials:** `M_Gurgle_Paint`, `M_Gurgle_Glass`, `M_Kicker_Enamel`, all as before, plus `M_Flume_Paint` (4096 px color, 2048 px roughness/metal) and `M_Flume_Water` (1024 px). Gurgle's two pictures are read from `whirlpool-tower/source`. The others are packed.

## The attack

![He sucks](renders/gurgle-sucks.jpg)

`Ride` is 4.8 s long and the tower attacks every 7 s.

| Second | What happens | Event |
|---:|---|---|
| 0.46 | She yanks the rope | `pull` |
| 0.55 | He sucks. The first surfer gets on the tongue, the next one every 0.16 s | `suck` |
| 2.05 | The first one flies out, 1.5 s later, the same as `HoldSeconds` | `first_out` |
| 2.22 | She holds up the 6 | `show_card` |
| 3.17 | The last one flies out. He dabs his mouth | `last_out` |
| 4.30 | The card is gone | `hide_card` |

**What happens to the surfers**

1. Pick up to eight. Pull each one to the tip of the tongue, at X -9, Y -8.
2. Hang number *n* on `FD_Ride_n` and loop `Surfer_FlumeRide`: sitting in the ring, hands up. The board is hidden.
3. When it is out, let go, loop `Surfer_FlumeOut` (one somersault per loop) and throw it to the front, in the direction `fly_direction` in `parts.json`. In the pictures they leave at 36 m/s. That is my guess for "100 m back", so tune it.
4. The ring stays with the tower.

More than eight? Pull the others along the ground and let the whole crowd wait in the queue, or start over with `Ride` at 0.55.

![Out they go](renders/megaphone.jpg)

## Clips

| Clip | Seconds | What happens |
|---|---:|---|
| `Idle` | 6, loop | Both breathe and look around |
| `Ride` | 4.8 | The attack |
| `Flush` | 1.4 | For his own whirlpools: she pulls, he flushes. Open the whirlpool at 0.45 s |
| `Dab` | 2 | He dabs his mouth |
| `Laugh` | 0.8, loop | His lid claps |
| `Swallow` | 1.1 | Gone at 0.6 s |
| `Burp` | 1.8 | At 0.34 s, then he is terribly sorry |
| `Offended` | 2.4 | He turns away. When he gets hit |
| `Shoot` | 1 | The kid lets go at 0.10 s and has a new coconut at 0.62 s |
| `Kick` | 1.1 | Her left leg hits at 0.34 s |
| `CoverEyes` | 2.4 | After a bad landing. She peeks at 1.55 s |
| `KnockedOut` | 5 | Both faint and stay in the last pose |
| `Revive` | 1.3 | Up again, starts where `KnockedOut` ends |

- `Ride` has 30 steps a second, the others 15. In Blender they start at frame 1 and play at 30 frames a second, so `Ride` is frame 1 to 145.
- `Dab`, `Laugh`, `Swallow`, `Burp` and `Offended` only move Gurgle. `Shoot`, `Kick` and `CoverEyes` only move Kicker. One of each can play at the same time.
- `moves.json`: place (`loc`), turn (`rot`, x y z w) and `size` of each part inside its parent, in Blender's axes. One value means it doesn't change.
- **If code turns a head or an arm,** let the rope follow: put `FD_Rope` in her hand (`rope` in `parts.json`), point its Z at `GU_Chain` and set its Z size to distance ÷ `length`.

## Collision

Use only the shapes with `_Col_` in their name. `KK_Col_Ramp` and `FD_Col_Slide` are meshes, all others are convex.

| Shapes | What for |
|---|---|
| `KK_Col_…` (7) | Kicker's own. **The ramp is what the wheels touch** |
| `FD_Col_Gurgle`, `_Tongue`, `_Elbow`, `_Ruler`, `_Post_1` to `_4` | Everything you can drive into |
| `FD_Col_Slide` | The trough. Leave it out as long as nobody can get up there |

The queue and its signs have none, so cars and surfers can go through.

## Distance

![Full, LOD1 and LOD2](renders/distance.jpg)

| Version | Standing | During the ride, without surfers | Good from |
|---|---:|---:|---:|
| Full | 136,426 | 145,798 | 0 m |
| LOD1 | 57,261 | 61,202 | 45 m |
| LOD2 | 22,126 | 24,732 | 110 m |

Two separate towers at tier 6 have up to 88,000 each. The lighter versions are in the same .blend, with `_LOD1` and `_LOD2` behind the names. The distances are a starting point.

## Checked

- `verify.py` opens the .blend and all GLBs again. Parts, pivots, parents, triangles, pictures and every step of every clip match the tables, and the collision shapes are closed.
- `check.py` tests the new parts against both characters in every clip. His teeth, monocle and napkin touch his tongue, which is meant to be. One thing is left: during `Swallow` the seat dips into the elbow behind him for a moment, where you hardly see it.
- **Not tested:** Unreal, driving over the ramp with the tower around it, and other maps than the coast.

## Rebuild

From `source`, with Python 3.13 and `pip install bpy==5.3.1 pillow numpy`:

```sh
python paint.py && python maps.py       # the pictures. maps.py takes Kicker's out of her own .blend
python surfers.py                       # the two surfer clips
python save.py && python export.py      # the tower
python verify.py blend                  # also tower, lod1, lod2, collision
python check.py
python shots.py coast && python shots.py studio && python icon.py && python pictures.py
```

`path.py` is the way of the slide, `slide.py` the new parts, `towers.py` borrows both characters from their own scripts without changing them, `clips.py` has the clips.
