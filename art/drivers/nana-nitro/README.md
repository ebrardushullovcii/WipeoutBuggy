# Nana Nitro · Wipeout Buggy

Open the Blender master in **Garage**. Nana stands 1.316 m tall, facing −Y, with the origin on the sand between her boots. Her silver bun, knitted cardigan and red racing ribbons distinguish her from the surfer enemies. The old version and all its original sources are preserved in `first-version`.

Both assets contain one skinned mesh with 19,604 triangles, one material and two packed 2048 × 2048 maps. The 45 bones include a separate bun joint, four ribbon joints, thumb joints and a hidden collection of fitting helpers. The smile, gaze and curled fingers are fixed.

## Driving

Use the same unit scale, origin and orientation as the main buggy. Select the armature and switch actions in the Action Editor. **Seated** holds the wheel at rest. **Nitro_Drive** loops over frames 1–48 at 24 fps, with a duplicate endpoint on frame 49.

Keep the bone scale and translation tracks. The seated actions compress the torso and thighs substantially to fit between the fixed harness, seat and footwell. These poses are specific to this cockpit. The bun tips sideways to clear the cage, and the two scarves move on a shared four-bone chain. The driver assets contain no car geometry.

The Blender and reimported GLB poses were compared in Blender 5.3.1. Both hands contact the wheel and no other body parts intersect the buggy in either seated action at the sampled frames. In-engine playback and retargeting have not been tested.

## Rebuild and verify

Run from this directory with Blender 5.3.1. The first command uses the supplied maps. To repaint them first, run `python3 source/paint.py` with NumPy and Pillow installed.

```sh
EXPORT=1 blender -b -t 4 --python-exit-code 1 -P source/nana.py
blender -b nana-nitro.blend -t 3 --python-exit-code 1 -P source/verify.py
blender -b -t 3 --python-exit-code 1 -P source/clearance.py
CHECK=1 STRIDE=1 RENDER=check blender -b -t 4 --python-exit-code 1 -P source/nana.py
DEV=GPU PCT=100 SPP=32 RENDER=hero,face OUT=renders blender -b -t 4 --python-exit-code 1 -P source/nana.py
DEV=CPU PCT=100 SPP=18 RENDER=driving,chase OUT=renders blender -b -t 4 --python-exit-code 1 -P source/nana.py
```

The clearance script checks the exported GLB against the current buggy at all 49 frames of Nitro_Drive and both frames of Seated. The separate CHECK command reports detailed contacts by surface when tuning the source mesh. The render scripts read the sibling hero-buggy scene into memory without saving changes to the vehicle.
