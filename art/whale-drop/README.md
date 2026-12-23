# Wipeout Buggy · Whale drop

**Belly Flo** takes belly flopping very seriously. She falls out of the sky onto the crowd, squashes everyone flat, pops the peg off her blowhole, takes a bow and leaves with four surfers stuck to her belly.

![Belly Flo lands on a crowd on the coast map](renders/whale-drop.png)

| File | What is inside | Triangles | Bones |
|---|---|---:|---:|
| `whale.blend` / `.glb` | The whale, her peg, water jet and four stuck surfers | 28,522 | 30 |
| `squashed-surfer.blend` / `.glb` | A surfer as flat as a pancake | 1,500 | 11 |
| `squashed-surfer_LOD1.glb` | The light version, mesh and bones only, plays the same clips | 420 | 11 |
| `marks.blend` / `.glb` | Warning ring, whale shadow, whale-shaped puddle | 816 each | none |
| `splash.blend` / `.glb` | The splash | 12,728 | 28 |
| `whale-pool.blend` / `.glb` | The whirlpool she jumps out of and dives into, 1 m in radius | 2,046 | 1 |
| `whale-signal.blend` / `.glb` | The searchlight on the buggy, and its beam | 3,458 + 224 | 4 |
| `decals/` | The three ground marks as 1024 px PNGs, in case decals suit the game better | | |
| `icons/whale-drop.png` | Icon, 512 px, transparent | | |
| `renders/` | The still, the lamp on the buggy, and `whale-drop.mp4`, one full drop | | |

Metres, Z up, facing −Y, 30 fps. Origins are on the ground, under the belly. GLB files are not in Git. The scripts below write them again.

## Timing

**In the game she jumps now,** from one whirlpool to the other, and only uses `Whale_Fall_Loop`: see [weapon-strength.md](../../docs/weapon-strength.md). `Whale_Drop` is still there on the F1 page Weapon strength.

**She lands exactly 1.0 s into `Whale_Drop`.** Deal the damage and swap the surfers there.

| Seconds | `Whale_Drop` | Start at this moment |
|---:|---|---|
| 0.0 | Appears 44 m up | Ring and shadow. `Signal_Call` about 0.4 s earlier |
| 1.0 | **Belly flop** | Damage, `Splash_Burst`, puddle, `Squashed_Splat`. Hide ring and shadow |
| 2.2 | The peg drops back in and stops the jet | |
| 3.2 | Leaves the ground | |
| 4.3 | Out of sight | |
| 3.4 to 5.0 | The four stuck surfers flutter down | |
| 5.2 | Ends | Remove her |

| Clip | Frames | Type | |
|---|---:|---|---|
| `Whale_Drop` | 156 | Once | The whole thing, movement included |
| `Whale_Fall_Loop` | 12 | Loop | Falling on the spot, if the game moves her itself |
| `Whale_Flop` | 58 | Once | From the landing to the end of the bow |
| `Whale_Exit` | 68 | Once | Crouch, jump, stuck surfers fall |
| `Squashed_Splat` | 20 | Once | Pressed flat, still wobbling |
| `Squashed_Flat_Loop` | 30 | Loop | Lies flat, edges flap |
| `Squashed_Peel` | 47 | Once | Peels off the ground, head first |
| `Squashed_Walk` | 20 | Loop | Wobbles off, on the spot. Move it about 1.8 m/s |
| `Squashed_Flutter` | 36 | Loop | Drifts like a sheet of paper |
| `Splash_Burst` | 36 | Once | Starts at the landing |
| `Pool_Spin_Loop` | 60 | Loop | The whirlpool turns once. Scale it with the radius it needs |
| `Signal_Call` | 30 | Once | The lamp snaps up, wobbles, flashes, folds down |
| `Signal_Rest` | 1 | Hold | Lamp down, beam hidden. Always play this when idle |

## For the game code

- **Size.** At scale 1 the ring's outer edge is the 8 m hit radius, and her flippers span 16.1 m, so she fills it. Ring and splash scale by `radius / 8`. She, her shadow and her puddle scale by that times `Size` in `weapon_levels.csv`, so she's 5.4 m wide at level 1 and 11.5 m at level 5. [Why she's smaller than planned](../../docs/weapon-strength.md). Leave the squashed surfers at 1.
- **Ring.** Turn it slowly. Its words and arrows repeat four times, so one always reads the right way up.
- **Shadow.** Scale it from 0.2 to 1 during the fall. Its nose points to −Y, like hers.
- **Hills.** Ring, shadow and puddle are even round grids. Drop each vertex onto the ground plus about 6 cm, or use the PNGs as decals (17.28 m across at scale 1).
- **Direction.** Point her nose at the player. The face shows on landing, and the belly with the stuck surfers shows as she leaves.
- **Surfers.** On landing, swap each surfer who is hit for `Squashed`. Its feet are the origin, facing −Y, at the same height as the normal one. Survivors play Splat, Flat_Loop, Peel and Walk, then swap back. The rest fade while flat.
- **Flying ones.** `Squashed_Flutter` along any arc looks right for surfers at the edge.
- **Hidden parts.** Clips hide the jet, the stuck surfers, the splash and the beam by scaling their bones to 0.001, so always have a clip playing.
- **Overlap.** One drop lasts 5.2 s. With two whales at level 5, or in the Tsunami, several are out at once.

## On the buggy

| Part | X | Y | Z | Where |
|---|---:|---:|---:|---|
| `WhaleSignal` | 0.86 | −1.20 | 1.14 | Left front wing |

![The whale signal with the six other parts, resting and calling](renders/on-the-buggy.png)

Same space as the table in the weapons README. It was tested against all six other parts in five poses and touches none. `more-weapons/README.md` has the table with every weapon's place. Bones: `root`, `swivel`, `lamp`, `beam`. The beam is its own mesh, 6 m long, with a see-through, glowing material.

## Materials

The whale has two: her own atlas (4096 px colour, 2048 px roughness and normal) and the squashed surfer's picture. The lamp has two that share one 1024 px atlas: painted, and glowing glass. The other pieces have one each. All pictures are packed into the .blend files.

## Checks

`check.py` opens every .blend, imports its .glb into an empty scene and compares triangles, bones, clips and poses, and that the imported clips really move. It also checks that the light surfer has the same bones and size as the full one. Everything passes. At most four bones move any vertex. **Import into Unreal has not been tried.** There are no collision shapes and no light version of the whale.

Only the pictures and the video have the crowd, the boards on the ground and the camera shake.

## For whoever builds on this

The surfers' faces come from `surfers/crowd/source/maps/surfer-face.png`, the corrected mouth. `flat.py` takes the picture and `rig.py final` puts it on the four stuck surfers without baking the whale again.

## Rebuild

From this folder. `run.sh` runs one script in Blender in the background. Run them one at a time.

```sh
./source/run.sh flat.py                 # flat surfer, needed by the whale
./source/run.sh whale.py bake           # model and paint
./source/run.sh rig.py final            # whale.blend and .glb
./source/run.sh squashed.py
./source/run.sh outline.py && python source/marks.py
./source/run.sh effects.py              # marks and splash
./source/run.sh pool.py                 # the whirlpool
./source/run.sh signal_lamp.py && ./source/run.sh fit.py
./source/run.sh icon.py 21 && python source/finish_icon.py work/icon_021.png
./source/run.sh clean.py                # takes local folder names out of the .blend files
./source/run.sh check.py
./source/run.sh coast.py still 58 100 96 renders/whale-drop.png
./source/run.sh coast.py film 1 199 && ./source/run.sh film.py
```

`coast.py` uses `work/map-coast.blend` if there is one, a private copy for when the map is being rebuilt, and otherwise `map-coast/map-coast.blend`. The spot is picked by road and point number (`SITE`), so choose a new one with `coast.py probe` once the roads change.

The kit and clip helper come from `bosses/source`. No downloaded models or generated images.
