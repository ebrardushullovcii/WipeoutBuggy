# Wipeout Buggy · The crowd is on a cruise

![The six on the Unsinkable IX](renders/lineup.jpg)

The six surfers from [../crowd](../crowd/README.md), dressed for the cruise ship. Same people, same body, same skeleton and the same 11 clips. The game only swaps the mesh and the picture.

**The joke.** Everything on the ship is included, so they took it with them. Each one wears one part of the holiday and rides on the furniture of the same deck.

| Look | What they wear | What they ride | From | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|---|---|
| `surfer-kip` | His life vest, as trousers. It said "put it on", but not where | A cabin door, 1313, CREW ONLY. The DO NOT DISTURB sign is still on it | the crew deck | 14,176 / 3,998 / 1,244 / 406 |
| `surfer-coco` | A towel as a turban, with the cucumber slices still on it | The massage table | the spa | 9,764 / 3,999 / 1,096 / 334 |
| `surfer-finn` | An all-inclusive band on every arm and leg, and a napkin | The buffet table. ALL YOU CAN EAT, and he can | the restaurant | 12,446 / 3,997 / 1,435 / 363 |
| `surfer-luna` | A bathrobe and a sleep mask. Nobody told her that the holiday has started | Her breakfast, on its silver tray, for room 7 | the cabins | 12,536 / 3,994 / 1,354 / 400 |
| `surfer-bo` | A chef's hat | The baking tray. One croissant is missing | the galley | 11,676 / 4,000 / 1,088 / 352 |
| `surfer-june` | The ballroom's chandelier and all her sequins | The band's xylophone. The band is still looking for it | the ballroom | 13,681 / 3,999 / 1,131 / 330 |

All six together have 1.12 times the triangles of the coast's crowd. Skin, hair and faces are the same pictures as on the coast. Each one has a hat shape and a board of their own.

More: [from behind](renders/from-behind.jpg), [the faces](renders/close-ups.jpg).

## For the game

- `Game/Tools/clothes.py` has the line `surfer-ship`. In the game the meshes are `KipShip_0` to `JuneShip_3`, all with the paint `MI_KipShip`, and the far ones with `MI_KipShip_Far`. The code finds them by their name.
- `surfer-ship.blend` holds 24 meshes named `surfer-<look>_LOD0` to `_LOD3`, the same names as on the coast, one skeleton with the same 21 bones, **one material for everybody** and the 11 clips.
- One 4096 colour picture and one 2048 roughness/metal picture, laid out like the ones of the desert and the dam.
- The boards are as long as the surfboards and not wider where the hand holds them, so every grip and every clip still fits. They have a back of their own at all four distances.

## Checked

- The GLB was loaded again: meshes, triangles, bones and clips match the coast's, and poses are the same.
- Imported with Unreal 5.9: 24 meshes, one picture, two paints.
- `poke.py` played every frame of all 11 clips. No board touches a face. What touches more than on the coast:
  - Coco's turban dips up to 8 cm into the massage table for 4 frames of the run.
  - Raised hands brush Bo's hat, and his hat the tray, up to 4 cm. June's shade touches the xylophone up to 5 cm.
  - Finn's board presses up to 13 cm into his arms in one frame while he stands.
- Weak spot: on the far versions the croissants and the cucumbers are only spots of color.

## Rebuild

```sh
python source/ship_paint.py         # pictures, needs Pillow and NumPy
blender -b -P source/build.py       # surfer-ship.blend
blender -b -P source/export.py
blender -b -P source/check.py
blender -b -P source/poke.py -- kip,coco,finn,luna,bo,june
blender -b -P source/view.py -- Idle 1 front,back,face 0 700      # DEV=CPU without a graphics card
```

`gear.py` has the hats, the clothes and the boards, `layout.py` the places in the picture. Everything else comes from `../crowd/source`, which is only read. `borrow.py` runs the coast crowd's export and checks on these files.
