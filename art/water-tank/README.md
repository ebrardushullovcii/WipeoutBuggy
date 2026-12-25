# High Tide · the base water tank

`water-tank.blend` and `water-tank.glb` hold all four damage states in one file. Textures are packed. One unit is one metre, the origin is on the ground at the centre, and the front faces −Y, like the water cannon.

## States

An object belongs to a state when that digit is in its `S` code. `HT_S012_Glass` shows in states 0, 1 and 2. `HT_S0123_…` always shows.

| State | Look | Triangles | Size without water (W × D × H) |
|---|---|---:|---|
| 0 Healthy | Full tank, curling wave, calm eyes, duck riding the crest | 84,253 | 35.2 × 40.0 × 29.5 m |
| 1 Damaged | 3 leaks, small cracks, planks and plasters, worried and sweating | 90,155 | same |
| 2 Critical | 8 leaks, large cracks, sagging lifebuoy, bent rail, crying in panic | 101,811 | same |
| 3 Burst | Glass gone, right pipe snapped, goggles loose, flood on every side | 98,902 | 32.1 × 40.0 × 27.6 m |

The depth includes the guide rails at both garage mouths. The round building is about 26.5 m across and the two side pipes make it 35 m wide.

| Setting | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| `HT_S012_Water_Wave` local Z (m) | 19.70 | 17.60 | 14.10 | hidden |
| `HT_S012_Water_Column` scale Z | 1.0000 | 0.7558 | 0.3488 | hidden |
| Needles, local X (degrees, right; left is the opposite sign) | −107.5 | −40.0 | 75.0 | 125.0 |

**Import note.** The GLB contains every state at once, stacked in place. A viewer that supports `KHR_node_visibility` opens on the healthy tank. Others, probably including Unreal, will show all parts together until you hide them by name. `HT_S012_Blink` is the closed eyelids: keep it hidden and show it for about 0.1 s to blink.

## Garage

[Both arches use the clean middle of the navy enamel](renders/liner.jpg), before on the left. The shared level tank is a copy in the coast file, so update that copy as well as the round model when rebuilding. Try either door with **Garage test drive** in F1.

Drive in at the front (−Y) and out at the back (+Y). It works in both directions.

| Marker | Position | Meaning |
|---|---|---|
| `HT_Garage_Entry` | 0, −16, 0.09 | On the mat, in front of the doors |
| `HT_Garage_Repair` | 0, 0, 0.09 | Stop here |
| `HT_Garage_Exit` | 0, 16, 0.09 | Clear of the building |

Local −Y on each marker is the driving direction and matches the buggy's own forward axis.

## Moving parts

| Object | Pivot | Motion |
|---|---|---|
| `HT_S0123_Door_In_Upper`, `Door_Out_Upper` | Bottom edge | Local Z +2.50 m to open |
| `HT_S0123_Door_In_Lower`, `Door_Out_Lower` | Bottom edge | Local Z +5.60 m to open |
| `HT_S0123_Arm_Left_1` to `4`, `Arm_Right_1` to `4` | Turret, shoulder, elbow, wrist | Turret turns on Z, the rest on Y. Parented in a chain |
| `HT_S0123_Brush_Left`, `Brush_Right` | Own axle | Spin on Z |
| `HT_S012_Goggles` | Tank centre at eye height | Turn on Z, any angle, so the face can look at the nearest attack |
| `HT_S0_Eye_*` to `HT_S2_Eye_*` | Eyeball centre | Z left and right, X up and down, about 18° each way |
| `HT_S012_Water_Wave` | Tank axis at the water line | Turn on Z for a wave that never ends. The duck is its child |
| `HT_S012_Needle_Right`, `HT_S0123_Needle_Left` | Needle hub | Local X |

The file is saved with doors open and arms parked. There are no baked animations.

## Fit check

`source/check.py` runs on the saved file in states 0, 1 and 2, with doors open and arms parked. It moves each vehicle through the building in 0.5 m steps and tests for contact with the real triangles.

| Vehicle | Size (W × H × L) | Sideways room | Crooked entry, centred |
|---|---|---:|---:|
| Buggy, real mesh with flag | 2.51 × 2.75 × 3.73 m | see box | no contact when centred |
| Buggy, as a box | 2.52 × 2.75 × 3.74 m | ±2.1 m | 25° (highest tested) |
| Monster truck, assumed size | 3.8 × 4.2 × 6.0 m | ±1.4 m | 25° (highest tested) |
| Largest box tried | 6.4 × 4.4 × 8.0 m | ±0.1 m | 2° |

Narrowest width is 6.82 m and lowest headroom is 5.43 m. The test ignores the lowest 13 cm, so the 7 cm mats and floor plates count as ground. It does not simulate steering, suspension or bouncing.

## In Unreal

- Use simple collision: boxes for the garage walls and roof, a cylinder for the tank, capsules for the guide rails. Give water, foam, cracks and shards no collision.
- Six materials: enamel, signs, water, glass and two lamps. Only the glass is transparent.
- Water and flood are still meshes. Scroll the water texture and add splash particles on top.
- The lamps glow but the file has no garage lights. Add a few inside the bay, as the renders do.

## Rebuild

Run from this folder. `paint.py` needs Python with Pillow and NumPy plus the macOS fonts. The shots also read the sibling art folders.

```sh
python3 source/paint.py
blender -b -t 4 -P source/build.py -- save
blender -b water-tank.blend -t 4 -P source/check.py
VIEWS=hero PCT=100 SPP=48 OUT=renders blender -b -t 4 -P source/shoot.py
```

Other views are `garage`, `damage`, `top`, `attack`, `bay`, `back` and `state0` to `state3`. Render one at a time, because two at once ran out of graphics memory on the 16 GB Mac.
