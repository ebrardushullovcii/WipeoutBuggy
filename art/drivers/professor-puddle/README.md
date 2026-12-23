# Professor Puddle · Wipeout Buggy

The pressure gauge is in the red. Puddle has a theory about that, and the rubber duck is already testing it. The leak sends a jet out beside the roll cage so you can spot the duck from behind. The Professor makes trails, tornadoes and pets last longer.

## Game asset

One skinned mesh, 19,878 triangles, 70 bones and one material. The master and GLB each contain both 2048 × 2048 maps. Paint uses sRGB. The ORM map stores roughness in linear green and metallic in linear blue.

**Garage** opens on the Professor’s raised index finger and delighted smile. The pose measures 1.341 m tall including the duck. Facing −Y, Z up, one metre per unit. Select Puddle_Rig to switch actions. Preserve translation, rotation and scale on every bone, including the hidden Silhouette adjustments collection. The harness compresses the torso, collar and hoses in the buggy, while the jet extends farther to clear the side of the roof visually.

- **Seated** and **Drive** use the buggy at identity. For the current Cannonball monster truck place the driver at the cockpit offset of (0, 0.12, 0.90) metres.
- **Saddle** and **Ride** use Scorchfin 77 at identity. Parent the driver to the bike’s lean root. The boots stand on the footboards and the gloves curl around the grips.

Play frames 1–48 at 24 fps. Frame 49 repeats frame 1. The duck rocks out of time with the pressure surges, the droplets bounce and the Professor blinks.

## Re-export and verify

Run from this directory in Blender 5.3.1. The packed master can export by itself. The contact scripts load the vehicle scenes in memory.

```sh
blender -b professor-puddle.blend -t 3 --python-exit-code 1 -P source/glb.py
blender -b professor-puddle.blend -t 3 --python-exit-code 1 -P source/verify.py
blender -b -t 3 --python-exit-code 1 -P source/clearance.py
blender -b -t 3 --python-exit-code 1 -P source/bike.py
```

The reimported GLB matched the master within 0.007 mm across 13 pose samples. Both loops closed with zero measured drift. Both hands touched the wheel with no other vehicle intersections in all 51 buggy samples and all 51 samples on the in-progress Cannonball scene. To repeat the truck test set TRUCK to the truck Blender file path before running the clearance script. All 51 motorcycle samples kept hands, boots and seat in contact. These tests cover whole frames with centred bars. In-engine playback and steering IK remain untested.

## Rebuild

The Blender scripts reuse project mesh tools, the humanoid driving rig, vehicle landmarks, beach stage and tests. The helmet, face, pressure instruments, suit, duck and leak are built in this folder. Pillow and NumPy are needed only to regenerate the supplied maps. On Windows set environment variables in PowerShell before running Blender. CPU is the default renderer. DEV=GPU selects Metal on macOS.

```sh
python3 source/paint.py
EXPORT=1 blender -b -t 3 --python-exit-code 1 -P source/build.py
OUT=renders RENDER=hero,face,driving,chase PCT=100 SPP=32 blender -b -t 3 --python-exit-code 1 -P source/build.py
```
