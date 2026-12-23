# Wipeout Buggy · Rubber surfer, leader and tough gear for the dam

![A surfer of the dam's crowd, both steps of tough gear, the rubber surfer and the leader](renders/lineup.jpg)
![A wave seen from behind the car, with special surfers from 14 to 60 metres](renders/chase.jpg)

The special surfers from [../new-enemies](../new-enemies/README.md), dressed from the town that the king pulled out of the lake. Same 21 bones, same clips, same mesh names. The chain needs nothing new, because it is made of the crowd's own surfers.

## The jokes

- **Rubber surfer.** He robbed a birthday party. His swim rings are twisted balloons in violet and white, and he wears a balloon dog as a crown, a red clown nose and a pink balloon pump.
- **Leader.** He calls himself the mayor: MAYOR, with an arrow down to him, and below it SELF-ELECTED. The town hall's chandelier is his crown. For a pointing finger he took the hand off the founder's statue, and the plug of the lake hangs on his gold chain, so now you know where the water went. The chest sits on a velvet cushion, and the sign on its back says SEND HELP.
- **Toughness.** Step 1 took one feather duster and the sofa cushions. Step 2 has two dusters, a dustbin on the head and its lid as a breastplate. The shin guards are books: HOW TO SURF and HOW TO STOP.

## Tell them apart

| Who | What sticks out of the crowd |
|---|---|
| Rubber surfer | Shiny violet and white, with a big dog on his head. Nothing else on this map is violet |
| Leader | A white sign in a gold frame high above the crowd, and a chest bigger than he is |
| Step 1 | One fat feather duster above the head, neon yellow with two navy bands |
| Step 2 | Two dusters in a V, and a shiny dustbin |

Neon yellow means tough on every map. Plain yellow faded in front of the dam's golden hills and pale sky, so the dusters have navy bands.

![Everybody 55 metres away, enlarged](renders/far.jpg)

At 55 m, with a free view, all of them are easy to tell from the crowd, and dusters and dog are bigger than the noodles and rings of the coast. In a dense crowd the car's own camera is low, so close surfers still cover much of what runs behind them. Then the sign, the dusters and the dog's ears are what you see first.

Close: [rubber surfer](renders/rubber-surfer.jpg), [from behind](renders/rubber-surfer-back.jpg), [dog](renders/rubber-surfer-dog.jpg), [pumping](renders/rubber-surfer-pump.jpg), [flat](renders/rubber-surfer-flat.jpg) · [leader](renders/leader.jpg), [from behind](renders/leader-back.jpg), [chandelier](renders/leader-chandelier.jpg), [statue's hand](renders/leader-hand.jpg), [beaten](renders/leader-beaten.jpg) · [both steps](renders/tough-both-steps.jpg), [from behind](renders/tough-back.jpg), [face](renders/tough-face.jpg), [duster](renders/tough-duster.jpg), [books](renders/tough-books.jpg), [all six looks](renders/tough-looks.jpg).

## Files

| File | What is in it |
|---|---|
| `rubber-dam.blend` | `surfer-rubber_LOD0` to `_LOD3` and his clips |
| `leader-dam.blend` | `surfer-leader_LOD0` to `_LOD3` and his clips. His chest is the coast's `leader-chest.blend` |
| `tough-dam.blend` | `tough1_LOD0` to `3` for everybody, `tough2-<look>_LOD0` to `3`, one Run to look at, and `loose_pot`, `loose_noodle`, `loose_wing`, `loose_grate` |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 | Coast |
|---|---:|---:|---:|---:|---:|
| Rubber surfer | 12,846 | 4,726 | 1,736 | 628 | 13,756 / 5,082 / 1,672 / 668 |
| Leader | 14,442 | 5,942 | 1,847 | 467 | 11,086 / 4,712 / 1,445 / 427 |
| Step 1, on top of the surfer | 1,232 | 714 | 174 | 66 | 1,150 / 462 / 356 / 124 |
| Step 2, on top of the surfer | 3,940 | 2,015 | 412 | 132 | 2,758 / 1,328 / 544 / 249 |

One unit is one metre, Z is up, everything faces −Y, origins are on the ground, 30 fps. Heights: rubber surfer 2.8 m, leader 3.1 m without his chest, step 2 reaches 2.8 m.

Everything shares one material with one colour picture and one roughness/metal picture, both 2048 and packed: `source/maps/NewEnemies_Dam.png` and `NewEnemies_Dam_ORM.png`. GLBs are not in git, `build.py` writes them next to the .blend files.

## For the game

- **Swap by map**, as in the desert: these meshes and this picture at the dam. In the desert only the picture changes, here the meshes do too.
- **Clips, moments and the place of the chest are the coast's**, see [../new-enemies](../new-enemies/README.md). `Rubber_Run` 19, `Rubber_Boing_A` and `_B` 10, `Rubber_Pop` 55, `Rubber_Pump` 49, `Rubber_Deflate` 71, `Leader_March` 19, `Leader_Command` 61, `Leader_Beaten` 51.
- Draw the tough gear over the **dam's** crowd. The dustbins are fitted to each look's hat, so `tough2-<look>` only fits its own look.
- The loose pieces keep the coast's names: the pot is a dustbin, the noodle a duster, the wing a cushion, the grate a bin lid.
- Leave dog, sign, dusters and dustbin out of the collision.
- **F1 menu:** a line that spawns a rubber surfer, a leader or tough surfers of step 1 or 2 with the outfit of any map.

## Checked

- `check.py`: skeleton, clips, mesh names and every compared pose match the coast's. Loops close, at most 4 bones move a point, one material, pictures packed. The GLBs, loaded again, match the .blend files.
- Looked at in Run, Idle, Attack, Hit, Slide, GetUp, Cheer and Wipeout, and in the special surfers' own clips.
- The clips for the weapons use the same bones and were not looked at one by one with this gear.
- Unreal is not tested yet.

## Weak spots

- The leader has about 30% more triangles than the coast's at LOD0 and 26% more at LOD1. Step 2 has 43% more at LOD0 and 52% more at LOD1.
- When the chest puts out its tongue, it comes close to the chandelier's candles.
- June keeps her hat, so the rooster of her weather vane pokes out of the top of the dustbin. That is on purpose.
- Duster handles are stiff. They go into the ground when a tough surfer lies on his back.
- The books slide a little over the toes when a foot is lifted far.

## Rebuild

```sh
python source/paint.py                     # the pictures, needs Pillow and NumPy
python source/build.py -- rubber           # or leader, tough: .blend and .glb, a few seconds
python source/check.py -- rubber           # or leader, tough
python source/look.py -- out.png 6 25 6 1.7 kip+2:Run:6 leader:Leader_March:8      # a quick look
python source/close.py -- rubber 100 40    # or leader, tough
DAM=../map-dam/map-dam.blend python source/shots.py -- lineup 100 40               # or driver, chase, far
```

They run with the `bpy` module of Blender 5.3.1, or with `blender -b -P`. `dam_people.py` has the figures and the gear. Body, skeleton and clips come from `../new-enemies` and the dam's crowd, which are only read.
