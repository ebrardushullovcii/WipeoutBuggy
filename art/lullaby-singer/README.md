# Wipeout Buggy · The Lullaby Singer and the sign of sleep

He sings your towers to sleep. You drive past a tower to wake it. This folder has the singer in three looks, and one sign of sleep that fits every tower: a nightcap and three floating letters.

He uses the crowd's own body, its 21 bones and its 30 fps. One unit is one metre, Z is up, everything faces −Y. Positions are in Blender axes. No downloaded models or generated images were used.

![The singer from behind the car. The near tower has just fallen asleep, the ones behind it sleep too, and one is still awake](renders/asleep.jpg)
![About 80 surfers and the other special ones, with him at 11 m and at 50 m](renders/crowd.jpg)

## The jokes

- **He is so moved by his own song that he cries.** His eyes never open, one hand is on his heart, and his hair is one perfect wave, with foam.
- **He brings his own moon.** It hangs on a fishing rod in the back of his jacket, and it's asleep already.
- **He runs on tiptoe with a finger on his lips.** The back of the jacket says SHHH!
- **The ukulele is far too small,** but it's good enough to hit somebody with.
- **The ending:** the fishing line snaps, the moon lands on his hair, falls into his arms, and he takes it to bed.
- **Desert:** a white cowboy jacket with fringes, a tiny hat on top of the wave, and HUSH, Y'ALL. **Dam:** a dressing gown with sequins, 5 MORE MINUTES on the back, and the wave is still in curlers.
- **A sleeping tower** has a tag from a hotel door on its nightcap: DO NOT DISTURB (I AM A TOWER).

![Coast, desert and dam](renders/looks.jpg)

Large: [whole](renders/singer.jpg), [face](renders/face.jpg), [back](renders/back.jpg), [moon](renders/moon.jpg), [desert](renders/desert.jpg), [dam](renders/dam.jpg), [the ending](renders/ending.jpg), [the letters](renders/zzz.jpg).

## Tell him apart

| From | What you see |
|---|---|
| 50 m and more | A pale yellow moon, 1.6 m high, that glows 4 m above the ground with two stars on it. Nothing else in the crowd is yellow and that high |
| Near | A jacket full of sequins, bare feet and no board |
| A tower that sleeps | A blue and white striped cap with a yellow bobble, and yellow letters with a dark edge that rise out of it. On the map above, the letters are easy to read at 160 to 175 m |

**Draw him 1.1 times as big,** like the other special ones.

## Files

| File | What is in it |
|---|---|
| `lullaby-coast.blend`, `lullaby-desert.blend`, `lullaby-dam.blend` | `surfer-lullaby_LOD0` to `_LOD3`, the skeleton and his seven clips. Names, bones and clips are the same in all three, so a level only picks the file |
| `sleep.blend` | `nightcap_LOD0` to `_LOD2` and `zzz_LOD0` to `_LOD2`, each on a small skeleton of its own, with their clips |
| `nightcap-places.json` | Where the cap goes on each of the nine towers, for every upgrade |
| `icons/lullaby-singer.png` | The sticker, 512 px |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Coast | 13,598 | 4,654 | 1,652 | 560 |
| Desert | 13,826 | 4,970 | 1,656 | 616 |
| Dam | 13,938 | 4,876 | 1,638 | 560 |
| Nightcap | 3,568 | 698 | 222 | |
| ZZZ | 684 | 324 | 216 | |

That counts everything he carries. He is 1.31 m wide, 1.12 m deep and 4.15 m high with the moon. The origin is on the ground between his feet. Each look has one material with one 2048 colour picture and one 2048 roughness and metal picture. Cap and letters share a pair of 1024.

![The four versions, near to far](renders/versions.jpg)

## The singer in the game

| Clip | Frames | When |
|---|---:|---|
| `Sing_Run` | 19, loop | Instead of Run. His soles don't slide at 2.9 m/s, so play it 1.4 times as fast at 4 m/s |
| `Sing_Song` | 61, loop | Stands in reach of a tower and sings. Four strums, one sway to each side |
| `Sing_High` | 91 | The long high note. **The tower falls asleep on frame 56.** His hand is on his heart from frame 24 to 62 |
| `Sing_Bow` | 61 | Afterwards, or when nobody asked for it. Deepest from frame 23 to 37 |
| `Sing_Attack` | 46 | Bonk with the ukulele. Lands on frame 21, like the crowd's attack |
| `Sing_Hit` | 13 | A small hit, a wrong note |
| `Sing_Down` | 96 | Beaten. The line snaps on frame 7, the moon hits his hair on 11, he has it in his arms from 26 and sleeps on top of it from 58 |

High, Bow, Attack and Hit begin and end on the first frame of `Sing_Song`. The moon picks up its swing there too, so nothing jumps. All clips stay in place, and the loops end on a copy of their first frame.

![Run, song, high note, bow, bonk, and the moon coming down](renders/moves.jpg)

- **Rod and moon hang on the collarbones.** The brief asks for the bone `chest`, but the moon has to swing and fall, and extra bones aren't allowed. So the rod follows `clavicle.L`, and moon, line and stars follow `clavicle.R`. In all 47 clips of the crowd and the weapons that were tested, the collarbones never move against the chest, so the rod rides on his back in those too.
- **Use the skeleton from these files for his own clips.** Names, parents and rest pose are the crowd's, but the upper arms aren't glued to the collarbones. With glued arms his arms would follow the moon.
- **The ukulele is on `board`.** Hiding the board hides it too.
- **The glow:** only the part of the colour picture from x 1536 to 2048 and y 512 to 1024 (from the top left, of 2048) glows. In Blender the strength is 0.38 times the picture. A bit of bloom in the game would help him.
- **A point for sound or light:** the middle of the moon is at (0.02, −0.14, 3.15) in the rest pose.

## The sign of sleep

![All nine towers asleep](renders/nine-towers.jpg)

| Clip | Frames | When |
|---|---:|---|
| `Cap_On` | 46 | The tower falls asleep. The cap drops from above, **lands on frame 13** and wobbles |
| `Cap_Sleep` | 91, loop | It breathes and the bobble swings |
| `Cap_Off` | 28 | You woke it. The cap jumps off, spins and is gone |
| `Zzz_Loop` | 91, loop | Three letters rise and wobble, one after the other. Grow the whole thing from 0 when it begins |
| `Zzz_End` | 13 | They swell and pop. Begins on frame 1 of the loop |

`Cap_On` ends where `Cap_Sleep` begins, and `Cap_Off` begins there too. To land on frame 56 of the high note, start `Cap_On` on frame 44.

**Cap:** the origin is the middle of the opening, and the opening is 1 m in radius. The scale is the size in metres. Make it a child of the part in the table, so it nods and turns along.

**ZZZ:** the origin is at the bottom. Scale 2.6 on every tower, so the letters say the same thing everywhere. They start 1.75 times the cap's scale above its opening, straight up. Turn them only around Z, with the front to the camera. The loop reaches 5 m above the origin before scaling.

### Where the cap goes

Measured on the plain tower as it lies in its file. `nightcap-places.json` has the same places measured against the part, ready to use.

| Tower | Part | Place x, y, z (m) | Scale | Leans forward | Goes up for these upgrades |
|---|---|---|---:|---:|---|
| Riptide | `RT_Tilt_X` | 0.00, 0.90, 13.55 | 1.75 | - | second path 5: 0.00, 0.50, 17.30, scale 1.75<br>second path 6: 0.00, 0.00, 22.20, scale 2.0 |
| Brain Freeze | `Core_Penguin_Yaw` | 0.00, 0.15, 13.00 | 2.15 | 6° | first path 6: 0.00, -1.10, 21.40, scale 2.2 |
| Gusto | `GF_Tilt` | 0.00, -0.80, 14.10 | 2.05 | 13° | first path 6: 0.00, 0.30, 18.90, scale 2.4<br>second path 6: 0.00, -0.20, 19.70, scale 2.2 |
| Livewire | `LW_Head` | 0.00, -0.05, 12.20 | 2.6 | 13° | first path 3: 0.00, 0.00, 15.10, scale 2.6<br>first path 5: 0.00, 0.00, 17.40, scale 2.4<br>first path 6: 0.00, 0.00, 21.90, scale 1.9 |
| Big Phony | `BP_Body` | 0.00, 0.00, 11.70 | 3.3 | - | first path 4: 0.00, -0.95, 23.90, scale 3.0, on `A4_Balloon`<br>first path 6: 0.00, -0.40, 23.00, scale 2.7, on `A6_Statue` |
| Kicker | `KK_Head` | 0.00, 0.20, 15.40 | 1.6 | - | - |
| Glare | `GL_Pitch` | 0.00, 0.15, 15.75 | 2.35 | 6° | first path 6: 0.00, 0.00, 18.70, scale 2.2<br>second path 3: 0.00, -0.60, 18.80, scale 2.3<br>second path 6: 0.00, 0.15, 15.75, scale 2.35 |
| Gurgle | `GU_Lid` | 0.00, -0.10, 11.75 | 1.95 | - | first path 3: 0.00, 2.95, 16.20, scale 2.4, on `GU_Body`<br>first path 6: 0.00, 1.60, 17.40, scale 2.4, on `GU_Body`<br>second path 6: -0.10, 0.40, 14.60, scale 2.1 |
| Whistler | `LP_Head` | 0.00, 0.00, 14.95 | 1.6 | - | second path 6: 0.00, -0.10, 21.60, scale 1.7, on `R6_Pad` |

- **An upgrade counts until the next one in the same path.** If both paths have one, the higher place wins. The function `place()` in `source/places.py` does exactly that.
- **Shut the eyes too** where a tower has eyelids: Big Phony 55°, Kicker 68°, Gurgle 60°, Whistler 60°, Glare 40° for the upper and −22° for the lower one. The parts are in the JSON. Riptide, Brain Freeze, Gusto and Livewire have no lids that move, so the cap sits low. Livewire's covers half his eyes, which suits him.
- **Hide Brain Freeze's own hat** (`Cap_Beanie`) while he sleeps, or its badge pokes through.
- Things that stand high above a head go through the cap on purpose: Riptide's trident, Livewire's horns, Kicker's ears.

![Nightcap](renders/nightcap.jpg)

## For the F1 menu

- Send one singer now, on the coast, desert or dam
- Put the nearest tower to sleep, wake it, or put all towers to sleep
- How long a tower sleeps, how far he can sing, how close you have to drive to wake it
- Size of the cap (times the table), size of the ZZZ, height of the ZZZ
- How bright the moon glows

## Checked

- Every GLB was loaded again: meshes, triangles, bones, clips and poses match. The loops close, and the clips that follow each other fit within 2 cm.
- At most two bones per point.
- 47 clips of the crowd and the weapons (`surfers/crowd`, `more-weapons`, `super-weapons`, `last-weapons`) were played on his skeleton in all three looks. Same movements to the millimetre.
- In all seven clips nothing goes more than 2.2 cm into the ground (measured on every frame of LOD2).
- The cap was drawn on all nine towers with every upgrade of both paths, and with about six mixes of both paths for each tower.
- **Not tested in Unreal.**

## Known limits

- **Rod and moon are stiff in the crowd's clips.** When he tumbles through a wipeout, the 4 m rod goes through the ground. Use `Sing_Hit` and `Sing_Down` for him where you can. Weapons that throw him high into the air are fine.
- In a dense crowd the surfers in front of him hide his face, and only the moon is left. That's what it's for.
- The moon is a flat face: from the side you see a thin crescent and no eyes. He turns towards the tower, not towards you.
- Because all towers' caps lean to the same side, a row of sleeping towers looks a bit uniform. Turn some of them by 180° if you mind.
- Not every one of the 33 mixes of each tower was looked at.
- The crowd test was drawn on the coast only.
- The sounds are missing: a song, the high note, the snore of a tower.

## Rebuild

From `source/`, with Blender 5.3.1 or its Python module. GLBs are not in git.

```sh
python paint.py && python paint_sleep.py      # the pictures, needs Pillow and NumPy
python build.py -- coast                      # or desert, dam, sleep: .blend and .glb
python check.py -- lullaby-coast              # or lullaby-desert, lullaby-dam, sleep
python check_weapons.py
python sheet.py -- caps 20 decoy-tower        # one tower with all its upgrades, with the cap on
python studio.py -- singer                    # large pictures. shot.py -- asleep draws on the coast map
```

`singer.py` has the figure, `moves.py` his movements, `sleep.py` cap and letters, `places.py` the places on the towers. The scripts read the crowd, the towers and the coast map and never change them.
