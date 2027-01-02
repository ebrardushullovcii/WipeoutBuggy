# Lands that no map has

Three lands only exist on a Road Trip. Everything in them is made by scripts in `source/`, so nothing here has a .blend.

| Land | Theme | Models | Boss |
|---|---|---|---|
| Lunatic Park | An amusement park at night, and nobody meets the height requirement | `glb/Park`, 46 files, 306,000 triangles together | Rigged Rita, a claw machine in dancing shoes: `bosses/rita.glb` |
| Rush Hour | A city in the evening sun that has been stuck in traffic since 1987 | `glb/City`, 48 files, 243,000 triangles together | Red Light Fred, a traffic light on duty: `bosses/fred.glb` |
| The Big Nap | A bed in the afternoon, seen from very close | `glb/Nap`, 49 files, 158,000 triangles together | Lefty, a sock who has lost the other one: `bosses/lefty.glb` |

## Use them

- One unit is a metre, Z is up and the front looks to −Y. Pieces that move are files of their own (`Ferris_wheel` turns on `Ferris_stand`), with their middle where they turn.
- All colors are painted on the corners. Five surfaces do for everything: `matt`, `shine`, `metal`, `glow` and `neon` (letters, which have to stay easy to read). `Game/Tools/build_trip_lands.py` makes the five paints and imports every file to `/Game/Art/Trip/<Land>`. `Import-Art.ps1 -Only modes` brings the lands, their pictures and their sounds, `-Only round` the three bosses with the crowd.
- Where things stand is in `data/trip_scenery.csv` and `data/trip_places.csv`, and what they do when the car comes in `data/trip_toys.csv`.

## The bosses

| File | Tall | Triangles | Clips |
|---|---|---|---|
| `bosses/rita.glb` | 13.5 m | 35,000 near, 14,600 and 4,800 from farther away. Her last step has 53,000 because of the bears | Run, Idle, Attack, Hit, Entrance, Block, Block_Loop, Doors_Close, Stunned, Cheer, Wipeout |
| `bosses/fred.glb` | 14 m | 14,000 near, 5,900 and 1,900 from farther away | The same |
| `bosses/lefty.glb` | 14 m | 12,000 near, 5,000 and 1,700 from farther away. His last step has 18,000 because she's there | The same |

Four damage steps like all bosses, called `RR_S0` to `RR_S3` (Fred `FR`, Lefty `LY`). Step 3 is only for the end: every prize she ever kept lies around her. `bake_crowd.py` takes her like the others. In Lefty's last step the other sock is there. She only shows up in Wipeout: in every other clip the bone `twin` makes her disappear. Rita's big claw is `glb/Park/Claw_open` and `Claw_shut`, and the game drops it.

## Make them again

```
cd art/road-trip/new-lands/source
python3 park.py                 all models of the park (city.py and nap.py work the same), or only those named
python3 sheet.py park out.jpg Lamp Bench        pictures side by side
python3 rita.py                 the boss (or fred.py, lefty.py)
python3 rita.py look out.jpg Run:8 Stunned:20:2         a clip at a frame, and a damage step
python3 icon.py rita Entrance:84 2.5,-26,10.5 0,0,8.6 46 rigged-rita    her picture for the screens
```

They need `bpy`, `numpy` and Pillow. `kit.py` has the shapes, `bosskit.py` the skeleton, the lighter versions and the clips.

## Weak spots

- No Nanite meshes of their own and no baked textures: near the camera the surfaces are plain.
- Lefty has no legs and hops. His rubber band is one bone that gets longer, so it doesn't bend in flight.
- Rita's legs are short for her size, so she takes many small steps when she hurries.
