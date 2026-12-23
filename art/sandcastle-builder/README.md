# Wipeout Buggy · Sandcastle builder

He opens a hotel in the middle of the battle, and small surfers keep checking out of it. You beat it by driving through it. He is on the crowd's own body, its 21 bones and its movements. The hotel is its own model. One unit is one metre, Z is up, everything faces −Y, **30 fps like the crowd**. Positions are in Blender axes. No downloaded models or generated images were used.

![The grand opening on the coast, next to the crowd and the buggy](renders/opening.jpg)
![The buggy checks out through the wall](renders/smash.jpg)

## The jokes

- **He takes it very seriously.** Mustache, round glasses, bow tie, a pencil behind the ear, and swimming trunks pulled up to his ribs, in pinstripe. The hard hat is his sand bucket, turned over, with a plate that says ARCHITECT.
- **His building permit says NO.** He wears it proudly on his waistband.
- **The hotel had five stars.** Somebody painted over four of them. The sign on the building site still promises all five.
- **At the front desk** there is a note, BACK IN 5, and nobody. The doormat says PLEASE WIPE OUT.
- **His little flag stands crooked.** He straightens it, looks away, and it falls back.
- **When he is beaten,** his own spade comes back down on the bucket, the bucket slips over his face, he feels for the way out, and sits down on nothing.

| | Hotel | He wears |
|---|---|---|
| Coast | Golden sand, shells, a cocktail umbrella, somebody's towel | Navy pinstripe trunks |
| Desert | A saloon of pale sand with swinging doors, awnings, and cowboy hats on the towers. No big orange or red areas | Brown waistcoat, blue bow tie |
| Dam | Gray-brown mud with bathroom tiles, sinks for balconies, a rubber duck, and a tap that still drips. Nothing orange | Raincoat in the same pinstripe, yellow rubber boots |

![Desert](renders/desert.jpg)
![Dam](renders/dam.jpg)

## Tell him apart

A turquoise spade blade that stands above everybody's head, and a turquoise bucket with teeth. **Draw him 1.1 times as big**, the hotel at its real size. In a crowd of 80 on the coast, blade and bucket are clear at 50 m, and so is the word HOTEL at about 43 m.

![Crowd of 80. He is at 12, 20, 36 and twice at 50 m, the hotel is on the left](renders/crowd.jpg)

## Files

| File | What is in it |
|---|---|
| `builder-coast.blend`, `-desert`, `-dam` | `builder_LOD0` to `_LOD3` with spade and bucket, the crowd's skeleton `surfer-crowd`, his 8 clips |
| `hotel-coast.blend`, `-desert`, `-dam` | `hotel_heap`, `hotel_half`, `hotel_open` and `hotel_rubble`, each `_LOD0` to `_LOD2`, the skeleton `hotel`, its 8 clips |
| `icons/sandcastle-builder.png` | 512 px, in the style of the others |

Mesh names, bones and clips are the same in all three places.

| Triangles, the highest of the three places | LOD0 | LOD1 | LOD2 | LOD3 | Limit |
|---|---:|---:|---:|---:|---|
| Builder with spade and bucket | 12,438 | 4,986 | 1,594 | 648 | 14,000 / 5,000 / 1,700 / 670 |
| Hotel, open | 3,496 | 1,177 | 396 | | 3,500 / 1,200 / 400 |
| Hotel, half built | 2,364 | 909 | 385 | | |
| Heap | 830 | 368 | 113 | | |
| Rubble | 858 | 242 | 67 | | |

He and the hotel share one material, `M_SandcastleBuilder`, with one 2048 colour picture and one 2048 roughness/metal picture for each place: `source/maps/SandcastleBuilder_Coast.png`, `_Desert`, `_Dam`, and the same with `_ORM` (green is roughness, blue is metal).

## For the game

![Heap, half built, open, rubble](renders/stages.jpg)

### The hotel

6 × 6 m, 4.5 m high. Its origin is on the ground in the middle. There is a door on every side, 1.2 m wide and 1.42 m high, so a small surfer fits. **No collision**, except the test if a car touches it. It should feel like sand.

1. **`hotel_heap`** as soon as he begins to dig, then **`hotel_half`**. Swap when the sand lands (see `Build_Dig`), with a puff of sand.
2. **`hotel_open`** with `Hotel_Rise`, then `Hotel_Open` as a loop.
3. **Guests** start 1.4 m from the middle, inside a door, and run straight out: directions −Y, +X, +Y, −X. Play `Hotel_Guest` each time one leaves.
4. **A car touches it:** `Hotel_Break_…` on `hotel_open`, and draw `hotel_rubble` with the same clip and frame. Its bone lets it grow out of the ground. After the last frame, hide `hotel_open` and leave `hotel_rubble` in its rest pose.

| Clip | Frames | When |
|---|---:|---|
| `Hotel_Rise` | 31 | Once. Walls, towers, keep, top, then the signs drop into place |
| `Hotel_Open` | 61 | Loop. It breathes a little, and the flags wave |
| `Hotel_Guest` | 16 | Once, when a guest leaves. The hotel is squeezed like a tube |
| `Hotel_Flag` | 81 | Once, together with his `Build_Proud`, same frame |
| `Hotel_Break_Front`, `_Left`, `_Back`, `_Right` | 61 | Once. 14 pieces and the little flag. **The name says where the pieces fly to**, so take the one closest to the way the car is driving. Front is −Y, Left is +X. The first piece leaves on frame 2 |

The brief asked for one clip for the collapse. There are four because the pieces should always fly ahead of the car.

### The builder

| Clip | Frames | When |
|---|---:|---|
| `Build_Run` | 19 | Loop, 4 m/s |
| `Build_Dig` | 61 | Loop. The sand leaves the spade on frames 12, 26 and 40. He pats the wall on 49 and 57 |
| `Build_Proud` | 81 | Once. Spade planted on frame 9, hands on hips, straightens the little flag from 38 to 58 |
| `Build_Cry` | 91 | His hotel breaks. On his knees from frame 40. Repeat 61 to 91 as long as you like |
| `Build_Attack` | 41 | Once. The spade lands flat on frame 19, 2.4 m in front of him |
| `Build_Hit_A`, `_B` | 10 | A small hit. A begins on frame 1 of the run, B on frame 10 |
| `Build_Down` | 81 | Beaten. The spade hits the bucket on frame 28, he lies from about frame 62 |

- **For `Build_Proud` he stands at (1.13, −3.45) from the middle of the hotel, looking at it** (turned by 180°). Then his hand meets the little flag at (1.48, −2.90). Everywhere else he can stand where he likes.
- The spade hangs on the bone `board`, so hiding the board hides the spade.
- **Take his skeleton from his own file.** The bones have the crowd's names, parents and rest pose, but `neck` and `head` are not glued to the bone before them. The bucket follows `head` for nine tenths and `neck` for one tenth, and nothing else follows `neck`. That is how the bucket can hop and slip over his face without an extra bone. On a skeleton with glued bones, Blender ignores that movement. `bake_crowd.py` reads the finished movement, so it needs no change for this.
- **`LOOPS` in `bake_crowd.py`** needs `Build_Run`, `Build_Dig` and `Hotel_Open`.

![Dig, proud, attack, cry, down](renders/moves.jpg)
![Hotel_Break_Left on frames 5, 12 and 20](renders/break.jpg)

### Lines for the F1 menu

Spawn a builder. Build a hotel at once. Seconds until it opens. Seconds between guests. Guests per hotel. Size of the builder. Break the hotel now.

## Close-ups

![Face](renders/face.jpg)
![Hotel and flag](renders/hotel.jpg)
![Door](renders/door.jpg)
![Sign](renders/sign.jpg)

More in [renders](renders): `builder`, `back`, `desert-him`, `dam-him`, `desert-hotel`, `dam-hotel`.

## Checked

- All six files were exported as GLB and loaded again: triangles, bones, clips and poses match, the loops close, no point follows more than three bones (`check.py`).
- 47 clips of the crowd and the weapons were played on him (`check_weapons.py`). The bucket moves at most 7 cm against his head. `Surfer_Flushed` and `Surfer_Bonked` hold his head up to 16 cm away from where the crowd's skeleton has it, if you play them in his Blender file, because of the loose neck. The movement baked from the weapons' own files is not affected.
- **Not tested in Unreal.**

## Known limits

- The [concept picture](../concepts/enemies/sandcastle-builder.jpg) came when he was finished. He follows the written brief, which has a turquoise bucket and spade, a mustache and pulled-up trunks. The picture has a red bucket, a yellow spade, a full beard and a porter's jacket. The hotels are close to each other.
- His face is painted and can't move. Tears, puffs of sand and the spray when it breaks need effects in the game.
- While the pieces of the hotel land, they sink into the ground and shrink. On a steep slope you may see them hover for a moment.
- The far versions of the hotel signs have no back.
- The crowd test was only drawn on the coast.

## Rebuild

From `source/`, with Blender 5.3.1 as a Python module. GLBs are not in git. The scripts read `new-enemies`, the crowd, the maps and the small surfers, and never change them.

```sh
python paint.py                                      # the pictures
python build.py -- builder coast                     # or hotel, and desert or dam: .blend, and .glb in work
python check.py -- builder coast
python check_weapons.py
python shot.py -- opening 100 40                     # or smash, far. shot_map.py: desert, dam
python studio.py -- face 100 40                      # and all other pictures on a plain background, and icon
python finish_icon.py && python jpg.py
```

`builder.py` has the figure, `hotel.py` the hotel and its clips, `moves.py` his movements. `view.py` and `view_hotel.py` are for quick looks.
