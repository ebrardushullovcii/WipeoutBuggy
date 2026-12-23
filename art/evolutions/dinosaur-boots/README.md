# Wipeout Buggy · Dinosaur Boots

The evolution of **meteor landing** (level 5 + Air time). Your landing no longer leaves just one giant footprint. **The feet keep walking:** six more steps stomp off to the nearest group. The design is in `docs/weapon-evolutions.md`.

**The joke:** two giant yellow dinosaur rubber boots march off with nobody in them. One says LEFT, the other says ALSO LEFT. Look into the second one from above, and somebody looks back. On your car, Rex now wears a small pair himself.

![In the game](renders/dinosaur-boots.jpg)

| Close-up | Somebody is in there | Rex on the car |
|---|---|---|
| ![Close-up](renders/close-up.jpg) | ![Inside](renders/inside.jpg) | ![On the car](renders/on-the-car.jpg) |

Level 5 and the evolution, same camera and light:

![Level 5 and evolved](renders/level-5-and-evolved.jpg)

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z. The roots stand in a row for inspection, so set the root position when spawning. The icon is `icons/dinosaur-boots.png`, 512 × 512: the weapon's own icon in the purple ring that all evolutions share.

## Pieces

| Piece | What | Size, m | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `DinoBoots` | The pair. The rim is 3.9 m up, the car is about 2.5 m high | 7.0 × 4.9 × 4.4, and 8.6 long in mid-step | On the ground, between the boots | 18,254 / 6,571 / 2,372 | 10 |
| `RexBoots` | Small boots for Rex | 0.44 × 0.34 × 0.21 | The same as `Rex` | 2,818 / 1,126 / 333 | – |

These are reused from `more-weapons/meteor-landing.blend` as they are: `Footprint` for every step, `Rex` and his places, and the meteors of the landing itself.

## Clips

All at 30 fps. The loop ends on a copy of its first frame.

| Clip | Frames | |
|---|---:|---|
| `Boots_Drop` | 39, once | They fall from the sky. LEFT hits the ground on frame 8, ALSO LEFT on frame 12, and frame 25 starts the first step. It ends on frame 1 of the walk |
| `Boots_Walk` | 37, loop | Two steps. LEFT hits on frame 1, ALSO LEFT on frame 19 |
| `Boots_Leave` | 49, once | Starts on frame 1 of the walk. The second boot catches up, they click their heels on frames 18 and 26, crouch and jump out of the picture |

![Clips](renders/clips.jpg)

Rows from the top: drop, walk, leave.

## In the game

- **Start.** The landing works as before, with its blast, its big footprint and its meteors. Then play `Boots_Drop` in front of the car, facing the nearest group. The boots stand 2.1 m behind the root here, so put the root that much further ahead.
- **Walk.** The clip stays in place. Move the root **8.4 m per loop, which is 7 m/s,** and the feet don't slide. For another speed, stretch the clip by the same factor. Six steps are three loops (`MeteorLanding_Steps` in `weapon_evolution_stats`). Turn the root towards the nearest group a little at a time, best while a foot is in the air.
- **Every step** deals damage around the foot that lands, on frames 1 and 19. The feet are at x = +1.62 (LEFT) and −1.62 (ALSO LEFT), about 1.7 m in front of the root. Leave a `Footprint` there, scaled to **0.43**, with its own `Footprint_Stomp`, turned like the boots.
- **Surfers** under a step can be flat for a moment and then carry on: `Squashed_Flat_Loop` from `whale-drop/squashed-surfer.blend`. Those next to it fly off with `Surfer_Blasted`.
- **Hills.** Put the root on the ground and tilt it with the slope under both feet. Sink it by about 0.1 m on bumpy ground.
- **End.** Play `Boots_Leave` after the last step and remove the pair on its last frame.
- **On the car:** attach `RexBoots` to the root bone of `Rex` with no offset. That bone never moves, so his feet stay inside. It fits all of his places.
- Show the pair in full up to 20 m, LOD1 up to 45 m and LOD2 beyond. One pair at a time is enough. This is a suggestion, not measured in Unreal.

**For the F1 menu,** on the page Evolutions, next to the number of steps: how big the boots are, their speed, the damage and radius of a step, how long the footprints stay, and a button that sends a pair off right now.

## Materials

`M_Boots_Paint` and `M_Boots_Glow` (only the two eyes) share `Boots_Paint.png` and `Boots_ORM.png`, both 2048 × 2048, in `source/maps` and packed in the .blend. The lettering is the game's own Bowlby One.

## Checks

- `verify.py` imports the GLB again and compares triangles, weights, materials and all three clips with the .blend: 0.0000 m difference, no problems.
- Every clip was looked at as a row of pictures, and both lighter versions next to the full one.
- `RexBoots` touches nothing on the car except Rex, checked on his place on the rear wing with the driver and the ten other weapon parts around him.
- **Unreal is not tested yet**, and there are no collision shapes.

## Known limits

- From straight behind, the fins on the back are only a thin line. The names and the big soles do the work there.
- The eyes can only be seen from above, so mostly from the building view.
- LOD2 has a rough rim. Don't use it closer than 45 m.
- The game picture is a still, put together in Blender.

## Rebuild

Python 3.13, without a graphics card. `run.py` uses the shared scripts in `super-weapons/source` and changes nothing there. Set `CPU=0` to use a graphics card.

```sh
pip install bpy==5.3.1 pillow scipy
python source/paint.py                                   # the two maps
python source/run.py package.py dinosaur-boots           # the .blend and three .glb files
python source/run.py verify.py none dinosaur-boots
python source/run.py shot.py dinosaur-boots 100 40 work  # the game picture. LEVEL5=1 shows today's weapon
python source/portrait.py -- 1400 32 work/full "boots|evolutions/dinosaur-boots/dinosaur-boots.blend|DinoBoots_Mesh|Boots_Walk|8|200|12"
```
