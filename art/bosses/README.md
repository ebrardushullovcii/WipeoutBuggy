# Wipeout Buggy · The first two bosses

The bosses of the second map, the shark rider and the kite captain, have their own page: [REDWATER.md](REDWATER.md).

**Party Wave**, the surf van, is the boss halfway. **Tiny**, the board giant, is the boss on the last wave.

![Both bosses beside a tower breaker, the buggy, a surfer and the water cannon](renders/lineup.png)

| | Party Wave | Tiny |
|---|---|---|
| Files | `surf-van.blend`, `surf-van.glb` | `board-giant.blend`, `board-giant.glb` |
| Size, W × L × H | 6.7 × 13.0 × 11.8 m. The roof is at 7.7 m | 10.0 × 7.8 × 15.1 m with the board |
| Triangles in steps 0 / 1 / 2 / 3 | 61,400 / 61,130 / 61,342 / 64,888 | 61,622 / 59,860 / 58,438 / 61,834 |
| Skeleton | `SV_Rig`, 30 bones, every part rigid | `BG_Rig`, 37 bones, at most 4 influences per vertex |
| Textures | one 4096 colour, 2048 roughness/metal and 2048 normal map | the same |
| Strong | ram and tusks in front, bolted guards on the sides | everything behind the NOPE board |
| Weak, always hot pink | engine at the back, cabin when the doors are open | sunburned back with the KICK ME note |

One unit is one metre, Z is up and **forward is −Y**. Origins are on the ground, between the axles or the feet. In the GLB, up is +Y and forward is +Z. Textures are packed.

## Damage steps

An object belongs to a step when that digit is in its `S` code, like the water tank. `SV_S012_Core` shows in steps 0, 1 and 2. Show one step at a time.

| Step | Party Wave | Tiny |
|---|---|---|
| 0 Healthy | Angry eyes, full armour | Whole board, two arm floaties |
| 1 Damaged | Annoyed eyes, cracked windscreen, plasters, one board gone | One floatie popped, board cracked and taped, plasters |
| 2 Critical | Worried eyes, dented body, two guards replaced by planks, broken tusk, splinted finger | Board snapped so NOPE reads OPE, both floaties popped, lump, bandage |
| 3 Beaten | Crossed-out eyes, dead engine, soap foam, broken springs | Seaweed, starfish, tongue out, board in two halves |

**Import note.** The GLB holds every step at once, so hide the ones you don't need by name. Import all meshes on the one skeleton.

## Clips, 30 fps

| Party Wave | Frames | What the player sees |
|---|---:|---|
| Entrance | 60 | Lands off a ramp, bounces, shaka hand goes wild. Play it with the horns |
| Drive | 24, loop | One wheel turn per loop, 8.9 m. That is 11 m/s at normal speed |
| Doors_Open, Doors_Drop_Loop, Doors_Close | 30, 48 loop, 24 | Kneels, hatches lift, ramps drop. Surfers can leave from frame 28 |
| Ram | 60 | **Warning, frames 1–34:** hand closes into a fist, brows drop, ram pulls back. **Hit, frame 38.** |
| Breakdown | 90 | Ram drops, wheels splay, doors flop. Switch to step 3 at frame 30 |

| Tiny | Frames | What the player sees |
|---|---:|---|
| Entrance | 90 | Plants the board, roars, shakes his fist |
| Walk | 48, loop | 4.8 m per loop. That is 3 m/s. Match it so his feet don't slide |
| Block, Block_Loop | 72, 48 loop | Crouches behind the board with only his eyes over it. The clips include hits |
| Smash | 90 | **Warning, frames 1–40:** board goes overhead. **Hit, frame 47**, up to 13.7 m in front of him |
| Stunned | 60, loop | Spiral eyes, board hanging aside, front and back open |
| Wipeout | 120 | Slips, surfs his own board, belly-flops at frame 46. Switch to step 3 at frame 1. The gull lands on his back |

All clips play in place. Tiny moves forward about 6 m inside Wipeout.

## Moving parts

| Party Wave bone | Pivot | Motion |
|---|---|---|
| `wheel_*`, `steer_FL`, `steer_FR` | axle centres | X rolls, Z steers |
| `ram` | between the pistons | slides on Y, 1 m back to 1.2 m out |
| `ramp_L/R`, `hatch_L/R` | hinges | Y, 121° down and 104° up |
| `brow_L/R` | above each window | Y, for mood |
| `shaka`, `thumb`, `pinky` | spring base, finger roots | wobble, and a fist before ramming |
| `fan_L/R`, `sign`, `stack_*`, `board_*` | their own mounts | spin, rattle, fall off |

Bone axes match the world axes at rest. Each part's origin is also at its pivot.

Tiny has a normal body skeleton plus `jaw`, `eye`, `lid`, `brow`, `fingers`, `thumb`, `dizzy` for the spiral eyes, `gull` with wings, `board` and `board_top` for the piece that snaps off. The board follows the root, not a hand, so the game can drop or throw it.

## Do they fit the map?

Measured against the real map geometry, moving along all four roads in 1 m steps with every vertex of the Drive and Walk clips.

| Road | Party Wave, nearest solid thing | Tiny, nearest solid thing |
|---|---:|---:|
| 1 Shipwreck, with the bridge | 0.2 m on the crowd's path, 0.4 m on a straighter line | 0.7 m on the crowd's path, 0.9 m on a straighter line |
| 2 Beacon | 3.3 m | 3.9 m |
| 3 Orchard | 3.5 m | 4.0 m |
| 4 High Tide | 3.3 m | 3.9 m |

The bridge posts leave 8.75 m and are about 1.5 m high, so only the van's lower half and Tiny's legs have to fit between them. Give the van its own path that is lined up with the bridge before x = −14.

Things to handle in the game:

- **Bunting over road 1** hangs at about 5.8 m, lower than both bosses. Let it snap as they pass.
- **Palm crowns** brush them in a few places on roads 1, 2 and 4. Bend them, or move those palms.
- **A dip on road 1**, 230 m from the landing at about (50, −10), is steeper than the van's long nose allows. The ram would dig in 0.4 m. Raise the `ram` bone by up to 0.5 m there, or trace the ground under it. The other roads clear it.
- **Doors** need 11.2 m, so never open them on the bridge.
- **Smash** reaches 13.7 m ahead and 17.6 m up. The nearest tower squares are 14 to 15 m from the middle of a road, so the near side of a tower is within reach from the lane.

## In Unreal

- Simple collision: two boxes and a ram box for the van. Capsules for Tiny plus a box on `board`, which should be the only part that stops shots.
- Give foam, plasters, seaweed and the gull no collision.
- Water, foam rings, dust and stars in the pictures are staging, not part of the files.
- Both GLBs were loaded back into Blender. Triangles match and every clip plays the same as in the source file. Unreal itself is not tested yet.

## Rebuild

`python source/decals.py` paints the flat artwork. Then, with Blender 5.3:

```sh
blender -b -P source/assemble.py -- van bake     # about 7 minutes on an RTX 4060
blender -b -P source/assemble.py -- van rig      # clips, .blend and .glb
blender -b -P source/shots.py -- lineup 100 96 renders
```

Use `giant` for Tiny. The van is drawn 6% larger and scaled in the rig step.

Checks: `check.py` compares the .blend and .glb, `orient.py` looks for inside-out parts, and `extract.py`, `hull.py`, `fit.py` and `bridge.py` do the road test.

`damage` is rendered in two halves, `van` and `giant`, then joined with `python source/stack.py renders`.

Other pictures are `van`, `giant`, `damage` and `wipeout`. The eyes follow the original surfers and the damage codes follow the water tank. The shots read the sibling folders and never change them.
