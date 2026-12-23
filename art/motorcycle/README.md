# Scorchfin 77 · Wipeout Buggy

The second unlock is a beach drag bike with a narrow saddle, a paddle-like rear tire, twin burners and a swept dorsal fin. The two low headlamps sit under sloping hoods. The ignition emblem, checked oil tank, ceramic heat shields and the HOT-77 plate carry the hot-rod theme around the bike.

## Game model

Open `motorcycle.blend` in Blender 5.3.1. The bike has **69,394 triangles**, ten rigid mesh objects and five materials. Both 2048 × 2048 maps are packed. The paint is sRGB. The linear ORM map carries roughness in green and metallic in blue. Four small emission materials separate the lights, hot metal and instruments. The local `motorcycle.glb` has embedded images and preserves the part hierarchy. The repository ignores GLBs. Re-export from Blender with glTF Binary and Custom Properties enabled or use the build command below.

One Blender unit is one metre. As on the buggy the ground is Z = 0, forward is −Y and the root sits on the centreline. Wheelbase is 1.83 m. The five pictures in `renders` use the original beach stage. The fire trail, particles, crowd and lighting are preview scenery. The vehicle export contains the glowing exhaust hardware and no scenery or characters.

## Pivots

All coordinates and axes below are in Blender space at rest. Preserve the object hierarchy when importing. For glTF coordinates convert (x, y, z) to (x, z, −y). The custom axis_local properties retain the original Blender convention.

| Object | Parent | Motion |
| --- | --- | --- |
| Scorchfin_Lean | World | Bank the whole vehicle around Y at ground level. Apply tire contact height correction as needed. |
| Steer | Scorchfin_Lean | Rotate around the inclined stem, unit direction approximately (0, 0.445, 0.896). Carries the bars, lights, upper fork and gauge. |
| Slider | Steer | Translate along the same stem direction. Positive travel compresses the fork. The lower legs, brake and fender follow it. |
| FrontWheel | Slider | Spin around X at (0, −0.985, 0.410). |
| Swingarm | Scorchfin_Lean | Rotate around X at (0, 0.178, 0.548). Positive rotation raises the rear axle. |
| RearWheel | Swingarm | Spin around X at (0, 0.845, 0.495). |
| ShockTop_L/R | Scorchfin_Lean | Upper eyes at (±0.321, 0.313, 0.919). |
| ShockRod_L/R | Swingarm | Lower eyes at (±0.336, 0.606, 0.531). |

The shocks telescope. At runtime aim the two halves along the line between the moving eyes, using their rest line as the reference. The asset supplies the pivots. The game drives these transforms, wheel motion, steering and lean. For a boost effect the two nozzle centres are near (±0.467, 1.284, 0.962), pointing along (±0.072, 1, 0.326). Spawn the burning ground near the rear tire contact.

## Riding actions

Append actions from `riding-actions.blend` onto the existing driver armatures. The file is an action library. Keep translation and scale keys, including the rigs' hidden shape helpers. Match the driver's transform to Scorchfin_Lean, including bank. The bike and character source files remain independent.

| Existing armature | Hold | Two-second loop |
| --- | --- | --- |
| Nana_Rig | Nana_Saddle | Nana_Ride |
| Captain_Rig | Crumbs_Saddle | Crumbs_Ride |

Play frames 1–48 at 24 fps. Frame 49 repeats frame 1. The holds use two identical frames. Nana braces with her elbows out while her bun and ribbons bounce. Crumbs curls his primary feathers over the grips and rides with his webs spread on the boards. His cap, pennant, ties, eyes and fries move independently.

For new drivers start at the saddle near (0, 0.14, 0.905), grip centres (±0.290, −0.232, 1.160) and footboards (±0.260, −0.055, 0.607). Each board is about 0.19 m wide and 0.27 m long. The loops use centred bars. Add hand IK against the rotated grip positions in the game if steering is visible.

## Validation and rebuild

Blender 5.3.1 reimported the GLB. The contact check samples both holds and both complete loops against the original skinned drivers, including the duplicate endpoints. Across 102 samples it found both grips, both footboards and the seat in contact, with zero measured vertex drift at the loop seam. Contact includes intentional overlap at the grip, saddle and sole surfaces. The tire test samples 32 configurations across −25 to +40 mm travel, front steering at −18°, 0° and +18°, and two tread angles. It checks the outer tire surfaces against adjacent body and suspension parts. These are discrete geometry checks. Unreal import, physics, IK and gameplay effects remain untested.

Run from this folder with Blender on PATH. The scripts use the included maps. The optional paint generator needs Python, Pillow, NumPy and the Windows Arial and Impact fonts. Rendering uses Cycles with OptiX on the Windows workstation.

```powershell
$env:EXPORT = "1"
blender -b -t 2 --python-exit-code 1 -P source/build.py
blender -b -t 2 --python-exit-code 1 -P source/ride.py
blender -b -t 2 --python-exit-code 1 -P source/check.py
blender -b -t 2 --python-exit-code 1 -P source/motion.py
```

For an unsaved interactive preview set RIDER to Nana or Crumbs and run `blender -P source/preview.py`. For the stills run each moving shot in a fresh process so the stage animation stays isolated.

```powershell
$env:OUT = "renders"
$env:PCT = "100"
$env:SPP = "48"
foreach ($shot in @("side,hero", "nana", "crumbs", "chase")) {
    $env:VIEWS = $shot
    blender -b -t 2 --python-exit-code 1 -P source/render.py
}
```
