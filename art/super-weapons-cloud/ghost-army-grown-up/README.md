# Wipeout Buggy · The Grown-Up, the big show of Ghost army

An addition to the finished super weapon **Ghost army** in [`super-weapons`](../../super-weapons/README.md). Nothing there changes: the six prams, their clips, the pacifiers, the words and the night shift on your car all stay as they are.

**Why.** The evolutions of its two parents already show small ghosts under sheets (Spare Sheets) and babies who get out (Day Out). The merge needs something that neither of them has.

**The joke.** How do six babies become one really scary ghost? They climb on each other's shoulders under one giant patchwork quilt, sewn from all six of their blankies, and put on a bowler hat, a tie and a stuck-on moustache. Nobody will ever know. BOO! Then one of them notices how high up he is. Six pairs of eyes open all over the quilt, the moustache comes off, everybody cries, the quilt flies away like a balloon that somebody let go of, and six prams shoot out in all directions.

Whoever was close is a baby again himself, wrapped up to the chin in a blankie, with a pacifier in his mouth.

| BOO! | HOO! |
|---|---|
| ![BOO](renders/boo.jpg) | ![HOO](renders/hoo.jpg) |

| Before: the six prams | Now, for a few seconds: the Grown-Up |
|---|---|
| ![Before](renders/before.jpg) | ![Now](renders/now.jpg) |

| Front | Back | The disguise |
|---|---|---|
| ![Front](renders/front.jpg) | ![Back](renders/back.jpg) | ![The disguise](renders/disguise.jpg) |
| **All six awake** | **The burst** | **What's left of the surfers** |
| ![Crying](renders/crying.jpg) | ![The burst](renders/burst.jpg) | ![Wrapped surfers](renders/wrapped-surfers.jpg) |

| 60 m away, lightest version | 100 m away, lightest version |
|---|---|
| ![60 m](renders/far-60m.jpg) | ![100 m](renders/far-100m.jpg) |

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z.

## Pieces

All clips run at 30 fps and stay in place. Loops end on a copy of frame 1.

| Piece | What | Size, m | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `GrownUp` | Three meshes on one skeleton, always shown together: `Quilt`, `Faces` and `GrownUp_Prams` with all six babies | 17.7 × 13.3 × 18.5, up to 22.4 tall at BOO! | On the ground, middle of the six prams | 39,151 / 16,176 / 5,991 | 59 |
| `Extra_Swaddle_1` to `_6` | The wrap for a surfer, one for each blankie, in `surfer-swaddled.blend` | | On the surfer's own skeleton | 1,912 / 340 / – | |

| Clip | Frames | |
|---|---:|---|
| `GrownUp_Appear` | 37, once | Six prams race in from a ring of 12.5 m, the quilt comes down on them around frame 17, and the pile stands up. Hat and moustache land around frame 31 |
| `GrownUp_March` | 37, loop | Walks with great dignity. Every storey sways a little later than the one below. The wheels turn once, so move him about 1.2 m per loop, or play it faster |
| `GrownUp_BooHoo` | 55, loop | Exactly three beats of 0.6 s. BOO! hits on frame 13. The eyes open one after the other from frame 18, all six cry from frame 34 to 48. Ends where it starts, so it can follow `March` or repeat |
| `GrownUp_Burst` | 41, once | Everybody cries, he sags, and on frame 15 it bursts. From frame 31 the six prams stand in a ring of 12.5 m, facing outwards |
| `Surfer_SwaddleHop` | 17, loop | Hops along in the wrap, sucking on the pacifier |
| `Surfer_SwaddleRock` | 37, loop | Lies on his back, rocks from side to side, and nobody comes |

The clips follow each other without a jump (checked, 0.0000 m difference): `Appear`, then `March` and `BooHoo` as often as you like, then `Burst`. In seconds, that is 1.2, 1.2, 1.8 and 1.3, together 5.5. `March` has no end, so he can also walk around for as long as you like, for example 10 loops for 12 seconds.

**A point for shots.** The bone `shot` sits on the front of the quilt at chest height, about 9.8 m up and 4 m in front of the middle. It carries no mesh. It moves with him, so anything that should fly out from under the quilt can start there.

**Lighter versions.** The .blend holds them as `Quilt_LOD1`, `Faces_LOD1`, `GrownUp_Prams_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes them as `grown-up-lod1.glb` and `-lod2.glb`.

## In the game

- **It is a show, not a new weapon.** Damage, radius and timing stay what the tables say. While he is out, the six prams are inside him, so hide all six `GhostPram`. How often he comes and what he hits is open. A suggestion to start from: every 10 to 12 seconds, for 5.5 seconds, with each clip once.
- **Where.** Anywhere on the map, he needs nothing but flat enough ground, and he isn't tied to the car or its track. Two ideas: **in front of the car**, on the thickest crowd 20 to 30 m ahead, so that the merged weapon is in the middle of the picture. Or **on the other side of the water tank**, as a guard for the side where the car is not. Then loop `March` for as long as he stands guard. Turn his −Y towards the camera where you can, that is where all the faces are, and tilt him with the ground.
- **From far away** he still reads well, see the pictures above. Both show the lightest version.
- **In.** Play `Ghost_Vanish` on the six prams, wherever they are, and start `GrownUp_Appear` at the same moment.
- **Out.** On the last frame of `GrownUp_Burst`, put the six `GhostPram` where the bones `pram_1` to `pram_6` are, and start `Ghost_Appear` on frame 8. By then the prams are at full size and only the blankies still come down. The prams have the same size and paint, so nobody sees the swap. Then let them go back to where they usually drive.
- **The words.** Put `BooHoo` next to him at 1.35 times its size and play `BooHoo_Pop` at 0.4 of its speed, started together with `GrownUp_BooHoo`. Scale its bone `ring` to 0, he brings his own tears.
- **How far things reach.** The hem is about 7.5 m from the middle, the tears land 12 to 16 m out, and the prams of the burst stop 12.5 m out. The word ring of `BooHoo` is made for 16 m, the radius in the table.
- **Surfers.** From frame 13 of `BooHoo`, whoever is hit gets a hop into the air with one turn, the wrap and one of the two clips. About one in three lying down looks right. Hide the board. Every wrapped surfer is a normal surfer with a second mesh, on his own root. He can be placed, moved, turned and rolled on his own, also as a prop for another effect. Six wraps are there so that neighbours differ. The wrap covers arms and legs of all six looks, and the pacifier covers the grin. The tower breaker, car hunter, kite surfer, small surfers and crowd carrier have other skeletons, so they play what they play today.
- **The babies** inside are the first six. Under the quilt nobody can tell, but they are in view for a moment in `Appear` and `Burst`, so a player with Speed Trap or Flume of Doom sees the wrong ones for about half a second.
- **How many triangles.** He is as expensive as the six prams he replaces: full up to 25 m, LOD1 up to 50 m, then LOD2. Use the full wrap for the nearest ten surfers, then `_LOD1`. This is a suggestion, not measured in Unreal.
- **Sound.** The finished sounds fit: `army_start` on frame 1 of `Appear`, `army_boohoo` lower and slower for `BooHoo`, `army_end` on `Burst`. New ones would be better for the hat, the moustache coming off and the quilt flying away.
- **F1 menu.** Useful lines: send him now, how often he comes, how far ahead, his size, and how close surfers have to be to get wrapped up.

## Materials

`M_Super3_Paint` and `M_Super3_Glow` with the maps that Ghost army and Storm grid already share. **There is no new texture to load.** `M_Surfer` is the surfers' own material.

## Checks and rebuild

`verify.py` and `verify_surfers.py` import each GLB again and compare triangles, materials, weights and every clip with the .blend. All passed, with 0.0000 m difference. Every clip was looked at as a row of pictures. **Unreal is not tested yet**, and there are no collision shapes.

Built with the bpy module, without a graphics card. `run.py` runs the scripts here and the shared ones in `super-weapons/source` with this folder as their root, and changes nothing there. It works with Blender too. Set `CPU=0` to use the graphics card.

```sh
pip install bpy==5.3.1 pillow numpy       # Python 3.13
python source/run.py package.py grown-up              # the .blend and three .glb files
python source/run.py surfer_swaddled.py               # surfer-swaddled
python source/run.py verify.py none grown-up
python source/run.py verify_surfers.py
python source/run.py shot.py grown-up 100 40 work     # WHEN=boo for the other moment
python source/run.py shot.py grown-up-film 60 10 work # the whole show, pictures into work/film
python source/run.py portrait.py 1800 40 work/full "name|file|mesh[+mesh]|clip|frame|azimuth|height"   # single pieces
```

## Known limits

- The quilt is one piece of cloth on a few bones. It follows the pile, but it has no folds of its own when he turns.
- Very close up, the hat shows its flat faces, and the handles of the rear prams poke a little through the back of the hem.
- The tears are solid arcs that grow and shrink. They don't flow.
- In `Appear` and `Burst` the quilt passes through the arms and heads of the babies for a few frames.
- He covers a lot of the road for 5 seconds. If that hides too much while driving, bring him in farther away before making him smaller.
