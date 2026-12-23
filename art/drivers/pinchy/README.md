# Pinchy · Wipeout Buggy

Pinchy waves a claw bigger than the steering wheel and grins through a missing tooth. The eyestalks squint together on a bump. Two checked tails fly from the turquoise sweatband, past the side of the cage where they stay visible from behind. Pinchy has a higher critical hit chance.

## Game asset

One skinned mesh, 19,531 triangles, 78 bones and one material. Both the packed master and GLB embed the 2048 × 2048 paint and ORM maps. Paint is sRGB, roughness is in linear green and metallic in linear blue.

**Garage** opens with the left and right pincers spread at different angles. The driver stands 1.084 m high, facing −Y with Z up and one metre per unit. Select Pinchy_Rig and choose an action. Keep translation, rotation and scale tracks, including the hidden Fit collection. The buggy pose narrows and stretches the belly between the harness straps and folds the eight walking legs into the footwell.

- **Seated** and **Drive** match the main buggy at identity. Each claw closes across the rim with the two jaws on opposite sides. For the current Cannonball monster truck place the driver at its cockpit offset of (0, 0.12, 0.90) metres.
- **Saddle** and **Ride** match Scorchfin 77 at identity. Follow its lean root. The jaws turn to straddle the horizontal bars and the toes fan out four to each footboard.

Play each loop at 24 fps over frames 1–48. Frame 49 matches frame 1. Use two-sided rendering for the thin fabric tails.

## Re-export and verify

Run from this directory with Blender 5.3.1. The master exports independently of the source maps. The contact tools load vehicle geometry in memory.

```sh
blender -b pinchy.blend -t 3 --python-exit-code 1 -P source/glb.py
blender -b pinchy.blend -t 3 --python-exit-code 1 -P source/verify.py
blender -b -t 3 --python-exit-code 1 -P source/clearance.py
blender -b -t 3 --python-exit-code 1 -P source/bike.py
```

The reimported GLB differed from the master by under 0.002 mm over 13 pose samples, with zero measured loop seam drift. All 51 buggy samples showed both halves of both claws touching the wheel and no other vehicle intersections. The same check passed all 51 frames against the in-progress Cannonball Blender scene with its cockpit offset. To rerun it set TRUCK to the path of the truck scene before running the clearance script. All 51 bike samples showed all four jaws, all eight toes and the seat in contact. These checks sample whole frames and centred bars. In-engine playback and steering IK remain untested.

## Rebuild

The Blender scripts adapt the project’s mesh utilities, Captain Crumbs rig helpers, contact landmarks, beach stage and tests. Pinchy has a separate decapod rig. Pillow and NumPy are needed only to regenerate the supplied maps. On Windows set the environment variables in PowerShell before running Blender. CPU is the default renderer. DEV=GPU selects Metal on macOS.

```sh
python3 source/paint.py
EXPORT=1 blender -b -t 3 --python-exit-code 1 -P source/build.py
OUT=renders RENDER=hero,face,driving,chase PCT=100 SPP=32 blender -b -t 3 --python-exit-code 1 -P source/build.py
```
