# Wipeout Buggy · Angry Palm

The evolution of **coconut mortar** (level 5 + Air time). The coconut no longer just bursts. **It grows:** a palm shoots up where it lands and throws coconuts at anyone nearby for 8 seconds. The design is in `docs/weapon-evolutions.md`.

**The joke:** he was asleep in that coconut. Now everybody comes to him for one thing, and his sign says NO SHADE! His hair stands on end, red at the tips, and steam comes out of his ears. When his time is up, he sinks into the ground, and the last thing you see is his fist. On your car, the next one already looks out of the barrel, in the same mood.

![In the game](renders/angry-palm.jpg)

| Close-up | The seedling | On the car |
|---|---|---|
| ![Close-up](renders/close-up.jpg) | ![Seedling](renders/seedling.jpg) | ![On the car](renders/on-the-car.jpg) |

Level 5 and the evolution, same camera and light:

![Level 5 and evolved](renders/level-5-and-evolved.jpg)

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z. The roots stand in a row for inspection, so set the root position when spawning. The icon is `icons/angry-palm.png`, 512 × 512: the weapon's own icon in the purple ring that all evolutions share.

## Pieces

| Piece | What | Size, m | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `AngryPalm` | The palm, with the halves of his coconut, his sign and three small coconuts in his hair | 6.9 × 4.9 × 6.7 | On the ground, middle of the trunk | 18,974 / 6,339 / 2,299 | 34 |
| `MortarSprout` | The seedling in the barrel, for the car | 0.90 × 0.80 × 0.96 | The same as `Mortar_Barrel`. It starts 0.55 m up the barrel and looks back at the player | 4,224 / 1,959 / 864 | 5 |

`Throw_Spot_R` and `Throw_Spot_L` are empties at (∓1.05, −2.5, 3.5), where a coconut leaves his hand.

These are reused from `weapons-and-items/weapons.blend` as they are: the mortar, `Coconut_Bomb` and its target on the ground.

## Clips

All at 30 fps. The loops end on a copy of their first frame.

| Clip | Frames | |
|---|---:|---|
| `Palm_Grow` | 31, once | The shell cracks open, he shoots up to full size by frame 13 and wakes up angry. Ends on frame 1 of the grumble |
| `Palm_Grumble` | 49, loop | Shakes his fist and lets off steam |
| `Palm_Throw_R`, `Palm_Throw_L` | 25, once | Picks a coconut out of his hair and throws it. **It leaves on frame 12.** Starts and ends on frame 1 of the grumble, and a new coconut grows back |
| `Palm_Leave` | 41, once | Sinks into the ground, the fist last. Nothing is left on the last frame |
| `Sprout_Grumble` | 49, loop | Holds on to the rim of the barrel and mutters |
| `Sprout_Fire` | 21, once | Ducks into the barrel on frame 5 and is back on frame 12. Start it together with `Mortar_Fire` |

![Clips](renders/clips.jpg)

Rows from the top: grow, throw, leave. The ground is missing here, so you can see him sink.

## In the game

- **Start.** The mortar fires as before. Where a coconut lands, it still bursts and deals its damage. Play `Palm_Grow` in the same spot, instead of the two coconut halves.
- **Which way he faces.** Keep his face roughly towards the camera, up to about 30° to either side. That is where the fun is. He doesn't need to look at the surfer he throws at.
- **Throwing.** Take turns with `Palm_Throw_R` and `Palm_Throw_L`, with a bit of grumbling between them when nobody is near. On frame 12, spawn `Coconut_Bomb`, scaled to **1.32**, at the throw spot of that hand. Send it in a low arc of about 2 m with the mortar's own trail. For a faster rhythm, speed up the clips.
- **Whoever gets hit** plays `Surfer_Bonked` with a few stars, and `Surfer_Blasted` when it finishes them.
- **End.** After 8 seconds (`CoconutMortar_StaySeconds` in `weapon_evolution_stats`) play `Palm_Leave` and remove him on the last frame. He sinks 7.6 m, so the ground has to hide him. On a bridge, scale him down to nothing instead.
- **Hills.** Keep him upright. The clods and shells reach 0.18 m under the ground. Sink him by 0.1 m on a slope.
- **On the car:** attach `MortarSprout` to `Mortar_Barrel` with no offset, so it turns and kicks along.
- **How many:** a palm lives longer than the mortar needs for the next shot. Four at once fill the picture. When a fifth lands, let the oldest one leave. Show the nearest in full up to 20 m, LOD1 up to 45 m and LOD2 beyond. This is a suggestion, not measured in Unreal.

**For the F1 menu,** on the page Evolutions, next to the seconds he stays: how big he is, how far he throws, the time between two throws, the damage of a thrown coconut, how many palms at once, and a button that grows one in front of the car right now.

## Materials

`M_Palm_Paint` uses `Palm_Paint.png` and `Palm_ORM.png`, both 2048 × 2048, in `source/maps` and packed in the .blend. The lettering is the game's own Bowlby One.

## Checks

- `verify.py` imports the GLB again and compares triangles, weights, materials and all seven clips with the .blend: 0.0000 m difference, no problems.
- Every clip was looked at as a row of pictures, and both lighter versions next to the full one. Their leaves are built separately, fewer and wider, so he keeps his outline from far away.
- The seedling was swept through both clips on the car, with the mortar turned all the way round in steps of 30°, against the driver, the car and the ten other weapon parts.
- **Unreal is not tested yet**, and there are no collision shapes.

## Known limits

- With the mortar on the left rear fender and turned over the car, the seedling's leaves brush the glove of the Catcher, and for a moment the washing machine when he pops up. Every other direction is free.
- In a thick crowd, the surfers hide his sign and his roots. The face, the arms and the red hair stay in view.
- He looks a bit like the palms on the map from far away, on purpose. The red hair tells them apart.
- The game picture is a still, put together in Blender.

## Rebuild

Python 3.13, without a graphics card. `run.py` uses the shared scripts in `super-weapons/source` and changes nothing there. Set `CPU=0` to use a graphics card.

```sh
pip install bpy==5.3.1 pillow scipy
python source/paint.py                               # the two maps
python source/run.py package.py angry-palm           # the .blend and three .glb files
python source/run.py verify.py none angry-palm
python source/run.py shot.py angry-palm 100 40 work  # the game picture. LEVEL5=1 shows today's weapon
python source/portrait.py -- 1400 32 work/full "palm|evolutions/angry-palm/angry-palm.blend|AngryPalm_Mesh|Palm_Grumble|13|14|5"
```
