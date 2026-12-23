# Riptide 01 • Water cannon upgrades

The Blender file opens on the original cannon. In the Scripting workspace, open the embedded `show_tier.py`, edit `FLOOD` and `PRESSURE` at the top, and press Run Script. Zero on both paths restores the original. Each path takes values from 0 to 6, with at least one value no higher than 2.

The GLB is a parts library. It carries all 32 meshes and one tilt node together. Keep the hierarchy and apply visibility before displaying it. The stock enamel and salt maps are packed in both files. The remaining finishes use solid PBR material values and emission.

## Visibility

Use the exact `module` property on each object. This is the first token of its name, up to the first space or underscore. For instance, `F3_Whale` belongs to `F3` and `F35_Bells` belongs to `F35`. Keep `01` (dock), `02` (carriage) and `RT` (tilt pivot) on at all times. Start with `03` (stock gun) also on. Each row changes the preceding tier of that path.

| Flood | Visible change | Show | Hide | Triangles |
|---|---|---|---|---:|
| 1 | Wide fan with seven vanes | F1 | — | 56,999 |
| 2 | Pink soap dispensers and suds | F2 | — | 64,531 |
| 3 | Whale, tail flukes and twin vortex barrels | F3, F35 | 03, F1 | 54,530 |
| 4 | Blowhole throws a double plume | F4 | — | 59,062 |
| 5 | Shoulder pumps lift two breaking waves | F5, FW | — | 66,730 |
| 6 | Tsunami Machine with a crown, trident, king tide and gold barrels | F6 | F4, FW, F35 | 76,846 |

| Pressure | Visible change | Show | Hide | Triangles |
|---|---|---|---|---:|
| 1 | Long telescoping lance | P1 | — | 58,171 |
| 2 | Two red accumulators with oversized pressure gauges | P2 | — | 62,663 |
| 3 | Shark, dorsal fin, cutting rails and a ring of teeth | P3, PF, P35 | 03, P1 | 50,342 |
| 4 | Hot boilers and rolling steam | PH, P4 | — | 58,018 |
| 5 | Giant telescopic sight | P5 | PF | 61,914 |
| 6 | Boss Melter with solar furnace, rotary sleeve and heat meters | P6 | P35, P4, P5 | 76,470 |

**Mixed builds.** Use the higher tier's row sequence, then apply the following fittings. Use the first rule for ties. Keep F2 whenever Flood is at least 2 and P2 whenever Pressure is at least 2.

| When both paths have at least one tier | Show | Hide |
|---|---|---|
| Both at 1 or 2 | FP extended fan | F1, P1 |
| Flood 3–6 | PR twin lances | P1, FP |
| Pressure 3–5 | FR fan | F1, FP |
| Pressure 6 | FR6 fan | F1, FP, FR |

The exact selection function in `source/tiers.py` returns the complete set for a fresh selection or a downgrade. Hide everything outside that set. With mixed nozzles use the outlet on FP, PR, FR or FR6 in preference to the underlying muzzle.

## Scale and moving parts

Meters in Blender, +Z up, −Y forward. The dock origin is the ground center. The GLB uses standard glTF Y-up coordinates. Custom outlet vectors stay in Blender coordinates relative to the tilt pivot. Convert each vector (x, y, z) to (x, z, −y) for glTF. The second outlet exists on twin barrels only.

| At rest | Width × depth × height in meters | Triangles |
|---|---|---:|
| Original | 7.13 × 10.19 × 14.79 | 56,147 |
| Tsunami Machine | 17.60 × 11.61 × 25.01 | 76,846 |
| Boss Melter | 12.76 × 17.86 × 22.78 | 76,470 |
| Flood 6 + Pressure 2 | 17.60 × 13.68 × 25.01 | 85,386 |
| Pressure 6 + Flood 2 | 12.76 × 18.62 × 22.78 | 84,854 |

The lower assemblies fit the 8 × 8 m build square. Barrels, upper hardware and water effects intentionally overhang it. Two Tsunami Machines side by side keep their waves apart. The long barrel of a Boss Melter can still reach over a neighbor. Use the dock for placement collision.

| Object | Parent | Rest pivot in world meters | Drive |
|---|---|---|---|
| 02 • Slew carriage | 01 | 0, 0, 8.41 | Continuous local Z |
| RT_Tilt_X | 02 | 0, 0, 12.02 | Local X from −18° up to +26° down |
| P6_Rotor | RT_Tilt_X | 0, −6.65, 12.326 | Spin on local Y |
| P6_Gimbal | RT_Tilt_X | 0, 0.042, 19.263 | Spin on local X |
| P6_Core | RT_Tilt_X | 0, 0.042, 19.263 | Spin on local Y |

Aim through the shared tilt node, including on the stock gun. Keep the barrels, face, sight and boilers rigid to that node. Pressure bottles and wave pumps follow the carriage. Parts marked `_FX_` are removable shaped effects. The GLB has no firing animation or gameplay logic. The beach, buggy, crowd, jets and road wave are render scenery only.

## Rebuild and checks

Run from `source` with Blender 5.3.1 and the original adjacent water-cannon folder. The shots additionally read hero-buggy and surfers. Rendering uses Metal on the Mac and Arial Black for lineup numbers.

```sh
blender -b -t 3 --python-exit-code 1 -P build.py -- save
blender -b -t 3 --python-exit-code 1 -P sweep.py
blender -b -t 3 --python-exit-code 1 -P verify.py
for view in hero flood pressure top action; do ./render 100 24 "$view" renders; done
```

The verifier reopens the Blender file and runs the selector for all 33 legal builds. It reimports the GLB and checks names, parents, pivots, triangle counts, module tags, UVs and embedded maps. The clearance script tests compatible moving parts once per distinct pair, allowing the axle and bearing interfaces. It checks the turntable at 1° steps, all 45 integer elevations, the rotating parts at 5° steps and the dock against the swept barrel envelope. Use `./render 69 4 mix1` and `./render 69 4 mix2` for contact sheets of the 20 mixed builds.
