# Dustin, the vacuum cleaner

He comes to the beach in goggles and a swim ring, and he can't stand mess. Touch him and he jumps on the car, sucks in every star on the map, burps and flies away like a balloon. The rules and the code are in [docs/surprises-code.md](../../../docs/surprises-code.md#dustin). This page says what's in the file.

![On the buggy's roof, with the stars streaming in](renders/coast-sucks.jpg)

`dustin.blend` has one thing, `Dustin`, with a skeleton of 20 bones. Triangles near / far / farthest: 13,518 / 4,376 / 1,420. The origin is on the ground in his middle, front is −Y, 30 pictures a second. `python3 source/export.py` writes three GLBs into `glb`, which aren't in Git.

**Size:** at size 1 he's 1.23 × 1.23 m and 1.21 m high. The game uses **2.1 on the ground**, so he's about as big as a chest, and **1.15 on a car**. While he sucks, the end of his hose is 2.1 m above his origin and 0.56 m in front, times his size. That's where the stars fly to.

## Clips

Loops end on a copy of their first frame.

| Clip | Frames | | What happens |
|---|---:|---|---|
| `Dustin_Idle` | 60 | loop | Sniffs around with his hose, blinks, looks from side to side |
| `Dustin_Hop` | 18 | once | Crouches and jumps, stretched long. The game moves him along the arc |
| `Dustin_Suck_Loop` | 24 | loop | Hose up, eyes wide, bumps running down the hose. The game makes him fatter from outside |
| `Dustin_Burp` | 36 | once | Swells up, and burps **on frame 14**. The hose flaps |
| `Dustin_Fly` | 15 | loop | Legs up, hose whipping about. The game sends him spinning through the sky |

## Materials

One, `M_Dustin`, with one set of pictures: colour 2,048 px, normal and ORM (roughness in green, metal in blue) 1,024 px. The sticker is `../icons/dustin.png`.

## For the import

`Game/Tools/export_weapons.py`, `bake_props.py` and `build_round.py` know him already, as piece `dustin`, thing `Dustin` and icon `dustin`. **Until he's imported, a big star stands in for him** and everything else works.

## Good to know

- **Not tried in the game.** Clips, joins, size and the three GLBs are checked in Blender only.
- **No collision.** Cars drive into him, that's the point.
- **He has no sound of his own yet** and borrows other ones. He'd like a vacuum motor that gets higher, a "plop" per star and a long burp.
- **From behind** you see his gauge, which goes up to BURP, and the plug as his tail, but not his face.

## Pictures

| | |
|---|---|
| ![Waiting beside a road, with a chest to compare](renders/coast-waits.jpg) | ![Waiting](renders/close-waits.jpg) |
| ![Sucking](renders/close-sucks.jpg) | ![Nearly full](renders/close-full.jpg) |
| ![His back](renders/close-back.jpg) | |

The buggy, the crowd and the stars in the pictures are put there by hand, they aren't from the game.

## Building it again

With Blender 5.3 as a Python module (`pip install bpy`), without a graphics card. In `source`:

| | |
|---|---|
| `maps.py` | Draws his name and the gauge |
| `dustin.py`, `moves.py` | His shape, and his moves |
| `package.py` | Builds, paints and animates everything into the `.blend` |
| `check.py` | Measures the loops, the joins, the wheels on the ground and the size |
| `export.py` | Writes the GLBs, loads them again and compares them |
| `look.py`, `pictures.py`, `icon.py` | Close-ups, pictures on the coast and the sticker |
