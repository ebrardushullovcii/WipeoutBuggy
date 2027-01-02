# Gusto 03, the giant fan

A vain old showman with a huge moustache, flying goggles and a scarf. The water cannon is grumpy; Gusto is smug.

15.0 m tall, on a 7.9 x 7.9 m base. Base tower 44,752 triangles, heaviest legal combination 89,484.
Metres, Z up in Blender, front is -Y, origin at the centre of the base on the ground.

## Files

- `giant-fan.blend`: base tower and every upgrade part, in three collections. It opens showing the base tower only.
- `giant-fan.glb`: the same 60 parts, all visible. Not in git; rebuild it with `save.py`.
- `parts.json`: the tables below in a form a script can read.

## Which parts each tier shows and hides

Names are `GF_<path><tier>_<Part>`; parts without a tier belong to the base tower. The `GF_` prefix is left out below.

Start with the base parts, then apply every tier the tower owns, Hurricane first, then Tailwind, each from 1 upwards. For each tier, show its parts, then hide the ones listed.
One path can go to 6, the other to 2 at most.

**One extra step:** from Tailwind 2 upwards, move `GF_Yaw` from 4.93 m to 6.83 m high. That puts his head on top of the spring.

Base parts: `Base`, `Pedestal`, `Yaw`, `Scarf`, `ScarfTail`, `Tilt`, `Shroud`, `Cage`, `Rotor`, `Face`, `Moustache`, `Brows`

| Tier | Does | Looks like | Show | Hide |
|---|---|---|---|---|
| H1 | Longer reach | A telescoping nozzle grows out of the fan | `H1_LongNozzle` | - |
| H2 | Stronger push | Two hot-rod engines with exhaust flames, seven red blades | `H2_Engines`, `H2_Rotor` | `Rotor` |
| H3 | Lifts small surfers | BIG CHANGE: opens a huge toothy jaw, two counter-rotating fans, a ring of flaps, a ball and a board floating on air | `H3_Shroud`, `H3_RotorFront`, `H3_RotorBack`, `H3_Jaw`, `H3_Updraft_L`, `H3_Updraft_R`, `H3_BeachBall`, `H3_FloatBoard`, `H3_Brows` | `Shroud`, `Cage`, `H2_Rotor`, `Brows` |
| H4 | Sends out a tornado | A tornado spins on top of his head | `H4_Launcher`, `H4_Tornado` | - |
| H5 | Two tornadoes that chase crowds | Two tornadoes with hungry faces | `H5_Launcher_L`, `H5_Launcher_R`, `H5_Tornado_L`, `H5_Tornado_R`, `H5_Face_L`, `H5_Face_R` | `H4_Launcher`, `H4_Tornado` |
| H6 | Category 6 | BIG CHANGE: storm-dark metal and steel fangs, hypnotised eyes, and a hurricane overhead full of stolen beach gear | `H6_Shroud`, `H6_Jaw`, `H6_RotorFront`, `H6_Hurricane`, `H6_Debris`, `H6_StormGear`, `H6_Brows` | `H3_Shroud`, `H3_RotorFront`, `H3_RotorBack`, `H3_Jaw`, `H3_Updraft_L`, `H3_Updraft_R`, `H3_BeachBall`, `H3_FloatBoard`, `H3_Brows`, `ScarfTail` |
| T1 | Fills the car's boost | Two tall glowing boost tanks | `T1_BoostStation` | - |
| T2 | Much higher jumps | His neck becomes a giant spring, with springs and up arrows beside him | `T2_JumpSprings` | - |
| T3 | Pulls flyers down | BIG CHANGE: a giant gramophone horn with a down arrow, two side horns, anchors and a snagged kite | `T3_Shroud`, `T3_Anchors`, `T3_SkyVacuum`, `T3_CaughtKite`, `T3_Brows` | `Shroud`, `Brows` |
| T4 | Wind tunnel | The base becomes a tunnel the buggy drives through | `T4_WindTunnel`, `T4_Blower_L`, `T4_Blower_R` | `Pedestal` |
| T5 | Nearby towers reach farther | Four arms with big pinwheels, arrows and signal waves | `T5_CompassArms`, `T5_Pinwheel_1`, `T5_Pinwheel_2`, `T5_Pinwheel_3`, `T5_Pinwheel_4` | - |
| T6 | Flying Circus | BIG CHANGE: a big-top carousel of flying buggies, triplane wings, light bulbs and bunting | `T6_CircusShroud`, `T6_TriplaneWings`, `T6_Mast`, `T6_Carousel`, `T6_Bunting`, `T6_Brows` | `T3_Shroud`, `T3_Anchors`, `T3_SkyVacuum`, `T3_CaughtKite`, `T3_Brows` |

## Moving parts

`GF_Base` holds everything. `GF_Yaw` turns, `GF_Tilt` nods inside it, and all head parts sit under `GF_Tilt`. Each origin is on the real pivot. Axes are Blender's.

| Part | Movement |
|---|---|
| `GF_Yaw` | Z, continuous turn |
| `GF_Tilt` | X, -8 (up) to +12 (down) degrees |
| `GF_ScarfTail` | Z/X, small flutter |
| `GF_T6_Carousel` | Z, continuous spin |
| `GF_H6_Hurricane` | Z, slow spin |
| `GF_H6_Debris` | Z, spin, a little faster than the storm |
| `GF_H3_BeachBall` | free tumble and bob |
| `GF_H3_FloatBoard` | free tumble and bob |
| `GF_T4_Blower_L` | X, spin |
| `GF_T4_Blower_R` | X, spin |
| `GF_Rotor` | Y, continuous spin |
| `GF_H2_Rotor` | Y, continuous spin |
| `GF_H3_RotorFront` | Y, continuous spin |
| `GF_H3_RotorBack` | Y, continuous spin |
| `GF_H3_Updraft_L` | local Z, continuous spin |
| `GF_H3_Updraft_R` | local Z, continuous spin |
| `GF_H4_Tornado` | local Z, continuous spin |
| `GF_H5_Tornado_L` | local Z, continuous spin |
| `GF_H5_Tornado_R` | local Z, continuous spin |
| `GF_H6_RotorFront` | Y, continuous spin |
| `GF_T5_Pinwheel_1` | Y, continuous spin |
| `GF_T5_Pinwheel_2` | Y, continuous spin |
| `GF_T5_Pinwheel_3` | Y, continuous spin |
| `GF_T5_Pinwheel_4` | Y, continuous spin |

The two `H5_Face` parts are separate from their tornadoes so the faces can stay still while the tornadoes spin.

## Triangles

| Tier | Hurricane | with Tailwind 2 | Tailwind | with Hurricane 2 |
|---|---|---|---|---|
| 1 | 50,572 | 59,726 | 48,292 | 60,764 |
| 2 | 57,224 | 66,378 | 53,906 | 66,378 |
| 3 | 59,386 | 68,540 | 62,902 | 75,374 |
| 4 | 62,270 | 71,424 | 61,856 | 74,328 |
| 5 | 69,778 | 78,932 | 67,100 | 79,572 |
| 6 | 80,330 | 89,484 | 72,578 | 85,050 |

## Materials

Five: `Gusto_Enamel` (4K paint, 2K roughness and metal), `Gusto_Signs` (2K) and three plain glow colours. The main paint swatches are the water cannon's own. All textures are packed.

## Good to know

- The head is wider than the building square. With the head level it reaches 5.5 m from the centre on the base tower and 6.1 to 6.8 m on the bigger tiers. Nodding forward pushes the tall tiers 2 to 3 m further. It is all high up, but two neighbouring towers can touch.
- The upgrades also make him taller: up to 19.6 m on Hurricane and 22.5 m on Tailwind.
- Tailwind 5 and 6 arms stick out about half a metre past the 8 m square, nearly 5 m above the ground.
- There is no animation, collision mesh or lower-detail version yet.

## Rebuild

From `source`, on Windows with Blender 5.3 and Python with Pillow and NumPy (the signs use the open fonts in `art/lettering.py`):

```sh
blender -b --factory-startup -P extract.py     # borrow the water cannon's paint
python paint.py                                # paint the textures
blender -b --factory-startup -P save.py        # write the blend, glb and parts.json
blender -b --factory-startup -P verify.py      # reopen both and compare
python readme.py
blender -b --factory-startup -P check.py -- sweep-0     # also sweep-1, spin, mix, mesh
blender -b --factory-startup -P shots.py -- 100 48 ../renders hero   # also action, top, path-h, path-t
```

`tower.py` is the base tower, `upgrades.py` the upgrades, `lib.py` the mesh helpers, `stage.py` the beach. The renders use an NVIDIA card through OptiX.
