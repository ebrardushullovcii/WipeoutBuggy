# Big Tuna · Wipeout Buggy

He swears it was *this big*. The fish on his yellow sou’wester looks less sure. A red spoon swings from the lure, the tail flicks, and the float wobbles when the driver hits a bump. His bonus is bigger projectiles.

**Garage** opens with both thumbs up and a permanent wink. Big Tuna stands 1.295 m tall, facing −Y, with Z up and the origin between his boots. One skinned mesh has 19,171 triangles and 49 bones. The single material uses packed 2048 × 2048 paint (sRGB) and ORM (linear, roughness in green and metallic in blue) maps.

## Poses

Match Tuna_Rig to the vehicle at identity, one metre per unit. Choose **Seated** or **Drive** for the main buggy. Choose **Saddle** or **Ride** for Scorchfin 77 and follow its lean root. All five actions belong to this driver. Play each loop at 24 fps over frames 1–48. Frame 49 repeats frame 1. Keep bone translations and scale, including the hidden fit helpers that squeeze the torso into the harness.

Both loops close with zero measured drift. Blender 5.3.1 reimported the GLB and measured under 0.008 mm maximum deviation over 13 pose samples. Both hands contacted the wheel with no other buggy intersections at all 51 sampled frames. On the bike, all 51 frames maintained both grips, both soles and saddle contact. The upper thighs tuck against the saddle. Checks use centred handlebars and sample whole frames. Steering IK, gameplay bonuses and engine playback are outside these assets.

## Re-export and check

Run from this folder. The packed master works independently of the source maps. The two contact scripts read the sibling buggy and motorcycle masters in memory.

```sh
blender -b big-tuna.blend -t 3 --python-exit-code 1 -P source/glb.py
blender -b big-tuna.blend -t 3 --python-exit-code 1 -P source/verify.py
blender -b -t 3 --python-exit-code 1 -P source/clearance.py
blender -b -t 3 --python-exit-code 1 -P source/bike.py
```

## Rebuild

The Blender scripts adapt Nana Nitro’s modelling helpers, human rig, grip geometry, animated contact poses, beach set and checks. The motorcycle poses use the project’s Scorchfin fitting landmarks. The optional paint step requires NumPy and Pillow. Omit it to use the included maps. On Windows, set EXPORT or the render variables in PowerShell before running Blender. The default renderer uses CPU. DEV=GPU selects Metal on macOS.

```sh
python3 source/paint.py
EXPORT=1 blender -b -t 3 --python-exit-code 1 -P source/build.py
OUT=renders RENDER=hero,face,driving,chase PCT=100 SPP=36 blender -b -t 3 --python-exit-code 1 -P source/build.py
```
