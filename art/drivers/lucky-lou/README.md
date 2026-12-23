# Lucky Lou · Wipeout Buggy

Lou brought his camera, packed socks for his sandals and tucked the directions into his hat. The route doubles back on itself. Between the sunglass tan lines and the strap marks on his shoulders, you can tell how long he’s been looking for that red X. Lou finds better loot.

## Game asset

One skinned mesh, 19,900 triangles, 63 bones and one material. Both the packed master and GLB embed two 2048 × 2048 maps. Paint uses sRGB. The ORM map stores roughness in linear green and metallic in linear blue.

**Garage** opens with Lou scratching his head. He stands 1.266 m tall, faces −Y with Z up and uses one metre per unit. Select Lou_Rig to switch actions. Keep translations and scales on the hidden Silhouette adjustments bones as well as the visible rig. The vest and camera tuck into the harness in the buggy. Lou shortens his camera strap on the bike to clear the fuel tank. The hat, map folds, camera and face have their own animation.

- **Seated** and **Drive** match the buggy at identity. Place Lou at the cockpit offset of (0, 0.12, 0.90) metres for the Cannonball monster truck.
- **Saddle** and **Ride** match Scorchfin 77 at identity. Follow its lean root.

Play frames 1–48 at 24 fps. Frame 49 repeats frame 1.

## Re-export and verify

Run from this directory in Blender 5.3.1. The packed master can export by itself. The contact scripts load the vehicle scenes in memory.

```sh
blender -b lucky-lou.blend -t 3 --python-exit-code 1 -P source/glb.py
blender -b lucky-lou.blend -t 3 --python-exit-code 1 -P source/verify.py
blender -b -t 3 --python-exit-code 1 -P source/clearance.py
blender -b -t 3 --python-exit-code 1 -P source/bike.py
```

Reimport in Blender matched the master to within 0.007 mm over 13 pose samples. Both loops closed with zero measured drift. Both hands touched the wheel in all 51 buggy samples and all 51 Cannonball samples, with no other vehicle intersections. Set TRUCK to the path of the monster truck master to repeat that test with the clearance script. On the bike both hands, both soles and the saddle remained in contact for all 51 samples. These checks use whole frames and centred handlebars. In-engine steering and playback remain untested.

## Rebuild

The scripts use the project’s mesh helpers, human driving rig, cockpit landmarks, beach stage and contact tests. Pillow and NumPy are only needed to regenerate the supplied maps. On Windows set environment variables in PowerShell before running Blender. CPU is the default renderer. DEV=GPU selects Metal on macOS.

```sh
python3 source/paint.py
EXPORT=1 blender -b -t 3 --python-exit-code 1 -P source/build.py
OUT=renders RENDER=hero,face,driving,chase PCT=100 SPP=32 blender -b -t 3 --python-exit-code 1 -P source/build.py
```
