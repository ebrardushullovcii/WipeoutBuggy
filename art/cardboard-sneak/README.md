# Wipeout Buggy · The cardboard sneak

He painted a tree on cardboard and walks behind it. The towers see a tree. You see two bare feet. Drive past him or hit him, and he stands there in shorts with hearts on them. On the crowd's own body and 21 bones, for all three maps. One unit is one metre, Z is up, everything faces −Y, **30 fps like the crowd**. No downloaded models or generated images were used.

![The buggy exposed one of them. The one on the right hopes that nobody saw him look](renders/exposed.jpg)
![At the dam he is a bush](renders/dam.jpg)

## The jokes

- **The sign says JUST A TREE.** At Redwater JUST A ROCK, at the dam JUST A BUSH.
- **The back says BACK OF TREE.** The box once held a fridge, and THIS WAY UP is upside down. A broomstick and tape hold it all together.
- **He tiptoes** with his knees up to his belly, as if the sand could hear him.
- **When he freezes, he can't help looking.** He leans out next to the cardboard, sees you, and is gone again. Then the cardboard trembles.
- **When the cardboard is gone, he needs a moment.** First he looks at it. Then he remembers what he is wearing.
- **In the end he tries it once more, without cardboard.** Arms up, on one leg, very still. Then he falls over like a tree.

## Tell him apart

| Map | What sticks out of the crowd |
|---|---|
| Coast | A palm, painted much too bright, with a sign |
| Redwater | A gray boulder. Everything around it is red |
| Dam | A dark green bush with yellow leaves and pink berries. Everything around it is yellow and orange |

**Draw him 1.1 times as big**, cardboard and all, like the crowd. Then the cardboard ends 2.7 to 2.9 m above the ground and is 2.3 to 2.4 m wide. On the coast the sign hangs next to the trunk and is part of that width. In the crowd picture he sneaks at 23, 38 and 50 m down the road among 80 surfers. The palm leaves are above the heads of the others, so look for those. A fourth one at 61 m is hidden by the others.

![About 80 surfers, the sneaks between them](renders/crowd.jpg)
![Redwater](renders/desert.jpg)
![Coast, desert, dam](renders/three-looks.jpg)
![The same three from behind](renders/three-backs.jpg)

## Files

| File | What is in it |
|---|---|
| `cardboard-sneak.blend` | Coast. All meshes below and all eight clips |
| `cardboard-sneak-desert.blend`, `cardboard-sneak-dam.blend` | The same names, bones and clips, other cardboard, shorts and face paint |
| `icons/cardboard-sneak.png` | 512 × 512, transparent, with the edge of the other enemies |

| Mesh, each `_LOD0` to `_LOD3` | What it is |
|---|---|
| `surfer-sneak` | He himself |
| `sneak-cutout` | The cardboard in his hands. It hangs on the bone `board` |
| `cutout-loose` | The same cardboard without bones, to lie around or fly away. Its pivot is the middle of the lower edge |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Budget | 14,000 | 5,000 | 1,700 | 670 |
| Sneak and cardboard, coast | 11,400 | 3,502 | 1,220 | 454 |
| Sneak and cardboard, desert | 10,972 | 3,270 | 1,036 | 374 |
| Sneak and cardboard, dam | 11,924 | 3,810 | 1,364 | 458 |
| Of that, the cardboard, coast | 1,032 | 486 | 220 | 92 |

Each file has one material with one 2048 colour picture and one 2048 roughness/metal picture.

## For the game

| Clip | Frames | When |
|---|---:|---|
| `Sneak_Run` | 21, loop | Hidden, instead of Run. For 3 m/s |
| `Sneak_Hit` | 21 | A small hit that he survives hidden. As long as one loop of the run, and it begins and ends on frame 1 of it |
| `Sneak_Freeze` | 91, loop | He stands still and is a tree. Both eyes are out next to the cardboard from about frame 34 to 62 |
| `Sneak_Shiver` | 13, loop | Frozen or stunned. Still hidden |
| `Sneak_Attack` | 41 | Hits the tank with the tree **on frame 18**. It ends in the first pose of `Sneak_Caught`, play that next |
| `Sneak_Caught` | 61 | Exposed. The cardboard **leaves his hands on frame 4 and lies flat on frame 17**. From frame 28 he covers himself |
| `Sneak_Shame` | 15, loop | Exposed, instead of Run. Both hands in front of the shorts, for 4 m/s |
| `Sneak_Down` | 73 | Beaten, without cardboard. He falls and **lands on frame 53** |

**When to show what**

- `Sneak_Caught`: on the last frame hide `sneak-cutout` and put `cutout-loose` where it lies: at (0, −0.579, 0.063) from him, turned 90° around X, in his turn and his size. It fits to the millimetre. Leave it on the ground for a few seconds.
- **When something throws him,** he has no time for that clip. Hide `sneak-cutout` right away, let `cutout-loose` fly from the bone `board`, and play the crowd's own clip on him. When he gets up, go on with `Sneak_Shame`.
- `Sneak_Shame`, `Sneak_Down` and all clips of the crowd are for him **without** `sneak-cutout`. In the crowd's own Hit and Attack his head comes through the cardboard. That is why he has his own.
- **He looks around his right side**, so on the left when you face him.
- **The towers** should see him from frame 4 of `Sneak_Caught`.

**For the F1 menu**, on the page with the enemies: the button "Cardboard sneak here", "Expose all sneaks", "Towers see cardboard sneaks: Off" from the plan, one line each for his size (1.1), how near the car has to pass (4 m) and how long the cardboard stays on the ground, and a button for each clip.

## Checked

- Every GLB was loaded again on all three maps: meshes, bones, weights and poses match the .blend, and the loops close.
- The skeleton is the same as the crowd's, bone for bone.
- In his own clips nothing of him but hands and forearms goes through the cardboard while he holds it. That was measured on every frame.
- He goes at most 1 cm into the ground, the cardboard 2 cm for a moment when it lands.
- The loose cardboard lies exactly where the clip leaves the other one.
- Six of the crowd's 11 clips were looked at on him, each in a frame or two.
- **Not tested in Unreal.**

## Known limits

- The face is fixed, so he grins even while he is ashamed.
- From exactly the side the cardboard is a thin line, and he stands behind it for all to see. That is the joke, but the towers must not care.
- The concept picture suggests a cactus and a fir for the other two maps. This follows the brief instead: a rock and a bush.
- On uneven ground the lying cardboard sinks in a little. Turn it with the slope and lift it by about 7 cm, as in the picture with the buggy.
- In LOD2 and LOD3 there are no strings on the sign, and in LOD3 no broomstick and no tape around the head.
- When he leans out, his left hand lets go of its hole and holds on behind the cardboard. The arm is too short for more.
- `Sneak_Shame` takes very small steps. At 4 m/s his feet slide a little.

## Pictures

| | |
|---|---|
| ![He can't help looking](renders/peek.jpg) | ![From behind](renders/back.jpg) |
| ![Face](renders/face.jpg) | ![Eyes and hands](renders/eyes-and-hands.jpg) |
| ![From the side](renders/side.jpg) | ![Ashamed](renders/shame.jpg) |
| ![The rock](renders/desert-peek.jpg) | ![The bush](renders/dam-peek.jpg) |
| ![The cardboard fell over](renders/caught.jpg) | ![The tree as a weapon](renders/attack.jpg) |

![Beaten: he is a tree, then he falls like one](renders/down.jpg)

## Rebuild

From `source/`, with Python 3.13 and `bpy` 5.3.1, Pillow and NumPy. In Blender, use `blender -b -P <script> --` instead of `python <script> --`. GLBs are not in git.

```sh
python sneak_paint.py              # the pictures in maps/
python build.py -- coast           # or desert, dam: .blend and .glb
python check.py -- coast           # or desert, dam
python close.py -- peek 100 32     # close-ups, the list is in the file
python shot.py -- exposed 100 32   # or crowd: on the coast map
python shot_away.py -- dam 100 32  # or desert: on that map, with its crowd
python close.py -- icon 100 32 && python icon.py
```

`sneak.py` has him and his cardboard, `card.py` the outlines, `moves.py` the movements, `regions.py` the colours. The scripts read the crowd, the maps and the building kit of `../new-enemies` and never change them.
