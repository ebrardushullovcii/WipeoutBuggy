# Salt Rush

Eight racers leave Sunbreak Cay at Duck Derby and finish in the red canyon at Tank 02. Open **race-coast.blend** in Blender 5.3.1. One unit is a metre, Z up, sea level 0. The opening straight points along +X. Local +Y on each gameplay marker points forward. The track and the **kit.blend** yard are self-contained.

![The wider Needle Pier fork](renders/after/drive-pier.png)

[Compare all six driver views side by side](renders/driving.jpg) or [see the course from above](renders/overview.png).

| Driver view | Original | Revised |
| --- | --- | --- |
| Needle Pier | [Before](renders/before/drive-pier.png) | [After](renders/after/drive-pier.png) |
| Flume Nine | [Before](renders/before/drive-flume.png) | [After](renders/after/drive-flume.png) |
| Glass Falls | [Before](renders/before/drive-falls.png) | [After](renders/after/drive-falls.png) |
| Dry wash | [Before](renders/before/drive-wash.png) | [After](renders/after/drive-wash.png) |
| Twin arches | [Before](renders/before/drive-canyon.png) | [After](renders/after/drive-canyon.png) |
| First drop span | [Before](renders/before/drive-drop.png) | [After](renders/after/drive-drop.png) |

## Route

The centre line is unchanged in plan. Stations run from 0 to 1,925.59 m. With the revised launches the three-dimensional length is 1,937.93 m, measured over 20,000 positions with straight chords across gaps. The rear grid adds 24 m. Running at 24 m/s takes about 81 seconds from the stripe without acceleration or combat.

| Racing surface | Original width | New width |
| --- | ---: | ---: |
| Main sand, minimum | 14.5 m | 20 m straight, 23.2 m in tight bends |
| Needle Pier, stations 88–318.10 | 4.84 m | 13 m, opening to 24 m |
| Flume Nine, stations 1201.89–1436.88 | 4.04 m | 12 m, opening to 23 m |
| Launches | 15.65–17.15 m | 30 m wood plus two 12 m sloping sand shoulders |
| Receiving lanes at the ledges | 18–20 m | 20 m trail on a 66–68 m recovery apron |

Needle Pier saves 44.95 m and Flume Nine saves 48.63 m in plan. Both routes still fit between compulsory gates. Trunks, rock and buildings frame the action in groups. Rock placements fell from 1,883 to 218, palms from 175 to 77, and boathouses from eight to three. The remaining houses have solid plinths, flat roofs and an approach bank beside the grid. The sea floor continues across the whole terrain, including a wading shelf, a descending sand bed and a separate plunge pool at Glass Falls. Median submerged depths at 0–9, 9–30, 30–60 and over 60 m from the shoreline are 0.21, 2.04, 6.49 and 11.78 m.

## Rhythm and speed

[Before and after from the driver's seat](renders/speed.jpg)

The track was safe but flat: three big jumps and long quiet stretches between them. Now 21 crests keep the pack hopping. High ones, 1.9 m, stand on the straights, where a flying car stays on the road. Low rollers, 0.9 m, lie in the bends. The start grid, the forks, the drop spans and all landings stay clear. `crests` in **source/route.py** holds the list.

Striped kerbs follow both edges, faint bands cross the sand, and **PASS_Post** stands every 9 m on both sides. All of it rushes past and can be driven through.

**source/pack.py** races the coast's test car over the shapes the game collides with. Every driver weaves, drifts across the road and gets shoved sideways five times a lap.

| 100 laps each | 60 km/h before | 60 km/h now | 75 km/h before | 75 km/h now |
| --- | ---: | ---: | ---: | ---: |
| Finish the lap | 100 | 100 | 99 | 98 |
| Time in the air | 4% | 8% | 6% | 15% |
| A jump every | 632 m | 196 m | 646 m | 130 m |

- Both shortcuts: 360 of 360 runs get through at 60, 75 and 95 km/h.
- All three big jumps work from 45 different angles and lines at 55, 60, 75 and 95 km/h: 100% get across and keep driving.
- Every crest with boost, 95 km/h, 21 lines each: none leave the road.
- A car that holds 95 km/h through every bend flies off somewhere: 0 of 100 laps finish, 59 did before the crests. Boost lasts about three seconds, so nobody drives like that, but it is the price of the crests.

**Marker heights.** The crests lift 138 markers by up to 1.6 m. No marker moved sideways. [The list](marker-heights.csv) has all of them.

Collection 08 is pass-through. **FLY_Cone** (96) and **FLY_Tires** (45) are loose pieces with ground pivots. Toss them locally on contact without a blocking response. **PASS_Post**, **PASS_Fan**, **PASS_Palm**, **PASS_Saguaro**, arches, ropes and flags are scenery. Only palms in 05 get trunk collision. Reuse each fan pose as a shared mesh or substitute a small animated crowd at distance. On PC replace close spectator poses if necessary to meet the frame budget. Re-read gate widths, keeping a minimum 14 m either side for a car passing on the shoulder.

## Unreal handoff

- Keep the 13 collection names, all 353 marker names, ordered gates, eight grid slots, 44 items across 11 rows, and all three DROP transforms, pivots and releases. **[Marker changes](marker-changes.csv)** lists the 29 moved positions in Blender metres plus 16 wider CP triggers. Grid, checkpoint, item, main line and main reset positions are unchanged in X and Y. Re-read CP clear_half_width and use the revised jump lip and recovery transforms.
- Use collection 01 for ground and the upper surfaces in 02 for continuous driving collision. Weld coincident plank edges. Keep the ramps, sand wings and boardwalk tops open at the sides. Avoid a convex box around any entire crossing. Quays, bents, posts under the planks, corner trim, signs, flags and paint are visual. The landing flags mark the trail on the broad apron. Disable collision for the entire flag including the pole. Use a flat solid volume down to ground under each cabin. Omit stilts and small fittings from collision. Cull unseen distant rock and keep the high arch lintels cosmetic.
- Fixed trestles in 07 now stand 20.8 m from the centre. Keep the original independently falling cargo in 09 at stations 657, 818 and 1470. Releases remain 7 m ahead. Frame 1 is intact. Discard the staged collapse animation for gameplay. The gaps beside a dropped span are deliberate escape routes.
- **[Recovery bands](recovery.json)** gives limits in metres for the 26 paired catches. On a jump, measure along and right from the lip. On a shortcut, measure along the chord from the fork and out from the variable deck edge on the stated side. Sweep the wheel contact plane against the bands. Trigger only on the active branch, below the specified height and off the live road. Cover forward progress during a reset with at least the corresponding travel time so missing the deck cannot save time. Follow the marker's target, retain forward travel, and use a clear lateral slot if another car occupies it. For deep water, an overturned or stuck car or a missed band, use the nearest clear of 36 main resets within the current gate interval. Keep the shallows driveable. These are authored targets and extents. Unreal handles the trigger and respawn.
- Keep sea level at world Z 0. Use the submerged ground for water depth. Replace the two display sea skins with the runtime water and retain the falls. Use Dye and Tread on the sand. The nursery meshes now have their final names in 05 and 06. Read the matching LODs in **../plants** by base name, with shared two-sided opaque material, linear vertex RGB and alpha for wind. Only 05 palm trunks need plant collision. The old agave lookup is unnecessary on this revision. Kit yard assets include the three new saguaros.
- Collection 11 is still a staging layer of cars, riders and debris. Hide it for gameplay. The terns in 12 have a looping flight path. Cameras in 13 are for reference.

## Eight-car replay

This earlier test ran before the crests were added. The one above replaces it for the main road.

The geometric replay uses the original and revised Blender placements, measured strip widths and authored ground profiles. For each speed it advances six 2.5 m buggies and two 3.2 m test vehicles at 100 Hz. The stress line starts eight abreast with 3.45 m spacing. Each bypass runs four pairs with an 8 m stagger and a lateral weave. A stop is first contact with a solid proxy or the outside wheel running off a bridge over a drop greater than 65 cm. A wedge is a stop where all three 4 m reverse probes are obstructed.

| Test at 60, 75 and 95 km/h combined | Original | Revised |
| --- | ---: | ---: |
| Main road stops | 18 / 24 | 0 / 24 |
| Needle Pier stops | 24 / 24 | 0 / 24 |
| Flume Nine stops | 24 / 24 | 0 / 24 |
| Wedged among stopped cars | 3 | 0 |
| Successful ramp trials | 62 / 360 | 360 / 360 |

Ramps are tested separately. Each lip sees five packs at each speed, straight, angled 16° either way and cutting in from either shoulder out to 24 m off centre. The deliberately wide lines exceed the old ramps. They measure tolerance to bad entries, not the odds of failing in normal play. Launch follows the last 2.8 m of wheelbase with gravity 9.81 m/s². The test projects flight onto the receiving curve in 10 cm steps. A high approach step, unsupported lip, obstacle or missed landing fails the trial. For the new track each projected flight must also clear both possible triangulations of the ground under the gap. The recovery check samples along each shortcut edge and up to 2 m outside it. All drops greater than 65 cm there must lie inside a catch band.

| Lip | Gap | Straight clearance at 60 km/h, old → new | Worst new clearance at 60 including corner cuts | New landing range at 60–95 |
| --- | ---: | ---: | ---: | ---: |
| Glass Falls, 382 m | 18 m | 1.81 → 2.75 m | 1.65 m | 23.1–57.7 m |
| Dry wash, 1012 m | 12 m | 0.97 → 2.96 m | 2.15 m | 21.3–54.7 m |
| Twin arches, 1656 m | 16 m | 1.15 → 2.51 m | 1.52 m | 21.9–56.1 m |

[Detailed results](drive-results.json) separate the three speeds. Steering follows planned lanes with fixed speed. No suspension, tyre slip, drag, car-to-car impulses, firing or falling bridge physics are simulated. Solid footprints are conservative cylinders with height limits. Verify lateral handling, high-speed touchdown and recovery timing in Unreal.

## Rebuild

The environment uses 2,639,689 unique triangles and 4,874,668 across all placements, down from 5,664,342 expanded. The 18-piece yard is 122,951 triangles. Collection 11 is excluded. There are 51 packed file images in the track. All art comes from this project, including the Sunbreak second-version kit and helpers, plants, hero buggy, Nana Nitro and surfers. Text on models uses Blender's built-in font.

From this directory with Blender 5.3.1, NumPy, SciPy and Pillow available, run these commands. The baseline step reads the two original files from Git history into work/before and recomputes their ground. It requires the original art history and can be omitted along with both snapshots, drive and handoff for a normal rebuild.

```powershell
python source/baseline.py
python source/route.py
blender -b --factory-startup -t 3 --python-exit-code 1 -P source/build.py
blender -b --factory-startup -t 3 --python-exit-code 1 -P source/verify.py
python source/clearance.py
blender -b --factory-startup -t 3 --python-exit-code 1 -P source/snapshot.py -- before
blender -b --factory-startup -t 3 --python-exit-code 1 -P source/snapshot.py -- after
python source/drive.py
python source/handoff.py
```

For the test above, run `source/solids.py` in Blender on the finished file, then `python source/pack.py work/collision-race.npz`. It needs Numba and the sibling map-coast folder.

Run source/render.py in Blender with DEVICE=CPU or OPTIX. VIEWS is a comma-separated list of camera or driver names, PCT is resolution percentage, SPP is sample count, OUT is a folder, and TRACK selects the input blend. Use DRIVE=1 to hide the staging layer for driver comparisons. Run source/chart.py once on the raw 1600 × 1000 overview with LABEL_FONT pointing to a local bold TrueType font.
