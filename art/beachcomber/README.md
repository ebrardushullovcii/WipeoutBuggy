# Beachcomber

He sucks up the XP lying around and runs home with it. Chase him, his sack bursts, and everything he took is yours again. On the crowd's own body, its 21 bones and its movements, like the [enemies that ask questions](../new-enemies/README.md). One unit is one metre, Z is up, he faces −Y, **30 fps like the crowd**. Positions are in Blender axes. No downloaded models or generated images were used.

![In front he searches, on the left he runs home with a full sack. The others are models that were finished before](renders/coast.jpg)
![81 people from the car, him at 14, 23, 32, 41, 50 and 60 m](renders/crowd.jpg)

## The jokes

- **The metal detector is really a vacuum cleaner.** It has a hose that runs along his arm and over his shoulder into the sack.
- **In thirty years he has found one spoon.** He wears it like a medal. When his sack bursts, it's the one thing he still has, and he holds it up like he won.
- **The sun cream is on his nose, in one blob.** Everything else is burned, except where the socks are. He wears those in his sandals.
- **MINE** is what it says on the sack. It isn't.
- **Desert:** a gold prospector who is 170 years late. The detector is the handle of a pickaxe with his gold pan underneath, and the sack is grandma's quilt.
- **Dam:** he was in the bath when he heard about the drowned town. Bathrobe, towel, rubber boots, and in the pocket the duck. The detector is a gramophone, and the bed sheet is full of other people's forks and knives. No spoons. He has one.

![Coast, desert and dam](renders/looks.jpg)

![Desert](renders/desert.jpg)
![Dam](renders/dam.jpg)

Close up: [coast](renders/face.jpg), [desert](renders/face-desert.jpg), [dam](renders/face-dam.jpg), [all three from behind](renders/back.jpg), [detector](renders/detector.jpg), [gold pan](renders/pan.jpg), [gramophone](renders/horn.jpg), [the end](renders/burst.jpg), [the four versions for distance](renders/far.jpg).

## Tell him apart

| What | From how far |
|---|---|
| The sack, up to 2.03 m wide and bigger than he is, in blue and white, with violet XP glowing out of the top | Clear at 50 and 60 m from the car |
| Big headphones and an orange disc that sweeps left and right with a blinking red lamp | Up to about 30 m. Behind others you often see only the headphones |

So he is easy to miss while his sack is still small, and hard to miss when he is worth chasing. **Draw him 1.1 times as big**, like the other new enemies.

![The four sacks](renders/sacks.jpg)

## Files

| File | What is in it |
|---|---|
| `beachcomber.blend` | Coast |
| `beachcomber-desert.blend` | Desert |
| `beachcomber-dam.blend` | Dam |

All three have the same mesh names, bones and clips, so one piece of code works for all of them:

| Mesh | What it is | On bone |
|---|---|---|
| `surfer-beachcomber_LOD0` to `3` | Him, with hose and detector | The crowd's. The detector is on `board` |
| `sack_1` to `sack_4`, `_LOD0` to `3` | Empty and flat, small, big, bursting | `chest` |
| `sack_burst_LOD0` to `3` | What is left of it | `chest` |
| `spoon_neck_LOD0`, `1` | The spoon as a medal | `chest` |
| `spoon_hand_LOD0`, `1` | The spoon in his fist, for the end | `hand.R` |
| `lamp_on_LOD0` to `3` | The lamp and the tip of the aerial, lit. Show and hide it to blink | `board` |

He is 1.89 m tall. The origin is on the ground between his feet. The sacks are 0.54, 0.90, 1.44 and 2.03 m wide.

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Allowed, everything included | 14,000 | 5,000 | 1,700 | 670 |
| Coast: him | 11,080 | 4,024 | 1,308 | 458 |
| Coast: `sack_1` / `2` / `3` / `4` | 1,464 / 1,732 / 1,948 / 2,360 | 402 / 494 / 550 / 606 | 253 / 313 / 313 / 333 | 101 / 131 / 131 / 131 |
| Burst sack | 730 | 362 | 236 | 124 |
| Spoon, lamp | 382, 140 | 118, 62 | 0, 14 | 0, 14 |
| **Coast, the most at once** | **13,962** | **4,810** | **1,655** | **603** |
| **Desert, the most at once** | **12,438** | **4,640** | **1,641** | **645** |
| **Dam, the most at once** | **13,968** | **4,938** | **1,681** | **616** |

One material, `M_Beachcomber`, with one 2048 colour picture and one 2048 picture for the rest: **red is glow**, green is roughness, blue is metal. The glow is the colour picture times red, times 1.6. The pictures are in `source/maps` and packed in the files.

## Clips

| Clip | Frames | When |
|---|---:|---|
| `Comb_Run` | 37, loop | Instead of Run, 4 m/s. Two running steps for each foot in one sweep, and he presses one headphone to his ear |
| `Comb_Beep` | 61 | He found something. The detector goes mad on frames 4 to 28, he grabs on 34 and drops it into the sack on **48**. Swap to the next sack there |
| `Comb_Full` | 73 | Looks into the sack, tries its weight, checks right and left whether anybody saw it, and is on tiptoe from 64. Go on with `Comb_Flee` |
| `Comb_Flee` | 52, loop | Home, bent under the sack. His feet match **7 m/s**. Looks back over his right shoulder on frames 9 to 32 |
| `Comb_Burst` | 91 | Beaten. Trips on 4, lands and **bursts on 18**, sits from 47, looks for what is left, holds up the spoon from 64 and stays like that |
| `Comb_Attack` | 37 | His own hit for the car, the tank and towers: detector over his head and down, disc first. **Hits on 17**, 1.4 m in front of him and 0.2 m above the ground. Stands still, starts and ends in the same pose |
| `Comb_Hit_A`, `_B` | 10 | A small hit while he searches. His legs keep running: A begins on frame 1 of the run, B on frame 10 |
| `Comb_Flee_Hit` | 10 | A small hit while he runs home. Begins on frame 1 of `Comb_Flee` |

![Run, beep, grab, full, tiptoe, flee](renders/moves.jpg)
![Trips, bursts on frame 18, looks for what is left, finds the spoon](renders/ending.jpg)

## For the game

- **He is one more look of the surfer.** Same bone names and rest pose, so all clips of the crowd and the weapons work on him, and his are more rows in the picture of bone movements.
- **Filling up:** show exactly one of `sack_1` to `sack_4`. A small bounce of the mesh on the swap helps.
- **Bursting:** on frame 18 of `Comb_Burst`, swap the sack for `sack_burst` and let the XP fly from his back: about 0.5 m above the ground and 0.8 m in front of his origin (−Y). On frame 57, swap `spoon_neck` for `spoon_hand`.
- **The gull takes his detector:** hide the bone `board`. The hose is on his arm and stays, and he goes on sweeping with nothing in his hand. Hide `lamp_on` too.
- **The lamp:** blink about twice a second while he searches, and about seven times a second on frames 1 to 25 of `Comb_Beep`.
- **On slopes,** tilt him with the ground. The disc is 0.6 m wide and only 5 cm above it, so it dips into the sand otherwise.
- **Hitting the car, the tank or a tower:** use `Comb_Attack`. In the crowd's `Attack` the disc swings to the back, because it was made for a surfboard.
- **Sounds he could use:** a slow beep while he searches, a fast one for `Comb_Beep`, vacuum cleaner, jingling sack, ripping cloth on frame 18, and one small *ting* for the spoon.
- **F1 menu, to try him out:** drop one in, his look (coast, desert, dam), size of the sack 1 to 4, make it full now, burst it now, hit something now, take the detector away, lamp speed, how fast he runs home, 1.0 or 1.1 times as big.

## Checked

`check.py` opens each finished file, and all three pass:

- The same 21 bones as the crowd, in the same places. At most 4 bones on a point, one material, all picture coordinates inside the picture.
- Triangles as in the table, counted with the biggest sack, spoon and lamp at once.
- Both loops close. His hands never come off his arms. While he runs, feet and detector never go more than 2 cm into flat ground.
- All 11 clips of the crowd and all 36 of the weapons play on him. How much sack and headphones press into arms or ground in each of them was not looked at.
- The exported .glb was read back in: same meshes, bones, clips and poses.

**Not tested in Unreal.**

## Known limits

- The face is fixed. He looks sad by hanging his head, but his mouth still smiles.
- When he lies and sits at the end, the lower rags of the sack are up to 43 cm in the ground, and beard, pan and bathrobe up to 20 cm. On hard ground you can see that they are cut off.
- The full sack is stiff. It only moves with his chest, so a bit of extra wobble in the game would help.
- In the third and fourth version, for 30 m and more, the sack has clear corners.
- Falling XP, dust and the cloud when the sack bursts need real effects.

## Rebuild

From `source/`, with Blender 5.3.1 as a Python module (`pip install bpy`), or `blender -b -P build.py -- coast`. The .glb files go to `work` and are not in git.

```sh
python paint.py coast              # or desert, dam: the pictures. Needs Pillow and NumPy
python build.py -- coast           # .blend and .glb
python check.py -- coast
python look.py -- out.png coast 9 1.1 25 8 Comb_Run:10:2 Comb_Burst:91:bh   # a quick look at any frame
python close.py -- looks 100 32    # close-ups. Also shot.py -- coast and shot_far.py -- desert for the maps
python jpg.py                      # finished pictures to renders. finish_icon.py does the icon
python film.py -- coast && ffmpeg -framerate 15 -i ../work/film/%04d.jpg -pix_fmt yuv420p ../work/film.mp4
```

`figure.py` has the man, his clothes and the sacks, `moves.py` the movements, `regions.py` the layout of the picture. The tools come from `../new-enemies/source`, which is only read.
