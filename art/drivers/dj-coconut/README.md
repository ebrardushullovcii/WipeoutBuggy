# DJ Coconut · Wipeout Buggy

DJ Coconut found a coconut big enough to wear and kept the straw and cocktail umbrella. The record headphones spin, the umbrella bobs and the four beats of each driving loop work out to 120 BPM. The driver bonus is faster firing.

The packed Blender file opens in **Garage** on a disco step. The rig faces −Y with Z up, 1.297 m tall at one metre per unit and the planted sneaker on the ground. The single skinned mesh has 19,480 triangles, 65 bones and one material. Both assets embed 2048 × 2048 paint (sRGB) and ORM (linear, roughness in green and metallic in blue).

## Actions

Use Coconut_Rig at the vehicle origin. Both loops run from frame 1 through 48 at 24 fps. Frame 49 duplicates frame 1. Keep bone translations and scales, including the hidden fit bones.

- **Garage** points one index finger skyward and one at the sand.
- **Seated** and **Drive** fit the main buggy. The bob tucks up out of the harness, the arms follow the wheel and the head keeps time.
- **Saddle** and **Ride** fit Scorchfin 77 with the bars centred. Parent to Scorchfin_Lean for banking. The rider rocks over the tank with both soles on the boards.

## Validation

Blender 5.3.1 measured under 0.007 mm maximum vertex deviation between the master and reimported GLB over 13 samples. Both loops closed to within 0.0002 mm. All 51 buggy frames kept both hands on the wheel with no other intersections. The 51 motorcycle frames kept both hands, both feet and the rider’s seat in contact. The thighs nest against the saddle. The checks sample whole frames. Steering IK, gameplay bonuses and in-engine playback are untested.

## Export and check

Run from this directory with Blender 5.3.1. The packed master exports directly without rebuilding. The checks read both vehicles from their sibling directories without saving changes.

```sh
blender -b dj-coconut.blend -t 3 --python-exit-code 1 -P source/glb.py
blender -b dj-coconut.blend -t 3 --python-exit-code 1 -P source/verify.py
blender -b -t 3 --python-exit-code 1 -P source/clearance.py
blender -b -t 3 --python-exit-code 1 -P source/bike.py
```

## Rebuild

The project’s Nana Nitro utilities, human rig, grip geometry, beach set and checks are adapted here, along with the Scorchfin fitting poses. The index joints straighten for the Garage pose and curl around both vehicles’ controls. The smile and closed eyelids are fixed. Repainting with NumPy and Pillow is optional. The remaining commands use the supplied maps. On Windows, set the environment variables separately in PowerShell.

```sh
python3 source/paint.py
EXPORT=1 blender -b -t 3 --python-exit-code 1 -P source/build.py
OUT=renders RENDER=hero,face,driving,chase PCT=100 SPP=28 blender -b -t 3 --python-exit-code 1 -P source/build.py
```
