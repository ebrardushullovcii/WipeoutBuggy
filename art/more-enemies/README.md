# Wipeout Buggy · Kite surfer, car hunter, crowd carrier, small surfer

![All four beside the surfer, the tower breaker and the buggy](renders/lineup.png)

| | Who it is | Size W × L × H | Triangles, near / middle / far | Bones |
|---|---|---|---|---:|
| `kite-surfer` | Hangs from a giant manta ray kite by their own stretched underpants | 5.5 × 5.9 × 4.7 m | 5,674 / 3,199 / 1,098 | 22 |
| `car-hunter` | A sandcastle knight with a pool noodle, on a furious goose | 4.3 × 4.4 × 2.9 m | 7,290 / 3,600 / 1,195 | 28 |
| `crowd-carrier` | Nine kids in one coat pretending to be an adult | 3.3 × 2.5 × 4.1 m | 14,900 / 4,998 / 1,375 | 23 |
| `small-surfer` | Runs with a board overhead and floaties on both arms | 1.0 × 1.2 × 1.3 m | 2,300 / 899 / 291 | 9 |

Each has one material with one colour and one roughness/metal picture, both packed: 2048 and 1024, or 1024 and 512 for the small surfer. At most 4 bones pull on a vertex.

One unit is one metre, Z is up and **forward is −Y**. Origins are on the ground, or at the underside of the board for the kite surfer. In the GLB, up is +Y and forward is +Z.

## Files

- `<name>.blend` has everything: three meshes (`_LOD0`, `_LOD1`, `_LOD2`) on one skeleton, and the clips as NLA tracks.
- `<name>.glb` has the full mesh and all clips. `<name>-lod1.glb` and `<name>-lod2.glb` have the lighter meshes on the same skeleton, without clips.
- GLBs are not in git. Make them again with `blender -b -P source/export.py -- kite-surfer car-hunter crowd-carrier small-surfer`.
- `small-surfer.blend` also has the materials `small-surfer-b` and `small-surfer-c`: other skin and hair on the same mesh. The GLB only holds the first look. The other two pictures are `source/maps/small-surfer-color-b.png` and `-c.png`.

## Clips, 30 fps

Frame numbers count from 1. All clips play in place. Loops repeat their first frame at the end.

| Enemy | Clip | Frames | What happens |
|---|---|---:|---|
| Kite surfer | Fly | 36, loop | Swings below the kite, arms flapping |
| | Attack | 36 | Swings through and kicks. **Hit on frame 17** |
| | Hit | 14 | Spins on the cords |
| | Fall | 16, loop | The kite folds up. Play it while the game lowers them |
| | Crash | 62 | Start when the root reaches the ground. Head in the sand on frame 5, underpants snap back on frame 34 |
| Car hunter | Run | 12, loop | 5.2 m per loop, so 13 m/s at normal speed |
| | Attack | 24 | Two strides long, so it keeps running. **Bite on frame 13** |
| | Hit | 12 | One stride long, also keeps running |
| | Wipeout | 66 | Somersault, knight lands on the bucket on frame 22, goose lays an egg on frame 46 |
| Crowd carrier | Shuffle | 16, loop | 1.6 m per loop, so 3 m/s |
| | Attack | 42 | The whole stack slams both sleeves down. **Hit on frame 21** |
| | Hit | 14 | Wobbles, kids pop out, hat jumps |
| | Burst | 62 | Swells and pops. **Spawn the 9 small surfers on frame 15.** The empty coat, hat and mustache land after it |
| Small surfer | Run | 10, loop | 1.6 m per loop, so 4.8 m/s |
| | Attack | 28 | Slaps the ground with the board. **Hit on frame 13** |
| | Hit | 12 | Knocked back |
| | Tumble | 14, loop | For flying out of the coat. Switch to Run on landing |
| | Wipeout | 48 | Lands on their bum, then their own board bonks them on frame 26 |

## For the game

- **Kite surfer:** the game sets the height. Keep the board at least 3 m up so the kite reads against the sky. The body to hit is the surfer; the kite reaches 2.75 m to each side and 4.7 m up. In Crash the kite lands about 3 m behind them and its tail reaches farther, so it may lie over grass or rocks.
- **Car hunter:** the beak is 2.7 m in front of the origin, a bit past the 2.5 m attack range, so stop them slightly farther out or they clip into the bumper.
- **Crowd carrier:** nine faces are visible, the same number that jump out. Start the nine in Tumble around 2 m up, in random looks.
- **Small surfer:** use the middle mesh beyond about 15 m and the far mesh beyond about 40 m. These distances are estimates, not measured in Unreal.
- In Wipeout and Crash, the bucket and the head go up to 0.6 m into the ground on purpose.

## Rebuild

`python source/paint.py` draws the flat art (Pillow and NumPy). Then, with Blender 5.3:

```sh
blender -b -P source/make.py -- hunter bake    # small, carrier, hunter or kite. Under 2 minutes each on an M3 Air
blender -b -P source/make.py -- hunter rig     # clips, distance versions, .blend and .glb
blender -b -P source/check.py -- car-hunter    # loads the GLBs again and compares them
blender -b -P source/shots.py -- hunter 100 48 renders
```

`kit.py` has the shared tools, `kids.py` the shared head and the small surfer. `motion.py` draws clip sheets and `view.py` quick close-ups. `b.sh` runs any of these politely on the shared Mac.

All four passed the check: triangles, bones and clips match, and poses in the re-imported GLBs match the .blend files. Unreal is not tested yet.

More pictures: [kite surfers](renders/kite.png), [car hunters](renders/hunter.png), [crowd carriers](renders/carrier.png), [small surfers](renders/small.png).
