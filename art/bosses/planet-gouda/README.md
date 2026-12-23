# Wipeout Buggy · Planet Gouda, the planet mouse

The last boss of the moon. She has eaten so much moon cheese that she's now a planet herself, with her own ring. Her feet don't reach the ground anymore. They run anyway.

![Planet Gouda with her ring next to the buggy, a surfer, King Kelvin and Tiny](renders/lineup.jpg)

| | Planet Gouda | The things in her ring |
|---|---|---|
| File | `planet-gouda.blend` | `gouda-props.blend` |
| Size | The ball is 14 m, 17 m high with ears. With arms and tail 19 × 19 m | 2.5 to 3.9 m each, the crumbs are a 5 m strip |
| Triangles near | 46,162 / 46,954 / 48,337 / 18,081 in steps 0 / 1 / 2 / 3 | 760 to 895 each |
| From 35 m (LOD1) | 17,693 / 17,943 / 18,445 / 7,636 | |
| From 80 m (LOD2) | 5,040 / 5,048 / 5,136 / 2,715 | |
| Skeleton | `PG_Rig`, 44 bones, at most 3 per vertex | none |
| Pictures | One material. Color, roughness/metal and normal map, 2048 each | One material. Color and roughness/metal, 1024 each |

One unit is one metre, Z is up and **forward is −Y**. Her origin is on the ground in the middle, each ring piece has its origin in its own middle. In a GLB, up is +Y and forward is +Z. Pictures are packed. The GLB isn't in Git, `assemble.py glb` makes it.

## Damage steps

A mesh belongs to a step when that digit is in its `S` code: `PG_S012_Body_LOD0` shows in steps 0, 1 and 2. Show one step and one distance at a time.

![All four steps](renders/damage.jpg)

| Step | What you see | Meshes |
|---|---|---|
| 0 Healthy | Bitten cheese wheel, whole suit | `S012_Body`, `S01_Suit`, `S0_Things` |
| 1 Below 66% | Plaster on one ear, badge hangs down, bent whiskers, bandage on the tail, half the cheese is gone | `S012_Body`, `S01_Suit`, `S12_Plasters`, `S1_Things` |
| 2 Below 33% | Suit on one shoulder only, a tooth is gone, holes like cheese in her fur, only the rind is left | `S012_Body`, `S12_Plasters`, `S2_Holes` |
| 3 Beaten | A normal mouse, 1.5 m tall and 2 m with ears, in a very big suit | `S3_Tiny` |

**Hot pink is only on her belly**, the weak spot. The cheese wheel covers a part of it. In `Belly_Loop` it's free.

![Her belly, the weak spot](renders/belly.jpg)

## Clips, 30 fps

Frames count from 1. Loops end on a copy of their first frame. Everything plays in place. `Flat`, `Air`, `Float` and `Wipeout` need the game to move her.

![The main moves](renders/moves.jpg)

| Clip | Frames | What happens |
|---|---:|---|
| `Bounce_Walk` | 40, loop | One soft bounce, 3.7 m. Squashed on frame 1, 1.4 m up on frame 20. Her feet run ten steps |
| `Entrance` | 120 | Rises 18 m out of the ground like a new moon, ears folded. Eyes open on 67, ears pop up from 73, **burp on 99** |
| `Inhale_In`, `Inhale_Loop` | 36, 20 loop | Leans back, then the mouth opens and ears, whiskers and helmet are pulled forward |
| `Swallow` | 20 | Mouth shut on 4. Starts and ends on `Inhale_Loop` |
| `Burp` | 66 | Follows `Inhale_Loop`. Full cheeks and one big finger up from 8, it wags. **Blast on 35**, then she's a little sorry |
| `Flat` | 40 | Pancake, **leaves the ground on 40**. The next clip is `Air` |
| `Air` | 30, loop | Arms up, cheese in one paw, very happy |
| `Land` | 36 | **Touches the ground on 2**, wobbles like jelly |
| `Belly_In`, `Belly_Loop`, `Belly_Out` | 20, 60 loop, 24 | Puts the cheese down, sits back, holds her belly and hiccups on 15 and 44 |
| `Float` | 90, loop | On her back without gravity. One foot looks for the ground, the cheese floats away |
| `Attack` | 60 | Licks the tank first, then bites. **Hit on 38**, her nose is 10 m in front of her origin then |
| `Stunned` | 60, loop | Small moons circle her head. They're hidden in every other clip |
| `Wipeout` | 150 | **Hiccup on 20**, swells up until 60 and holds one finger up from 42, **leaves on 64** and gets smaller until nothing is left |
| `Tiny_Land`, `Tiny_Loop` | 60, 60 loop | Step 3. The suit lands on 14, boots, helmet and pack follow, she peeks out and nibbles a crumb |

`Inhale_In`, `Inhale_Loop`, `Swallow` and `Burp` meet in the same pose, so they fit in any order. So do `Flat`, `Air` and `Land`, and the three belly clips.

![The end](renders/ending.jpg)

**At the merged towers.** Same names and lengths as in [big-enemy-moves](../../big-enemy-moves/README.md). All start and end on frame 1 of `Bounce_Walk`.

| Clip | Frames | What happens |
|---|---:|---|
| `Souvenir` | 121, loop | The small globe is behind her teeth and she can't stop looking at it |
| `Wash` | 65, loop | Turns once around herself like an orange. Eyes shut, paws up |
| `Refuse` | 90 | The only one who doesn't refuse. Throws the ice cream in on 22, brain freeze from 43 to 69 |
| `Wrestled` | 150 | The Big Hunk pushes and disappears in her belly. She pats his head. Holds on 18–108, and these two frames are the same, so the part can repeat. **Pushed away on 116** |

## Points for the game

Four empties, each on a bone. Places are in metres in the rest pose.

| Point | Bone | Place (x, y, z) | |
|---|---|---|---|
| `Point_Hat` | `crown` | 0, −0.6, 14.0 | Between the ears, in front of the flag |
| `Point_Foam` | `crown` | 0, 0, 14.0 | |
| `Point_Globe` | `jaw` | 0, −6.0, 5.75 | `SurferGlobe` fits at scale 0.55 |
| `Point_Shirt` | `belly` | 0, −7.05, 4.9 | |

For `moves.json` in big-enemy-moves: she stands `8.5` m from the Big Hunk, and her globe is `{"bone": "jaw", "at": [0, -6.0, 5.75], "turn": [0, 0, 0], "scale": 0.55}`. Tried with the Big Hunk's finished `Wrestle` and the real globe.

## Bones

Every bone points to +Y in the rest pose, so its axes are the model's axes.

| Bones | Pivot | |
|---|---|---|
| `root`, `body` | Ground, middle of the ball | The game moves the origin. `body` bounces and leans |
| `squash` | Middle of the ball | **Carries only the ball and the suit, and is scaled unevenly.** Head, ears, arms and legs hang on `body` and are moved along with it, so they never get squashed. Keep scale keys when importing |
| `belly` | Belly | Breathes, hiccups, swells |
| `head`, `jaw`, `tongue`, `nose`, `cheek`, `eye`, `lid`, `brow`, `whiskers` | Face | `.L` and `.R` for the last five |
| `ear_1`, `ear_2`, `arm_1`, `arm_2`, `paw`, `leg`, `foot` | Joints | `.L` is her left, +X |
| `finger.R` | Right paw | One moment, please. A big finger of its own above a closed fist, only out in `Entrance`, `Burp` and `Wipeout`. **Everywhere else it's scaled to 0.001,** so keep scale keys when importing |
| `helmet`, `badge`, `pack`, `crown`, `cheese`, `moons` | Things on her | `crown` has the flag. Scale any of them to 0.001 to hide it |
| `tail_1` to `tail_5` | Tail | |

## Her ring

![The ten ring pieces](renders/props.jpg)

`Gouda_Ring_Cheese_A`, `_Cheese_B`, `_Cheese_C`, `_DeckChair`, `_ParkingMeter`, `_Surfer`, `_PedalBoat`, `_Popcorn`, `_Satellite`, `_Goldfish`. No bones, they aren't part of her skeleton. King Kelvin is the eleventh, with his own model, step 3 and clip `Float`. In the pictures he's at scale 0.6.

**One thing more than asked: `Gouda_Ring_Crumbs`,** a strip of loose crumbs along its X axis. 17 of them around the circle turn ten loose things into a ring that you see from far away. The strip is straight, so take away one or two when a piece breaks.

![Her ring, one finger up](renders/ring.jpg)

In the pictures the ring has a radius of 12.5 m around the middle of the ball, is tilted by 25° and its low side is in front. **Turned like that it stays under her face.** With the low side at the back it goes right through her eyes.

## More pictures

| | |
|---|---|
| ![Seen from the car while she breathes in](renders/car.jpg) | ![Her face](renders/face.jpg) |
| ![Her back with the hungry gauge](renders/back.jpg) | ![The small mouse at the end](renders/tiny.jpg) |

## What the game has to do

- Show the step and the distance, place and tumble the ring, move her for the hop, the float and the last flight.
- Switch to step 3 and start `Tiny_Land` where she falls. `Wipeout` ends at scale 0.4%.
- Dust, the burp, the shadow for the landing, crumbs that fly into her mouth, snow in her mouth and the foam aren't in the model.

**For the F1 menu:** a button for each clip, damage step 0 to 3, distance 0 to 2, number of ring pieces, tilt and direction of the ring, crumbs on and off, and how much she squashes (scale of `squash` against 1).

## What isn't perfect

- **Not tried in Unreal.** Only in Blender and through a GLB. Uneven scale on `squash` and `belly` is the first thing to check there.
- **Steps 0 to 2 are 1,200 to 3,300 triangles over the 45,000,** step 2 the most, because the cheese holes are real holes.
- **In `Float`** the tail hangs up to 5.6 m under her origin, and in `Air` 2.7 m. Give her that much room.
- **Soft things go through each other** a bit: fur through the zip, the wheel into the belly while she's flat.
- **The ring surfer is a simple one**, not one of the game's surfers. He's only a few hundred triangles.
- **LOD1 and LOD2 lose their small tufts and crumbs**, so a hard switch can be seen up close.

## Making it again

Python with `bpy` 5.x, NumPy and Pillow. Runs on the processor, no graphics card needed. Run everything in `source`:

```
python paint.py                                  signs and fur
python assemble.py model                         sculpts and lays out the picture, about 70 s
python assemble.py bake color|orm|normal         1 to 2 minutes each
python assemble.py rig                           steps, distances, skeleton, clips -> planet-gouda.blend
python assemble.py glb                           -> work/planet-gouda.glb
python check.py                                  compares both files, checks loops and weights
python ground.py                                 what sticks in the ground, clip by clip
python props.py                                  -> gouda-props.blend
python shots.py lineup 100 28                    the pictures
```

`look.py`, `stills.py` and `sheets.py` are for looking while you work. Sculpting and paint come from [../source](../source), poses from [more-enemies](../../more-enemies/source).

## Decided by agents

The idea, sizes, colors and clips come from the brief for Planet Gouda. These are our own: the flag MINE, ALL OF IT, the backpack with the gauge that's always hungry, the label MOON, OLD, 4.5 BILLION YEARS, stripes like a planet in her fur, the signs on the ring pieces, the strip of crumbs and the finger before the last burp.
