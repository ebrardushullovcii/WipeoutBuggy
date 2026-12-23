# Wipeout Buggy · The crowd loots the drowned town

![The six on the dam. The sign behind them means them](renders/lineup.jpg)

The six surfers from [../crowd](../crowd/README.md), dressed for the third map, the giant dam. Same people, same body, same skeleton and the same 11 clips. The game only swaps the mesh and the picture.

**The joke.** In the desert they packed all the wrong things. This time they packed nothing. The lake is gone, the drowned town is open, so everybody grabbed a hat and something flat from a different room.

| Look | On their head | What they ride | From | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|---|---|
| `surfer-kip` | A plunger, to fix the plughole himself, and a clothes peg against the smell | The NO SURFING sign. He hasn't read it | the dam | 12,736 / 3,990 / 1,300 / 394 |
| `surfer-coco` | The lampshade of a standard lamp, with fringe and pull switch. Her swimsuit is the wallpaper | The piano | the living room | 13,711 / 3,995 / 1,100 / 370 |
| `surfer-finn` | A shower cap, still full of shampoo, and a towel. Somebody told him it's a giant bathtub | The toilet door | the bathroom | 10,797 / 4,000 / 1,217 / 401 |
| `surfer-luna` | A colander, because every helmet should have drainage. Yesterday's spaghetti is still in it | The chopping board, with breakfast | the kitchen | 12,064 / 3,997 / 1,184 / 382 |
| `surfer-bo` | Everybody told him to wear a bucket hat | The wet floor sign | the broom cupboard | 10,696 / 4,000 / 1,074 / 332 |
| `surfer-june` | The weather vane, the only thing that still stuck out of the water, and a doily | The grandfather clock | the hall and the roof | 12,082 / 3,992 / 1,197 / 373 |

All six together have 1.4% more triangles than the desert crowd. Skin, hair and faces are the same pictures as on the coast. Each one has a hat shape and a board of their own, so they stay apart on jade lake floor and on gold meadows.

![A hundred of them in the sunken town, from the driver's seat](renders/driver.jpg)

More: [behind the car](renders/chase.jpg), [the desert crowd in the same spot](renders/desert-in-the-same-spot.jpg), [all six up close](renders/close-ups.jpg), [the backs of the boards](renders/board-backs.jpg), before and after they got one.

## For the game

- `surfer-dam.glb` holds 24 meshes named `surfer-<look>_LOD0` to `_LOD3`, the same names as on the coast and in the desert, one skeleton with the same 21 bones, **one material for everybody** and the 11 clips. GLBs are not in git: `blender -b -P source/export.py` writes it.
- One 4096 colour picture and one 2048 roughness/metal picture, laid out exactly like the desert ones. The original surfer's own picture sits in the top left quarter, copied pixel for pixel.
- Distances, spawning, speed, strength and collision stay as described for the coast crowd. Leave everything on their heads out of the collision.
- The boards are as long as the surfboards and up to 2 cm narrower on each side where the hand holds them, so every grip and every clip still fits.
- The boards have a back of their own at all four distances: the sign's post, the piano's lid, the door's braces and plain wood. So no mirrored writing and no breakfast on the wrong side.

## Checked

- The original surfer's body moves exactly as in `../animated/surfer.blend`. Bones and clips are the same as on the coast.
- The GLB was loaded again: meshes, triangles, bones and clips match, and poses are the same.
- `poke.py` played every frame of all 11 clips, and the numbers were compared with the desert crowd. Everything new that touches:
  - Raised hands brush Bo's bucket and Kip's plunger while they attack, up to 3 cm, and Finn's cap in the wipeouts, as they do with hair and hats on the other maps. For one wipeout the script reads 26 cm on Finn. Pictures from four sides show nothing coming through, his hands only cover his face.
  - Bo's chin strap presses up to 4 cm into his chest for 5 frames when he gets up, and Finn's hair or cap up to 2 cm into his towel while he slides.
  - Luna's colander touches the chopping board, up to 3 cm, for 3 frames of a run and 2 frames of a hit.
  - Bo's sign presses up to 5 cm into his arms while he cheers. The desert board does the same, up to 3 cm.
  - The piano and the sign press up to 2 cm into a leg, for a few frames of the run and of one wipeout.
- Unreal is not tested yet.
- Weak spots: at the farthest distance June's rooster is only a small dark V. From straight ahead, Kip's quiff hides half of his plunger.

## Rebuild

```sh
python source/dam_paint.py          # pictures, needs Pillow and NumPy
blender -b -P source/build.py       # surfer-dam.blend, about two seconds
blender -b -P source/export.py
blender -b -P source/check.py
blender -b -P source/poke.py -- kip,coco,finn,luna,bo,june
blender -b -P source/shots.py -- lineup 100 40      # or desert, driver, chase
blender -b -P source/portraits.py
```

The pictures need `../../map-dam/work/corner.blend`, the finished corner of the dam, which `../../map-dam/source/look.py` writes. Everything else works without it.

`gear.py` has the hats, the hair that shows under them and the boards. `layout.py` has the same places in the picture as the desert crowd. Everything else comes from `../crowd/source`, which is only read. `borrow.py` runs the coast crowd's export and checks on these files.
