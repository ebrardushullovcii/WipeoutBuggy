# Wipeout Buggy · Get-along twins

Two in one giant shirt, on the crowd's own body and its 21 bones. One unit is one metre, Z is up, everything faces −Y, **30 fps like the crowd**. Positions are in Blender axes. No downloaded models or generated images were used.

![The twins on the beach road, next to the rubber surfer and three of the crowd](renders/road.jpg)
![At the dam, where they show up first](renders/dam.jpg)
![About 80 surfers from the driver's seat, with pairs at 15, 27, 38 and 50 m](renders/driver.jpg)

## The joke

They fought in the car the whole way. So now they have to wear one shirt until they get along. It says WE LOVE EACH OTHER, and the heart is broken exactly between them.

- **The tall one** is ready to dive. There is no water anywhere near him.
- **The short one** has an ice cream on his head. Somebody was faster.
- Same freckles, same grumpy mouth, and they won't look at each other.
- They have one board between them. MINE, it says. And next to it: NO, MINE.
- **When both are beaten,** they fall on their seats, look at each other for a while, and hug. The shirt has worked.

## Tell them apart

Yellow, wide and with four legs, a pink ice cream cone on one side and a snorkel with a pink tip on the other. Nobody else in the crowd has two heads side by side in one piece of clothing.

**Draw them 1.1 times as big,** like the rubber surfer. In the crowd test the shirt is clear at 15 and 27 m. At 50 m, others in front cover the shirt, and cone, snorkel and mask stick out above them.

![The same crowd through a long lens, on the pair at 50 m](renders/far.jpg)

| Map | What changes |
|---|---|
| Coast | Sunny yellow shirt, strawberry ice cream, sandals |
| Desert | Mint green shirt with navy letters, vanilla ice cream, white mask, blue board |
| Dam | A knitted sweater in light pink, rubber boots, and a rubber duck that sits on the snorkel. Instead of ice cream it was spaghetti, with the bowl still on top |

## Files

| File | What is in it |
|---|---|
| `twins-coast.blend`, `twins-desert.blend`, `twins-dam.blend` | `twin-left_LOD0` to `3`, `twin-right_LOD0` to `3`, and their own 10 clips, each as `_L` and `_R` |
| `twins-crowd-clips.blend` | Only clips: the 47 clips of the crowd and the weapons, refitted for two in one shirt. Light bodies are in there to look at them |
| `icons/get-along-twins.png` | 512 × 512, same edge as the other enemies |

**Left** is the tall one, on his own left at x = +0.5. **Right** is the short one at x = −0.5.

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Left, with the board | 12,163 | 4,756 | 1,677 | 664 |
| Right | 13,354 | 4,500 | 1,593 | 591 |
| Left at the dam | 12,777 | 4,757 | 1,644 | 634 |
| Right at the dam | 13,664 | 4,500 | 1,593 | 557 |

**Size** while standing: the tall one is 2.62 m high with his snorkel (2.94 m at the dam, with the duck), the short one 2.36 m with his cone (2.0 m at the dam, with the bowl). The shirt is 2 m wide and hangs to the knees. The origin of each is between his own feet.

All meshes of a map share one material with one 2048 colour picture and one 2048 roughness/metal picture. `Twins_ORM.png` is the same everywhere. The desert only needs `Twins_Desert.png` on the coast's meshes. The dam has its own meshes.

## For the game

**Two skeletons, one shirt.** Each twin carries his half of the shirt, cut exactly in the middle. Nobody sees the cut as long as these three things are true:

1. They stand **1.0 m apart** (1.1 m when you draw them 1.1 times as big) and face the same way.
2. **Both are always on the same frame,** one on `<clip>_L`, the other on `<clip>_R`.
3. **Both use the same LOD.** Choose it once for the pair.

The arm inside the shirt has no mesh. Its three bones, `upperarm`, `forearm` and `hand` (`.R` on the left twin, `.L` on the right one), hold the edge of the cloth in the middle instead. In every clip here, both get the same movement there, and that's why the shirt never opens.

**So never play the crowd's own clips on them.** Use the ones from `twins-crowd-clips.blend`. They have the same names with `_L` and `_R`, and the same length. When the clip only leans a surfer, both do it side by side. When it throws him over or spins him, the pair turns as one wide thing. For a clip that is made later, `refit('Name', 'file.blend')` in `source/refit.py` writes both halves.

The board hangs on the left twin's bone `board`, so the seagulls take it like any other board. The right twin has nothing on that bone.

### Their own clips

| Clip | Frames | When |
|---|---:|---|
| `Twin_Run` | 19, loop | Instead of Run, 4 m/s. Out of step, small steps because the shirt is tight, and their shoulders bump once per round |
| `Twin_Hit_A`, `Twin_Hit_B` | 10 | A small hit, they keep running. A begins on frame 1 of the run, B on frame 10 |
| `Twin_Fight` | 49, loop | Whenever they stand still. They poke, pull at the shirt, and look away again |
| `Twin_Attack` | 61 | Against the tank or a tower. **Both hit on frame 21,** and from frame 34 each says it was the other one |
| `Twin_DragLeft`, `Twin_DragRight` | 31, loop | One is beaten, named after **the one who hangs in the shirt**. Made for 60% of the speed, 2.4 m/s |
| `Twin_WakeLeft`, `Twin_WakeRight` | 61 | Named after **the one who is woken up**. Shakes him, and then a slap **on frame 38**: with the hand for the tall one, with the board for the short one. He's up from frame 47 |
| `Twin_Down` | 91 | Both are beaten. They land on their seats on frame 21, look at each other from 46 to 57, and hug from frame 73. The last frame is made to be held |

**In the order of the rules** (`docs/new-enemies.md`, 9): one has no health left → `Twin_Drag…` for 4 s. If the other one lasts that long → stand still for `Twin_Wake…`, half the health comes back on frame 38, and then `Twin_Run`. If the other one is beaten too → `Twin_Down`, and the XP once for both.

**For the F1 test menu:** one line that puts a pair in front of the car, one that beats the left or the right one, and one that picks the clip.

## Close up

| | |
|---|---|
| ![The tall one](renders/twins-face-tall.jpg) | ![The short one](renders/twins-face-short.jpg) |
| ![In the desert](renders/twins-desert.jpg) | ![At the dam](renders/twins-dam.jpg) |
| ![Fighting](renders/twins-fight.jpg) | ![Both hit, frame 21](renders/twins-attack.jpg) |
| ![The left one is beaten](renders/twins-drag.jpg) | ![The slap, frame 38](renders/twins-wake.jpg) |
| ![The hug](renders/twins-hug.jpg) | ![From behind](renders/twins-back.jpg) |

Also in `renders`: the shirt, the dam from behind, and the drag on the beach.

## Checked

`source/check.py` measures the finished files:

- The two halves of the shirt meet exactly at every LOD, in every frame that was measured of all 57 pairs of clips. The widest gap is 0.00000 m.
- All loops close. The skeleton is the crowd's.
- Every GLB was loaded again, with the same meshes, triangles, bones, clips and poses.
- In the run, the hits, the drags and the attack no knee comes through the front of the shirt.
- **Not tested in Unreal.**

## Known limits

- **At the dam, the spaghetti looks a bit like blond hair** from far away. The bowl and the meatball help.
- The faces are fixed. They still look grumpy while they hug.
- In the hug, the mask touches the cone, and the arms only reach the other one's hand.
- When they sit, the back of the shirt goes up to 20 cm into the ground. In some of the crowd's clips (the drain, the claw, the bubble) they go deep into the ground, because the crowd does too.
- The shirt follows the bones and has no cloth simulation. When a knee comes up, it folds in the word EACH or OTHER for a moment.
- The refitted clips were measured, and nine of them were looked at. How the weapons press into the shirt was not.
- Pairs were only tested in a big crowd on the coast.

## Rebuild

From `source/`, with Python and the `bpy` module of Blender 5.3.1, or with `blender -b -P`. It borrows tools from `../new-enemies/source` and the body from `../surfers/crowd`, and changes nothing there. GLBs are not in git.

```sh
python paint.py                    # the pictures. Needs Pillow and NumPy
python build.py -- coast           # also: desert, dam, clips
python check.py -- coast           # also: desert, dam, clips
python close.py -- all 100 48      # large pictures. Also: one name from the list, or icon
python shot.py -- road 100 40      # on the coast map. Also: drag, driver
python shot_dam.py -- 100 40       # on the dam map
```
