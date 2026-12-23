# Wipeout Buggy · The worried mum

Nobody surfs without armbands. She runs along with the wave and dresses the surfers nearest to her: first water wings, then a pot. So you get her first. On the crowd's own body and 21 bones, for all three maps. One unit is one metre, Z is up, everything faces −Y, **30 fps like the crowd**. No downloaded models or generated images were used.

![She claps a pot onto Finn, the others have had their turn](renders/dress.jpg)
![At the dam, with rain hat, raincoat and thermos](renders/dam.jpg)

## The jokes

- **The bag says JUST IN CASE.** It is nearly as big as she is and holds water wings, a cooking pot and a towel. In the desert there is also a bottle of sun cream as big as an arm, at the dam a tartan thermos.
- **She means it kindly.** Worried brows, half-moon reading glasses on a chain, a whistle, slippers with a pompom, and a tissue always ready in her hand.
- **She spits on the tissue** and wipes the face of whoever stands there. Everybody knows this. Nobody wants it.
- **In the end the bag tips over her.** She sits there with water wings on her arms, the pot on her hat and the towel around her neck, and waves her tissue like a white flag.

## Tell her apart

| Map | What sticks out of the crowd |
|---|---|
| Coast | A yellow sun hat with a white rim, 2.2 m wide, and a turquoise and white bag |
| Desert | The same hat in light turquoise, navy swimsuit, navy bag |
| Dam | A light blue rain hat of the same size, pink raincoat with dots, blue bag |

**Draw her 1.25 times as big**, with everything she carries. Then the hat is 2.2 m wide. She has no noodles, so nobody takes her for a tough surfer. In the crowd picture she runs at 23, 38, 50 and 61 m down the road among 80 surfers.

![About 80 surfers, the mums between them](renders/crowd.jpg)
![Redwater](renders/desert.jpg)
![Coast, desert, dam](renders/three-looks.jpg)

## Files

| File | What is in it |
|---|---|
| `worried-mum.blend` | Coast. All meshes below and all six clips |
| `worried-mum-desert.blend`, `worried-mum-dam.blend` | The same names, bones and clips, other colours and other things in the bag |
| `icons/worried-mum.png` | 512 × 512, transparent, with the edge of the other enemies |

| Mesh, each `_LOD0` to `_LOD3` | What it is |
|---|---|
| `surfer-mum` | She, hat and empty bag. The bag hangs on the bone `board` |
| `mum-stuff` | What is in the bag. Always with her until she is beaten |
| `mum-holds-wings`, `mum-holds-pot` | What she has in her hand while she dresses somebody |
| `mum-wears` | Everything from the bag, on her. Only in `Mum_Down` |
| `gear-wings`, `gear-pot` | Water wings and a pot for anybody on these bones, see below |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Budget | 14,000 | 5,000 | 1,700 | 670 |
| Mum with full bag, coast | 13,912 | 4,716 | 1,496 | 641 |
| Mum with full bag, desert | 13,838 | 4,700 | 1,599 | 661 |
| Mum with full bag, dam | 13,726 | 4,933 | 1,550 | 596 |
| For a second: wings in her hand, coast | 652 | 320 | 88 | 88 |
| For a second: pot in her hand, coast | 654 | 291 | 131 | 45 |
| Once: everything on her, coast | 1,642 | 715 | 287 | 133 |
| `gear-wings` on a surfer, coast | 652 | 320 | 88 | 88 |
| `gear-pot` on a surfer, coast | 1,034 | 443 | 131 | 45 |

The things in her hand and on her come on top of the budget while they show. At the dam they have up to 300 triangles more on LOD0 and LOD1. Each file has one material with one 2048 colour picture and one 2048 roughness/metal picture.

## For the game

| Clip | Frames | When |
|---|---:|---|
| `Mum_Run` | 13, loop | Instead of Run. Quick small steps |
| `Mum_Hit` | 13 | A small hit. Begins and ends on frame 1 of the run, she keeps running |
| `Mum_Dress` | 45 | Every 5 s. **The gear appears on the surfers on frame 34**, when she claps it on |
| `Mum_Spit` | 55 | Now and then, when she stands next to somebody. Wipes from frame 28 to 46 |
| `Mum_Attack` | 41 | Swings the bag, hits on frame 19 |
| `Mum_Down` | 77 | Beaten. The bag is over her on frame 25, she sits up and waves the tissue from frame 55 |

**When to show what**

- `Mum_Dress`: show `mum-holds-wings` or `mum-holds-pot` from frame 13 to frame 34, whichever the surfer gets next. On frame 34 hide it and show the gear on the surfers.
- She claps it down about 1.45 m in front of her, a little to her right, 1.8 m above the ground. If one of the three stands there, it looks right. For the others the gear simply appears.
- `Mum_Down`: on frame 25 hide `mum-stuff` and show `mum-wears`. It hangs on her bones.
- **When she loses her bag:** hide what hangs on `board`, as for the boards, and hide `mum-stuff`. No gear for 5 s, as in the plan. The bag is part of `surfer-mum`, so it goes by scaling the bone `board` to zero.
- **Normal surfers wear what they already have:** `tough1` and `tough2-<look>` from [../new-enemies](../new-enemies). `gear-wings` and `gear-pot` are plain armbands and a plain pot for everyone else on these bones, for example the other new enemies. Draw them with the wearer's bones, frame and size. One pot fits all six looks on all three maps. June's bun and umbrella, the rooster and some hats poke through it on purpose.

**For the F1 menu**, on the page with the enemies: a button "Worried mum here", one line each for her size (1.25), how often she dresses (5 s), how far (12 m) and how many (3), and a button for each clip.

## Checked

- Every GLB was loaded again on all three maps: meshes, bones, weights and poses match the .blend, and the loops close.
- The skeleton is the same as the crowd's, bone for bone.
- The wings and the pot were looked at on all 18 looks of the crowd.
- The crowd's own 11 clips play on her too. Hits and wipeouts were looked at in a few frames.
- **Not tested in Unreal.**

## Known limits

- **At the dam, the hem of the raincoat goes up to 23 cm into the ground** while she drops onto her bottom in `Mum_Down`.
- In the crowd's wipeouts the hat brim dips up to 54 cm into the sand for a moment, and the bag up to 26 cm in `Ride`. In her own clips, apart from the raincoat, nothing goes deeper than 6 cm.
- The curls and the bead chain have corners when you look from very close. The hat and the bag got the triangles.
- In the evening light of the desert, the shaded underside of the hat turns dark green. The top stays turquoise.
- The face is fixed, so she smiles while she worries.
- Hat and bag are wide. When surfers run close to her, they pass through the brim.
- The spit is only a movement. A small splash would help.

## Pictures

| | |
|---|---|
| ![Face](renders/face.jpg) | ![Hat](renders/hat.jpg) |
| ![Bag](renders/bag.jpg) | ![Slippers](renders/slippers.jpg) |
| ![Sun cream in the desert](renders/desert-face-and-cream.jpg) | ![Raincoat at the dam](renders/dam-raincoat.jpg) |
| ![Bag at the dam](renders/dam-bag.jpg) | ![The tissue](renders/spit.jpg) |
| ![The bag as a weapon](renders/handbag.jpg) | ![Beaten](renders/beaten.jpg) |

![Wings and pot on the coast](renders/gear-coast.jpg)
![Wings and pot at the dam](renders/gear-dam.jpg)

## Rebuild

From `source/`, with Python 3.13 and `bpy` 5.3.1, Pillow and NumPy. In Blender, use `blender -b -P <script> --` instead of `python <script> --`. GLBs are not in git.

```sh
python mum_paint.py                # the pictures in maps/
python build.py -- coast           # or desert, dam: .blend and .glb
python check.py -- coast           # or desert, dam
python close.py -- face 100 32     # close-ups, the list is in the file
python shot.py -- dress 100 32     # or crowd: on the coast map
python shot_away.py -- dam 100 32  # or desert: on that map, with its crowd
python close.py -- icon 100 32 && python icon.py
```

`mum.py` has her, the bag and the gear, `moves.py` the movements, `regions.py` the colours. The scripts read the crowd, the maps and the building kit of `../new-enemies` and never change them.
