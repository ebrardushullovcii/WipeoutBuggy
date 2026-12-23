# Livewire 04

The lightning tower. Riptide, the water cannon, is a grumpy, heavy sideways barrel. Livewire is the opposite: a tall, thin-necked, wide-awake maniac with mismatched eyes, a chattering zigzag grin, hair standing on end and a mug of coffee. It stands on a giant buggy tyre because rubber is the only thing keeping it safe from itself.

- **Base tower:** 14.7 m tall, 47,150 triangles, 6.4 m wide at the ground
- **Heaviest legal mix:** Storm 2 + Overcharge 6, 89,376 triangles
- **Tier 6:** Storm 79,244 triangles, Overcharge 85,892
- **Units:** meters. Origin at the center of the base on the ground. The face points to -Y in Blender.
- **Materials:** `M_Livewire_Enamel`, `M_Livewire_Glow` (single sided) and `M_Livewire_Glass`, all on one packed 4096 px color map and one 2048 px roughness/metal map

`lightning-tower.blend` opens on the base tower. To see another tier, open the text `show_tier.py` inside it, set the two numbers and press Run. The GLB contains every part at once, so hide what the tier doesn't use.

## Names

- `LW_` is the base tower, `S1_` to `S6_` the Storm path, `O1_` to `O6_` the Overcharge path. The number is the tier where the part first appears.
- `_FX_` marks frozen lightning and rain. Flicker these or swap them for real effects. Hiding them never leaves a hole.

## What each tier changes

Each row is the change from the tier before it.

| Storm | Look | Show | Hide |
|---|---|---|---|
| 1 | More damage: huge golden bolt hair | `S1_Hair` | `LW_Hair` |
| 2 | Jumps: raised arms with bolts hopping from ball to ball | `S2_Arms`, `S2_FX_Jumps` | `LW_Ears` |
| 3 | **Rain Dancer**: water jar neck, inside-out umbrella, ring of waves | `S3_Hair`, `S3_Neck`, `S3_Umbrella`, `S3_Drops`, `S3_Moat`, `S3_FX_Shock`, `S3_FX_Moat` | `LW_Neck`, `LW_Electrode`, `LW_FX_Idle`, `S1_Hair` |
| 4 | One storm cloud overhead | `S4_Cloud`, `S4_FX_Rain` | - |
| 5 | Five clouds, each with its own bolt | `S5_Clouds`, `S5_FX_Bolts` | `S4_Cloud`, `S4_FX_Rain` |
| 6 | **Big Bang**: spiral storm, white-hot star, glowing eyes | `S6_Storm`, `S6_Core`, `S6_Ring_A`, `S6_Ring_B`, `S6_Eye_L`, `S6_Eye_R`, `S6_FX_Core`, `S6_FX_Strikes` | `LW_Eye_L`, `LW_Eye_R`, `S5_Clouds`, `S5_FX_Bolts` |

| Overcharge | Look | Show | Hide |
|---|---|---|---|
| 1 | Fires faster: spinning fast-forward wheel | `O1_Flywheel` | - |
| 2 | Stuns: orbiting dizzy stars | `O2_Stars` | - |
| 3 | **Thunder Horns**: helmet and horns, giant bolt, fat glowing coil, crab legs | `O3_Neck`, `O3_Helmet`, `O3_Legs`, `O3_Crown`, `O3_FX_Horns` | `LW_Neck`, `LW_Electrode`, `LW_FX_Idle` |
| 4 | Nearby towers fire faster: four baby coils | `O4_Relays`, `O4_FX_Links` | - |
| 5 | Charges the car: roadside boom with a plug | `O5_Charger`, `O5_Arm` | - |
| 6 | **Mega Battery**: battery neck with a charge level, crown of batteries, bolt eyes | `O6_Battery`, `O6_Charge`, `O6_Crown`, `O6_Cells`, `O6_Eye_L`, `O6_Eye_R`, `O6_FX_Discharge`, `O6_FX_Battery` | `LW_Eye_L`, `LW_Eye_R`, `O3_Neck`, `O3_Crown`, `O3_FX_Horns` |

**Mixing:** apply both columns. A part is visible only if neither path hides it. The exact rules are in `source/tiers.py`, which the renders and checks also use.

## Moving parts

| Part | Movement | Parent | Pivot (x, y, z in m) |
|---|---|---|---|
| `LW_Lever` | Knife switch, tilts on local X (-20 to +20 degrees) | `LW_Body` | -2.42, 0.00, 2.02 |
| `LW_Head` | Head, turns on local Z | `LW_Body` | 0.00, 0.00, 8.75 |
| `LW_Jaw` | Jaw, opens on local X (0 to +5 degrees) | `LW_Head` | 0.00, 0.95, 10.70 |
| `LW_Brow_L` | Eyebrow | `LW_Head` | -1.07, -1.94, 12.69 |
| `LW_Brow_R` | Eyebrow | `LW_Head` | 0.92, -1.82, 13.31 |
| `LW_Eye_L` | Eyeball, turns freely about its center | `LW_Head` | -1.06, -1.86, 11.77 |
| `LW_Eye_R` | Eyeball, turns freely about its center | `LW_Head` | 0.92, -1.80, 11.97 |
| `S3_Drops` | Charged drops, spin on local Z | `LW_Head` | 0.00, 0.00, 13.98 |
| `S4_Cloud` | Storm cloud above the umbrella, can bob on Z | `LW_Head` | 0.00, 0.00, 18.00 |
| `S5_Clouds` | Five clouds on a mobile, spin on local Z | `LW_Head` | 0.00, 0.00, 17.55 |
| `S6_Storm` | Spiral thunderstorm, spins on local Z | `LW_Head` | 0.00, 0.00, 17.75 |
| `S6_Core` | Big Bang star, spins on any axis | `LW_Head` | 0.00, 0.00, 21.45 |
| `S6_Ring_A` | Outer gyro ring, spins on local X | `LW_Head` | 0.00, 0.00, 21.45 |
| `S6_Ring_B` | Inner gyro ring, spins on local Y | `LW_Head` | 0.00, 0.00, 21.45 |
| `O1_Flywheel` | Fast-forward spark wheel, spins on local Z | `LW_Body` | 0.00, 0.00, 4.85 |
| `O2_Stars` | Dizzy stars, spin on local Z | `LW_Body` | 0.00, 0.00, 7.00 |
| `O5_Arm` | Charging arm, swings on local Z (-55 to +55 degrees) | `O5_Charger` | 3.62, -0.35, 7.60 |
| `O6_Charge` | Charge level, scale local Z from 0 to 1 | `O6_Battery` | 0.00, 0.00, 5.62 |
| `O6_Cells` | Crown of eight batteries, spins on local Z | `LW_Head` | 0.00, 0.00, 15.85 |

Everything on the head turns with it. The clouds, umbrella, crown and arms are children of `LW_Head`. The waves, legs, baby coils, battery and strike bolts stay with the body.

## Size on the 8 x 8 m square

Everything near the ground stays within 4.0 m of the center, so two towers can stand side by side. Only high parts reach past the square: the tier 5 and 6 clouds (up to 4.5 m from the center, above 16 m) and the charging boom (7.0 m, above 4 m), which hangs over the road like Riptide's barrel does. Two cloud towers right next to each other would have clouds that touch.

## Rebuild

Run from `source` with Blender 5.3. `paint.py` needs Pillow, NumPy and the Windows fonts, but both maps are already here.

```sh
python paint.py
blender -b -P build.py -- save
blender -b -P verify.py       # reopens the blend and GLB and checks them
blender -b -P clearance.py    # sweeps every moving part in all 33 legal mixes
OUT=../renders PCT=100 SPP=96 VIEWS=hero ./render.sh shots.py      # also top, action
OUT=../renders PCT=100 SPP=80 P=storm ./render.sh lineup.py        # also overcharge
```

`stage.py` renders with OptiX. Change that to METAL on the Mac.
