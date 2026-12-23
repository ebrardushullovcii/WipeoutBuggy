# Bad Hair Day · Gusto and Livewire merged

> He has one setting: maximum. Everybody within reach gets charged up until they stick together and zap each other.

[Gusto](../../giant-fan) is now a giant hair dryer, the HOT AIR TURBO 9000. [Livewire](../../lightning-tower) sits in his barber chair, in a striped cape and rubber gloves, and finally has hair. It's 15 huge tufts, and they stand on end. He is plugged into Livewire's ear: it powers him, and his wind charges it.

![The surfers stick together](renders/stuck-together.jpg)

| The boom | He dries, Livewire enjoys it |
|---|---|
| ![The boom](renders/boom-on-the-coast.jpg) | ![On the coast](renders/on-the-coast.jpg) |

Same place, camera and light: the two finished towers, and what they turn into.

![Gusto and Livewire, and Bad Hair Day](renders/compare-with-gusto-and-livewire.jpg)

| Gusto | Livewire | Knocked out |
|---|---|---|
| ![Gusto](renders/gusto.jpg) | ![Livewire](renders/livewire.jpg) | ![Knocked out](renders/knocked-out.jpg) |
| **He laughs at the road** | **Hair on end** | **The sign** |
| ![Gusto from the front](renders/gusto-front.jpg) | ![Hair](renders/hair.jpg) | ![Sign](renders/sign.jpg) |

More pictures: [whole tower](renders/tower.jpg), [the boom up close](renders/boom.jpg), [back](renders/back.jpg), [its face](renders/face.jpg), [chair](renders/chair.jpg), [his foot and the ground](renders/ground.jpg), [back of the sign](renders/sign-back.jpg). The sticker is [`icon.png`](icon.png).

## Files

| File | What it holds |
|---|---|
| `bad-hair-day.blend` | Skeleton `BadHairDay` with 82 bones, three meshes, two lighter versions of each and ten collision shapes |
| `surfer-charged.blend` | Two clips for the crowd, hair on end for each of the six looks, and the sparks. Kip is only there to show it, so don't use his mesh |
| `clump.json` | Where five surfers go when they stick together back to back |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files in a few seconds, so those aren't in Git.

| Mesh | Full | LOD1 | LOD2 |
|---|---:|---:|---:|
| `BadHairDay_Mesh` | 158,218 | 66,235 | 24,127 |
| `BadHairDay_Wind`, the see-through hot air | 1,480 | 592 | 184 |
| `BadHairDay_Bolts`, the lightning | 3,556 | 1,422 | 402 |
| `SurferFrizz_*`, the hair of one surfer | 792–840 | – | – |
| `SurferZap_A` and `SurferZap_B` | 468 each | – | – |

That's for two towers at once. The two fully upgraded towers have almost 90,000 triangles each. The lighter versions are called `_LOD1` and `_LOD2` and use the same skeleton.

`BadHairDay_Mesh` is 36.6 × 16.4 × 29.2 m at rest, with the lowest 0.6 m in the ground. In the attack the hair reaches 32.8 m.

## Where it stands

- **On a pair of linked squares.** They are 18 m apart, middle to middle. Gusto stands on the square at x −9, the chair on the one at x +9, and the sign hangs between two barber poles over the way through.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker. If the road is on the marker's +Y side, turn it another 180°.
- **The buggy can drive through** between the poles: at least 5.27 m high in every clip and about 6.3 m wide. The monster truck with its tallest weapons needs 4.05 m.
- **The hair needs air.** At rest it reaches up to 20.9 m from the middle to the side, and up to 23.3 m in the attack, all high up. In a group of three or four, a tall tower on the next square could touch it.

## Collision

Use only the ten convex shapes `BadHairDay_Col_*`: `Foot`, `Handle`, `Dryer`, `Pole_L`, `Pole_R`, `Sign`, `Chair`, `Cape`, `Head` and `Bottles`. `Dryer` has the pose of the idle and doesn't follow when he turns. Hair, cable, wind, price board, poster and comb jar don't collide.

## Clips

All clips run at 30 frames a second and stay in place. `BadHairDay_Attack` and `BadHairDay_KnockedOut` start in the first pose of `BadHairDay_Idle`.

| Clip | Frames | What happens |
|---|---:|---|
| `BadHairDay_Idle` | 1–121, loops | He dries, Livewire enjoys it |
| `BadHairDay_Attack` | 1–151, once | See below. Ends in the first pose of the idle |
| `BadHairDay_KnockedOut` | 1–61, once | The power is gone and the hair hangs limp over its face. Hold the last frame. Play it backwards to get up |

| Frame of the attack | Seconds | What happens |
|---:|---:|---|
| 6–10 | 0.17 | His switch slides from COOL to OOPS |
| 10–38 | 0.30 | Full wind, the hair lies flat |
| 38 | 1.23 | The hair pulls together |
| **41** | **1.33** | **Boom. Bolts, damage and the second of `HoldSeconds` start here** |
| 52–100 | 1.70 | He swings to the road and laughs, Livewire laughs too, all its hair on end |
| 56 | 1.83 | The bolts are gone |
| 104–112 | 3.43 | The switch slides back |
| 118–130 | 3.90 | The normal wind is back |

**For code instead of keys:** `gusto_yaw` and `gusto_head` turn the dryer, `gusto_face` his eyes, `gusto_rotor` the fan inside, `gusto_switch` the switch and `live_head` Livewire's head. Each of the 15 tufts has three bones, from `hair_0_1` at the head to `hair_0_3` at the tip.

Wind and bolts are their own meshes. The clips scale them away when they aren't needed, so hide `BadHairDay_Wind` and `BadHairDay_Bolts` if no clip is playing.

## What the surfers do

![Charged](renders/surfer.jpg)

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_Charged` | 1–15, once | Starts on the first frame of `Run`. The toes leave the ground and the surfboard shrinks away |
| `Surfer_Cling` | 1–25, loops | Stiff like a starfish, zapped at frames 1, 9 and 17. Starts where `Surfer_Charged` ends |

What the game has to do, because the clips only move one surfer:

1. At the boom, group the surfers in reach into clumps of up to five, start `Surfer_Charged` on each and pull them to the middle of their clump. `clump.json` has a place and a turn for each of the five.
2. When they arrive, play `Surfer_Cling` at the same time for the whole clump, so they all get zapped together. Keep the surfboard hidden.
3. Put on the right hair: `SurferFrizz_kip`, `_june`, `_finn`, `_coco`, `_bo` or `_luna`. It hangs on the `head` bone and goes over the normal hair. Bo's comes out under his hat.
4. Switch between `SurferZap_A` and `SurferZap_B` every few frames in the middle of the clump.
5. After `HoldSeconds`, let them drop and blend back to `Run`. The hair can stay up a little longer.

## Materials

Seven materials. Four belong to the finished towers and use their maps, so load each only once: `Gusto_Enamel`, `Gusto_Signs`, `M_Livewire_Enamel` and `M_Livewire_Glow`. The new ones are `M_BadHair_Paint` and `M_BadHair_Glow`, on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), and the see-through `M_BadHair_Air`. Both maps are in `source/maps`.

## What was checked

- Every GLB was loaded again: triangles, materials, bones and all five clips match the .blend, and both loops close.
- The way through was measured in all three clips, on the whole surface.
- The lighter versions were looked at from the front. The lettering stays readable in both, except on the bottles in LOD2.

**Not done, or weak:**

- Unreal is not tested.
- The clips for the surfers don't cover the big enemies. The surfers also keep their painted grin while they get zapped.
- From right below, Gusto's moustache can hide his eyes.
- When the hair hangs limp it can go through the cape and the chair. I didn't measure how much.
- The light of the boom in the pictures is a lamp, so the game needs its own short light.
- The .blend is about 90 MB, because it holds the maps of both old towers too.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                  # both maps
python package.py                # bad-hair-day.blend and its GLB files
python surfers.py                # surfer-charged.blend and .glb, clump.json
python verify.py                 # everything loaded again and compared
python icon.py
python studio.py 1600            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py clumps 100 24    # on the coast map. Also coast, zap and before
python pictures.py               # small JPGs for renders/
python look.py "-12,5,60,0,0,14,Attack,47"      # a quick look at any moment
```

It reads the finished parts of `giant-fan` and `lightning-tower`, the kit of `lifeguard-tower`, the crowd in `surfers` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
