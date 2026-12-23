# Tina Torque · Wipeout Buggy

Tina has taped the wrench, the goggles and the ponytail. She still has a spare roll on her belt. The loose end flies out beside the cage with its own rhythm, below the red hair. Tina’s repairs reduce vehicle damage.

## Game asset

One skinned mesh, 19,340 triangles, 65 bones and one material. The master and GLB each embed two 2048 × 2048 maps. Paint uses sRGB. The ORM map stores roughness in linear green and metallic in linear blue.

**Garage** opens on Tina showing off her spanner, one fist on her hip. She stands 1.165 m tall with Z up, facing −Y, at one metre per unit. Select Torque_Rig to switch actions. Preserve bone translations and scales including the hidden Silhouette adjustments collection. The coveralls squeeze between the harness straps and the wrench packs away when Tina drives.

- **Seated** and **Drive** match the buggy at identity. For the Cannonball monster truck place the driver at the cockpit offset of (0, 0.12, 0.90) metres.
- **Saddle** and **Ride** match Scorchfin 77 at identity. Follow the bike’s lean root.

Play frames 1–48 at 24 fps. Frame 49 repeats frame 1.

## Re-export and verify

Run from this directory in Blender 5.3.1. The packed master can export by itself. The contact scripts load the vehicle scenes in memory.

```sh
blender -b tina-torque.blend -t 3 --python-exit-code 1 -P source/glb.py
blender -b tina-torque.blend -t 3 --python-exit-code 1 -P source/verify.py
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
