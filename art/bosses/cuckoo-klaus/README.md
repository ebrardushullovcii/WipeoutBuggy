# Wipeout Buggy · Cuckoo Klaus

Last boss of the ski valley: a cuckoo clock as big as a house, on ski boots. He hung in the lobby of Hotel Igloo and was five minutes early for forty years. He can only move when he ticks, and when he strikes, the cuckoo punches.

![Cuckoo Klaus on the piste, next to Tiny, three surfers and the buggy](renders/valley.jpg)

Built from the brief `docs/new-bosses/cuckoo-klaus.md`, which comes with [pull request #185](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/185). The valley in the pictures is staging, not part of the files.

| | Klaus | Loose pieces |
|---|---|---|
| File | `cuckoo-klaus.blend` | `klaus-props.blend` |
| Size, W × L × H | 8.5 × 6.9 × 15.4 m | |
| Triangles near, in steps 0 / 1 / 2 / 3 | 52,062 / 52,974 / 54,780 / 24,587 | big hand 226, small hand 174, spring 194, number seven 168 |
| From 35 m | 18,188 / 18,484 / 18,964 / 7,573 | |
| From 80 m | 5,838 / 5,877 / 6,075 / 2,609 | |
| Skeleton | `CK_Rig`, 43 bones | none |
| Material | one, `cuckoo-klaus \| atlas` | the same |
| Pictures: color, roughness/metal, normal | 2048 each, packed | the same |

At most 3 bones pull on a vertex. One unit is one meter, Z is up and **forward is −Y**. His origin is on the ground, in the middle between the boots. Meshes are called `CK_S0_Body_LOD0`: the digit after `S` is the damage step, `LOD0` to `LOD2` are near, 35 m and 80 m. Show exactly one at a time.

![His face](renders/face.jpg)

## Damage steps

![All four steps](renders/damage.jpg)

| Step | What you see |
|---|---|
| 0 | Perfect |
| 1 | Number VII is gone and leaves a pale spot, a crack in the face, plasters, one sock down |
| 2 | Springs hang out, the roof sits crooked, one eyebrow is gone, boards are nailed over a hole |
| 3 | A neat pile of boards, his face on top, and the cuckoo with its flag. Only for the end of `Wipeout`, from frame 96 |

![The end](renders/ending.jpg)

## Clips, 30 fps

Frame numbers count from 1. Everything plays in place. Loops end on a copy of their first frame, so they are one frame longer in the file.

| Clip | Frames | What happens |
|---|---:|---|
| Tick | 60, loop | Two steps, 5.2 m. **Moves on frames 1 to 12 and 31 to 42 and stands still otherwise**, leaning over. The pendulum swings the other way |
| Entrance | 120 | A chalet with its back to you rises out of the snow. The alarm rings on 8 to 32, he turns round in three hops, yawns, and stamps on 101 and 109 |
| Door | 21 | The small door flies open, the cuckoo warms up |
| Cuckoo | 24, repeats | One punch. **Fully out on frame 7**, 18 m in front of the door, back in on 20. The glove is twice as big when it's out |
| Door_Shut | 15 | |
| Backfire | 60 | The cuckoo leaves at the back, comes round over the roof and **hits his head on frame 34** |
| Boot | 54 | One boot goes up and stays up. **Hit on frame 34** |
| Midnight | 150 | Breath on 1 to 60, **DONG on frame 62**, big doors open on 75, the stage turns from 84 to 140 |
| Attack | 60 | Headbutt with the roof. **Hit on frame 32** |
| Stopped | 60, loop | Full of snow. Only the eyes move, and he whistles |
| Stunned | 60, loop | Both eyes go round like clock hands |
| Wipeout | 200 | Strikes thirteen, the springs jump out and the roof opens on 45. **Switch to step 3 on frame 96.** Flag up on 140, "cuckoo" on 172. Hold the last frame |
| Souvenir | 120, loop | The cuckoo pushes the snow globe. Klaus wants to see it too |
| Wash | 64, loop | Opens every door and lets it run through |
| Refuse | 90 | Points at his own face: it isn't time for that |
| Wrestled | 150 | Pushes only on every tick. Frames 18 to 108 can repeat, he's pushed away on 116. Distance 6 m |

`Backfire`, `Boot`, `Midnight`, `Attack`, `Door_Shut` and the four for the towers end exactly on frame 1 of `Tick`. `Door` leads into `Cuckoo`, and `Cuckoo` into `Door_Shut`.

![The punch](renders/punch.jpg)
![It goes wrong](renders/backfire.jpg)
![Midnight](renders/midnight.jpg)
![Full of snow](renders/frozen.jpg)

## For the game

- **The two hands** are loose: `Klaus_Hand_Big` and `Klaus_Hand_Small`. They point up, and 0 is the point they turn around. Hang both on the same point, the small one already sits 16 cm behind the big one. Steps 0 to 2 have no hands on the body. Step 3 has its own at twenty past eight, so hide the loose ones from frame 96 of `Wipeout`.
- **Where the hands go:** in the rest pose at (0, −3.13, 8.85). Measured from `Point_Hat` that's **3.20 m ahead and 6.30 m below**, the numbers the code already has. The white of the face lies 0.58 m further back. Face, case and `Point_Hat` sit on the bone `case` and never move against each other, up to the switch to step 3.
- **Walking without sliding feet:** on frames 1 to 12 the way done is `s = t·t·(3 − 2t)` with `t = (frame − 1) / 11`, times 2.6 m. The same again from frame 31. With an even speed the boots slide.
- **Weak spot:** the hot pink heart, bone `pendulum`, 1.8 m across, 2.3 m above the ground at its lowest. In the rest pose its middle is at (0, −0.95, 3.32).
- **Driving through:** there are 3.7 m between the boots and 3.4 m between the socks. Under the house it's 4.1 m while he stands and 3.6 m at the lowest point of a step. The heart hangs in the middle, so whoever drives through hits it.
- **Dancers:** put normal surfers on the bone `stage`, at 80% size. The disc has a radius of 1.1 m, so they stand about 0.8 m from its middle at (0, −0.95, 4.99), and it comes 1.6 m out of the doors.
- **Folding arm:** four pieces that stretch lengthwise. The bones `arm_1` to `arm_4` scale along one axis only, so bake full matrices and not one scale per bone. In the rest pose the arm is folded up inside the case.
- **Snow of `Stopped`** hangs on the bone `snow`, which is almost 0 in size in all other clips. Without a clip you see that snow.
- **The entrance** needs ground that hides him, he starts 4.3 m below it.
- **Smoke** from the chimney isn't modelled. He ticks on frames 2 to 12 and 32 to 42, the top of the chimney is at (2.1, 0.9, 15.3).
- Simple collision: a box for the case, a capsule for each leg. None for arm, cones and cuckoo.
- **F1 menu:** his page comes with the code in #185.

| Point | Bone | Place in the rest pose |
|---|---|---|
| `Point_Hat` | `case` | (0, 0.07, 15.15) |
| `Point_Foam` | `roof` | (0, −1.60, 13.60) |
| `Point_Globe` | `cuckoo` | in front of its chest |
| `Point_Shirt` | `case` | (0, −2.62, 5.70) |

![The weak spot](renders/heart.jpg)
![The cuckoo](renders/bird.jpg)
![The back](renders/back.jpg)

## Weak spots

- **Not tested in Unreal**, and nobody has fought him yet.
- Up close he has more triangles than the 45,000 the brief asked for.
- The brief asked for 4.2 m of height under him. While he takes a step it's only 3.6 m.
- From 80 m his fir cones look a bit frayed. You don't see it at that distance.
- He has one picture for a whole house. From the car it's sharp. With the camera right on the wood or the small brass parts, it gets soft.
- The brief gives the cuckoo a shower cap in the car wash. There is none, it only gets foam on its headband.
- With the roof open in `Wipeout` you see a bit of snow through the boards from below.

## Checks

`check.py` writes both files as GLB, loads them back and compares. Triangles, bones and points match, all 16 clips play the same, the loops close, and the clips above end on frame 1 of `Tick`. The GLBs are not in Git.

## Rebuild

With Blender 5.3 as a Python module, or as `blender -b -P assemble.py -- model`:

```sh
cd source
python paint.py                 # flat art into maps/
python assemble.py model        # builds and unwraps everything
python assemble.py bake color   # then orm and normal
python assemble.py rig          # lighter versions, skeleton, clips, both .blend files
python check.py
python motion.py ../cuckoo-klaus.blend Tick 1 60 12 sheet.png side   # contact sheet of a clip
python shots.py valley 100 64   # or face, heart, bird, back, damage, ending, punch, backfire, midnight, frozen
```

The scripts borrow `kit.py` and `tools.py` from `../source` and never change them.
