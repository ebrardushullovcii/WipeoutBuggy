# Captain Crumbs · Wipeout Buggy

Crumbs stands 1.092 m tall in **Garage**. The origin is on the ground between his webbed feet. The Blender master faces −Y with Z up and one meter per unit. The GLB contains the same character, skeleton and three actions. Both files include the textures. Neither includes the buggy.

## Using the driver

Place the driver at the same origin, orientation and scale as the main buggy. In Blender, select Captain_Rig and choose an action in the Action Editor.

- **Garage** holds the salute with a beak full of stolen fries.
- **Seated** holds the wheel at rest.
- **Drive** loops for two seconds at 24 fps. Play frames 1 through 48. Frame 49 duplicates frame 1. The wings follow the wheel rim as Crumbs leans, glances sideways and squints. The cap, five pennant joints, scarf ends and fries have their own motion.

The 66 bones are organized into Pilot, Expression, Dress and a hidden Silhouette collection. Keep the bone translation and scale tracks. The seated pose tucks the tail and compresses the body considerably between the fixed harness and wheel. This fit is specific to the main car. The signal pennant needs a two-sided material. The white crown and red pennant carry the silhouette above the fixed seat back in the chase view.

One skinned mesh, 18,450 triangles, one material and two 2048 × 2048 maps. The paint map is sRGB. The linear ORM map uses green for roughness and blue for metallic.

## Checks

Tested in Blender 5.3.1. After reimporting the GLB, the largest measured vertex deviation from the master was under 0.008 mm. Both wingtips contact the wheel and no other driver surfaces intersect the unmodified car across the 49 Drive samples and two Seated samples. Unreal import and playback remain untested.

## Rebuild

Run these from this directory. The render and clearance scripts load the sibling hero-buggy scene in memory. The supplied maps can optionally be regenerated with python3 source/paint.py using Pillow and NumPy.

```sh
EXPORT=1 blender -b -t 3 --python-exit-code 1 -P source/crumbs.py
blender -b captain-crumbs.blend -t 2 --python-exit-code 1 -P source/verify.py
blender -b -t 2 --python-exit-code 1 -P source/clearance.py
OUT=renders RENDER=face,hero DEV=GPU SPP=36 PCT=100 blender -b -t 3 --python-exit-code 1 -P source/crumbs.py
OUT=renders RENDER=driving,chase FRAME=13 SPP=22 PCT=100 blender -b -t 3 --python-exit-code 1 -P source/crumbs.py
```

The build uses the project’s Nana Nitro mesh utilities, action and export setup, beach stage and verification scripts adapted to this bird rig. The character geometry and artwork are original.
