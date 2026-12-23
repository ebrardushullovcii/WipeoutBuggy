# Kevin the Intern · Wipeout Buggy

Kevin thought this was an office job. He wore a tie, brought coffee and put on two socks, just not from the same pair. The name on his cup is KELVIN, and he blinked when they took his badge photo. There is a yellow note with a question mark on the back of his head. Nobody has told him. Kevin gets a different random bonus every round.

## Game asset

One skinned mesh, 20,102 triangles, 67 bones and one material. Both the packed master and GLB embed two 2048 × 2048 maps. Paint uses sRGB. The ORM map stores roughness in linear green and metallic in linear blue.

**Garage** opens with Kevin pointing at himself: "Me?" He stands 1.188 m tall, faces −Y with Z up and uses one metre per unit. Select Kevin_Rig to switch actions. Keep translations and scales on the hidden Silhouette adjustments bones as well as the visible rig. The cup, tie, collar and pocket tuck into the harness in the buggy. While he drives, his INTERN badge flies out at the side on its cord. It can be read from the front and from behind.

- **Seated** and **Drive** match the buggy at identity. Place Kevin at the cockpit offset of (0, 0.12, 0.90) metres for the Cannonball monster truck.
- **Saddle** and **Ride** match Scorchfin 77 at identity. Follow its lean root.

Play frames 1–48 at 24 fps. Frame 49 repeats frame 1.

## Re-export and verify

Run from this directory in Blender 5.3.1. The packed master can export by itself. The contact scripts load the vehicle scenes in memory.

```sh
blender -b kevin-the-intern.blend -t 3 --python-exit-code 1 -P source/glb.py
blender -b kevin-the-intern.blend -t 3 --python-exit-code 1 -P source/verify.py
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
