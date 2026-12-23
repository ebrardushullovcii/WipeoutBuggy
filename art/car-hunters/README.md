# Wipeout Buggy · Car hunters for the desert and the dam

![A pack on Redwater, beside two surfers of the desert crowd](renders/pack-desert.jpg)
![A pack at the dam, beside two surfers of the dam's crowd](renders/pack-dam.jpg)

The goose knight from [../more-enemies](../more-enemies/README.md), dressed for the second and the third map. Same body, same 28 bones, same clips. The game only swaps the mesh and the picture. There is also a new, very light goose for far away, on all three maps, because they come in big packs.

| | The joke | Size W × L × H | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|---|
| `car-hunter-desert` | **The rental place was out of camels.** Two humps are strapped to the goose, with camel ears and a blanket that says CAMEL. The knight wears an old striped bathing suit and a flower pot, cactus included. His lance is a rattlesnake, fast asleep. The egg has two humps | 4.3 × 4.6 × 3.2 m | 7,289 / 3,526 / 964 / 364 |
| `car-hunter-dam` | **Dressed from somebody's front hall.** Mailbox on his head (NO JUNK MAIL, and on the door: YOU'VE GOT GEESE), postman's jacket, a rolled-up hall carpet as a lance and a doormat as a saddle (GO AWAY). The goose wears the wreath from the door and red rubber boots. The egg is stamped FRAGILE | 4.3 × 4.4 × 2.9 m | 7,260 / 3,529 / 964 / 357 |
| `car-hunter-coast-lod3` | Only the lightest mesh, for the finished goose of the coast | as on the coast | 337 |
| Coast goose, to compare | | 4.3 × 4.4 × 2.9 m | 7,290 / 3,600 / 1,195 |
| Basic surfer, to compare | | | 11,860 / 3,998 / 1,198 / 364 |

Close: [desert goose](renders/car-hunter-desert.jpg), [from behind](renders/car-hunter-desert-back.jpg), [knight](renders/car-hunter-desert-knight.jpg), [humps and blanket](renders/car-hunter-desert-humps.jpg), [snake](renders/car-hunter-desert-snake.jpg), [egg](renders/car-hunter-desert-egg.jpg) · [dam goose](renders/car-hunter-dam.jpg), [from behind](renders/car-hunter-dam-back.jpg), [knight](renders/car-hunter-dam-knight.jpg), [doormat](renders/car-hunter-dam-doormat.jpg), [carpet](renders/car-hunter-dam-carpet.jpg), [wreath](renders/car-hunter-dam-wreath.jpg), [boots](renders/car-hunter-dam-boots.jpg), [egg](renders/car-hunter-dam-egg.jpg).

**From far away:** a big white goose with dark wing tips, as on the coast. In the desert with a tall turquoise and green hat and a yellow snake, at the dam with a blue box, a red flag and red boots.

One unit is one metre, Z is up and **forward is −Y**. The origin is on the ground, under the goose, as on the coast. In the GLB, up is +Y and forward is +Z.

## Files

- `car-hunter-desert.blend` and `car-hunter-dam.blend` have `car-hunter_LOD0` to `_LOD3` on the skeleton `car-hunter`, with all clips. **Names of meshes, bones and clips are the same as on the coast.** Only `_LOD3` is new.
- `car-hunter-coast-lod3.blend` has `car-hunter_LOD3` on the same skeleton, without clips. It uses the finished goose's own picture.
- One material each, with a colour picture (2048) and a roughness/metal picture (1024), both packed. All four meshes of a goose share them.
- GLBs are not in git: `python source/export.py -- desert dam coast`. That gives `car-hunter-<place>.glb` with every clip, `-lod1.glb`, `-lod2.glb` and `-lod3.glb`.

## Clips, 30 fps

Appended from the coast, not made again: Run 12 (loop), Attack 24, Hit 12, Wipeout 66. The knight lands on his head on frame 22 of Wipeout and the egg comes on frame 46. Distances and moments are in [../more-enemies](../more-enemies/README.md).

## For the game

- **Swap by map:** desert mesh and picture in the desert, dam mesh and picture at the dam.
- **Use LOD3 in packs.** In the pictures the meshes change at 18, 32 and 45 m, so every goose beyond 45 m is LOD3, with 364 triangles or less. Before, the lightest goose had 1,195, three times a basic surfer.
- Leave humps, hat, snake, mailbox, flag, carpet, wreath and tassels out of the collision, so the hit shape stays the coast's.
- The cactus is 0.3 m taller than the coast's bucket.
- **F1 menu:** a line that spawns a pack of these geese, with the outfit (coast, desert, dam), the size of the pack and the distance where each LOD starts.

## Checked

- `check.py`: every bone is where it is on the coast in every frame of every clip. Names and limits match, at most 3 bones move a point, and the GLBs, loaded again, match the .blend files.
- The knight sits as on the coast, but his legs hang outside the cloth. The coast lets his feet sit in the feathers.
- `poke.py` played every frame of every clip and measured the gear against goose, knight and wings. While running and attacking nothing goes through anything that you would see. What remains:
  - At the very end of Hit, the snake passes through the front hump for a moment while it comes down.
  - In Hit, a wing brushes the hat or the mailbox, up to 19 cm.
  - In Wipeout the knight lands on his head, so cactus and mailbox flag end up in the ground, and snake and carpet go into the goose while it rolls over.
- Unreal is not tested yet.

## Weak spots

- CAMEL and GO AWAY are on the goose's flanks. Wings and knees cover part of the letters while it runs, and from straight ahead you can't read them.
- LOD3 borrows its colours from the big picture, so hat, snake and cloth are plain colours there, without letters.
- At LOD2 the two letters in the mailbox can disappear, because one side is all that is left of them.

## Rebuild

```sh
python source/flat_paint.py                # cloth, letters, snake skin. Needs Pillow and NumPy
python source/make.py -- desert            # or dam, coast. Shapes, baked picture, LODs, .blend. 2 to 3 minutes on 4 cores
python source/export.py -- desert dam coast
python source/check.py -- desert           # or dam, coast
python source/poke.py -- desert            # or dam
python source/view.py -- out.png 9.5 30 8 1.5 desert:Run:5 dam:Attack:12:1      # a quick look at the finished files
DAM=../map-dam/map-dam.blend python source/shots.py -- dam 100 40               # or desert, close desert, close dam
```

They run with the `bpy` module of Blender 5.3.1, or with `blender -b -P`. `geese.py` has the gear. Everything else comes from the coast's scripts and files, which `base.py` loads with a few lines swapped and never changes.
