# Wipeout Buggy · Excess Baggage

The last boss of the airport: a suitcase that nobody ever picked up. Inside it is an angrier one, and inside that an even angrier one. The design is in [docs/new-bosses/excess-baggage.md](../../../docs/new-bosses/excess-baggage.md).

![The three cases between the buggy, a surfer and Tiny](renders/size.jpg)

| | The boss | Its loose pieces |
|---|---|---|
| File | `excess-baggage.blend` | `baggage-props.blend` |
| Skeleton | `EB_Rig`, 45 bones for all three cases | `Granny_Rig`, 15 bones. The other pieces have none |
| Material | `excess-baggage \| atlas` | `baggage-props \| atlas` |
| Pictures: colour, roughness/metal, normal | 2048 each | 1024 each |
| Clips | 30 | 3 |

At most 3 bones pull on a point. One unit is one metre, Z is up, **forward is −Y**, and the origin is on the ground in the middle. Pictures are packed in the files. There are no GLBs in git: `check.py` makes both, reads them back and compares them.

| Case | Body, W × D × H | With arms, tag and handle | Triangles near / from 35 m / from 80 m |
|---|---|---|---|
| Big | 9.5 × 5 × 12 m | 14.8 × 7.9 × 15 m | 45,000 / 18,000 / 5,500 |
| Middle | 6 × 3.4 × 7.5 m | 7 × 5 × 10.3 m | 38,000 / 15,000 / 4,800 |
| Small | 2.6 × 1.6 × 2.4 m | 2.9 × 2.6 × 2.8 m | 24,000 / 10,000 / 3,200 |

![Near, from 35 m and from 80 m](renders/lods.jpg)

Plasters add up to 3,400 triangles, the case it throws 620 and the socks 900.

![Its face](renders/face.jpg)

![From the car](renders/from-the-car.jpg)

## Damage steps

![The middle one](renders/middle.jpg)

![The small one](renders/small.jpg)

![All steps, with and without plasters](renders/damage.jpg)

A mesh belongs to a step when that digit is in its `S` code, like the other bosses. Every mesh comes three times: `LOD0`, `LOD1` and `LOD2`.

| Mesh | Steps | What it is |
|---|---|---|
| `EB_S0_Big` | 0 | The big case |
| `EB_S1_Middle` | 1 | The middle one |
| `EB_S23_Small` | 2, 3 | The small one |
| `EB_S3_Ending` | 3 | Its tongue and the family photo in its lid |
| `EB_S01_Cargo` | 0, 1 | The little case that climbs out in `Check_In`. Too small to see the rest of the time |
| `EB_S0_Socks` | 0 | Four pairs of socks for `Timber`. Too small to see the rest of the time |
| `EB_D1_S0_Big`, `EB_D1_S1_Middle`, `EB_D1_S2_Small` | 0, 1, 2 | Plasters, tape and stuffing. **Show them once that case has lost half its health** |

## Clips, 30 fps

Frame numbers count from 1. A clip of 48 frames has keys on 1 to 49, and loops end on a copy of their first frame. All clips play in place. The big one's clips start and end on the first frame of `Walk`, the middle one's on `Mid_Roll`, the small one's on `Small_Run`.

![The main moves](renders/moves.jpg)

| Clip | Frames | What happens |
|---|---:|---|
| `Entrance` | 110 | Falls from 15 m, lies there, opens one eye, looks left and right, stands up |
| `Walk` | 48, loop | Corner by corner, like a wardrobe two people are moving. 3.6 m per loop |
| `Belt` | 48, loop | Stands still, arms at its sides, blinks once |
| `Check_In` | 72 | A little case climbs out of the lid. **It flies on frame 42** |
| `Timber` | 60 | Tips over, trembling. **Hit on frame 44.** The hatch in its back pops open from frame 48 |
| `Timber_Loop`, `Timber_Up` | 45 loop, 45 | Face down, socks everywhere, then up again |
| `Attack` | 60 | Both buckles. **Hit on frame 36** |
| `Stunned` | 60, loop | Spirals in its eyes, lid ajar |
| `Burst_1` | 60 | Swells and bursts. **Switch to step 1 on frame 24**, the middle one lands on frame 49 |
| `Mid_Roll` | 24, loop | Four wheels, four directions |
| `Mid_Check_In` | 50 | **The case flies on frame 34** |
| `Mid_Laundry` | 54 | Spins once. **The socks leave on frame 28** |
| `Mid_Attack` | 48 | Whips with its handle. **Hit on frame 28** |
| `Mid_Stunned` | 60, loop | Dizzy |
| `Burst_2` | 60 | **Switch to step 2 on frame 24**, the small one lands on frame 49 |
| `Small_Run` | 14, loop | A chihuahua at full speed |
| `Small_Bite` | 30 | **Hit on frame 19** |
| `Small_Hang` | 20, loop | Hangs on by its teeth and shakes |
| `Small_Attack` | 24 | **Hit on frame 14** |
| `Small_Stunned` | 60, loop | Dizzy |
| `Wipeout` | 170 | Gives up. **Switch to step 3 on frame 30.** The lid flips open, it sees the old lady on frame 80 and trots off to its left from frame 126 |

![Souvenir, Wash, Refuse and Wrestled](renders/towers.jpg)

**At the towers**, each for the big one and with `Mid_` in front for the middle one:

| Clip | Frames | What happens |
|---|---:|---|
| `Souvenir` | 120, loop | Puts the globe into its lid, closes it, looks innocent |
| `Wash` | 64, loop | Lid open, does its laundry |
| `Refuse` | 89 | Turns its tag around: NO LIQUIDS. The middle one shakes its head |
| `Wrestled` | 150 | Makes itself heavy. **Frames 18 to 108 can repeat**, on frame 116 the lifeguard is pushed away. Distance 6.5 m |

The brief counts `Souvenir`, `Wash` and `Refuse` with their last frame, so there they are 121, 65 and 90.

## Places for things

The towers' things hang on empties. Positions are at rest, in metres.

| Empty | Bone | Position |
|---|---|---|
| `Point_Hat` | `big_lid` | −2.9, 0.7, 12.7 |
| `Point_Foam` | `big_lid` | 0, 0.9, 12.6 |
| `Point_Globe` | `big_arm3_L` | 6.0, −1.7, 1.5 |
| `Point_Shirt` | `big_body` | 0, −2.9, 3.2 |
| `Mid_Point_Hat` | `mid_lid` | −1.4, 0.4, 8.0 |
| `Mid_Point_Foam` | `mid_lid` | 0.1, 0.2, 7.9 |
| `Mid_Point_Globe` | `mid_body` | 0, 0.5, 6.5 |
| `Mid_Point_Shirt` | `mid_body` | 0, −2.0, 2.4 |

## The weak spot

![Lid open while it throws, hatch open while it lies there](renders/weak-spots.jpg)

Everything hot pink can be hurt more: the lining under the lid while it's open, and the hatch in the back during `Timber_Loop`. The small one is pink all over.

- **Lid of the big one:** open from frame 10 to 52 of `Check_In`, about 11 m up.
- **Hatch:** 5.5 × 5.5 m. While it lies there, the opening faces up, about 5 m above the ground.
- **Lid of the middle one:** open from frame 10 to 42 of `Mid_Check_In` and from frame 26 to 45 of `Mid_Laundry`.

## The loose pieces

![Tower case, flying case, socks, both empty shells and the old lady](renders/pieces.jpg)

Each is one object with this name, forward −Y. They replace the brief's `packed-tower` and its clips, because the game stretches and pops the case by itself.

| Object | Size, W × D × H | Triangles | Origin |
|---|---|---:|---|
| `Baggage_Case` | 4.6 × 4.8 × 5 m | 2,348 | On the ground, in the middle |
| `Baggage_Flying` | 1.6 × 1.1 × 1.7 m | 1,340 | In its middle |
| `Baggage_Sock` | 0.6 × 0.5 × 0.5 m | 236 | In its middle |
| `Baggage_Shell_Big` | 9.5 × 10.8 × 2.8 m | 1,820 | On the ground, in the middle |
| `Baggage_Shell_Middle` | 6.2 × 7.6 × 2.0 m | 1,820 | On the ground, in the middle |
| `Granny`, `Granny_Leash` | 1.7 m tall | 7,414 and 216 | On the ground, in the middle |

**The shells are ramps.** They're flat at the front (−Y) and rise to 2.5 and 1.7 m at the back, over 9.5 and 6.4 m. That's 15 degrees. The buckles and the crossed-out eyes stick out by up to 15 cm, so use a plain wedge as collision.

**The old lady** has three clips: `Granny_Fetch` (170), `Granny_Walk` (14, loop, 1 m per loop) and `Granny_Wave` (60, loop). `Granny_Fetch` runs next to `Wipeout`, frame by frame, from the same spot and with the same direction. She comes from its left, waves on frame 105, clips the leash on on frame 122 and leads it away. Both walk inside their clips, she ends 5.3 m to the side.

![There you are!](renders/ending.jpg)

![The photo in its lid](renders/photo.jpg)

## Made with

Blender 5.3 as a Python module, NumPy, SciPy and Pillow. No graphics card needed, painting takes about ten minutes on four cores.

```
cd source
python paint.py                                    # stickers, tags and patterns, into maps/
python assemble.py model                           # builds all three cases and lays out the texture
python assemble.py bake color                      # then the same with orm and normal
python assemble.py rig                             # lighter versions, skeleton, clips: excess-baggage.blend
python assemble.py props                           # the same for the loose pieces
python assemble.py bakeprops color                 # then the same with orm and normal
python assemble.py rigprops
python check.py                                    # export, read back, compare
python shots.py size 100 48                        # one of the pictures, see scenes.py
```

`clips.py` has every move as short lists of poses, and `sheet.py` draws a contact sheet of a clip in seconds.

## What's weak

- Nobody has seen it in Unreal yet.
- The three cases share one 2048 texture, so the big one gets about 31 pixels per metre. From the car that's fine. With the camera right in front of its face, the leather looks soft.
- The arms are straps on three bones, so they bend at two places instead of curling.
- While it lies on its face, its tag and brows sink up to 0.7 m into the ground. Nobody can see them there, but flat glass or water would show it. In `Entrance` its hinges do the same, up to 1 m.
- `Mid_Laundry` dips one wheel 0.4 m into the ground for a moment while it spins.
- The loose pieces have more triangles than the few hundred that were asked for, because lighter versions smeared their paint. Only a handful are on screen at a time.
