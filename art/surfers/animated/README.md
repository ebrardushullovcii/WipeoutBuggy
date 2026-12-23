# Surf crew

Both characters face −Y in Blender. One unit equals one metre. The root stays at the origin. Move the actor in game and play at 30 fps. Each action starts on Blender frame 1, which is sample 0 in the GLB. The table gives playback intervals, excluding the matching endpoint on loops.

| Clip | Surfer | Tower breaker | Playback |
| --- | ---: | ---: | --- |
| Run | 18 / 0.60 s | 20 / 0.67 s | Loop at 4.0 or 3.4 m/s respectively |
| Idle | 66 / 2.20 s | 66 / 2.20 s | Loop on deck |
| Attack | 45 / 1.50 s | 54 / 1.80 s | Repeat once per attack |
| Hit | 9 / 0.30 s | 10 / 0.33 s | One running step |
| Slide | 24 / 0.80 s | 24 / 0.80 s | Loop while pushed backwards |
| GetUp | 18 / 0.60 s | 18 / 0.60 s | Starts on the Slide seam |
| Ride | 42 / 1.40 s | — | Loop on the wave |
| Wipeout_A | 36 / 1.20 s | 36 / 1.20 s | Backflip |
| Wipeout_B | 39 / 1.30 s | 39 / 1.30 s | Sideways cartwheel |
| Wipeout_C | 42 / 1.40 s | — | Spinning belly flop |
| Cheer | 36 / 1.20 s | 36 / 1.20 s | Loop after the tank bursts |

Trigger damage on **surfer frame 21** (sample 20, 0.667 s) and **breaker frame 25** (sample 24, 0.800 s). The board reaches about 1.98 m forward and the fists about 1.88 m. Keep the run phase advancing during Hit. For hits at arbitrary phases, blend the upper body over Run and include the surfer’s independent board bone. Blend Slide into GetUp and cover the last wipeout pose with foam.

Each GLB contains four named skinned meshes sharing one rig and one material. Select a single suffix from `_LOD0` to `_LOD3` at a time. Assign the meshes to the corresponding Unreal LOD slots if the importer lists them separately. The surfer’s board is part of each mesh and follows the root child `board`. The breaker uses the original 20 bones. The Blender files open with Run active and only LOD0 shown.

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | ---: | ---: | ---: | ---: |
| Surfer including board | 11,860 | 3,998 | 1,198 | 364 |
| Tower breaker | 23,356 | 3,994 | 1,142 | 360 |

The side-by-side preview uses the reimported animation samples at 30 fps. The first 6.6 seconds show a low approach angle and the second half looks straight down. The camera fits each action independently. Hit continues into Run, and the wipeouts hold briefly for inspection.

## Re-export

Run from this directory in Git Bash with Blender 5.3.1 installed. The exporter reads the original atlas maps in the adjacent source folder. GLBs are local build products ignored by Git.

```sh
bash tools/run.sh export.py surfer
bash tools/run.sh verify.py surfer
bash tools/run.sh export.py tower-breaker
bash tools/run.sh verify.py tower-breaker
```

To regenerate a master from the original march, run `bash tools/run.sh build.py surfer` or substitute `tower-breaker`. This overwrites the corresponding animated master. The verification script reimports the GLB and writes temporary inspection arrays under the ignored work directory.
