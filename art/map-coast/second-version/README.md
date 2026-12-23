# Sunbreak Cay · Wipeout Buggy

Open **map-coast.blend** for the island and **kit.blend** for the 65 reusable assets. The earlier map, source and renders are intact in **first-version**. The new map covers the same 216 × 216 m including the underwater margin. One Blender unit is one metre, +Y is north and the sea is at zero.

The old summit was 54.98 m. The new ground runs from −5.72 m underwater to +16.43 m. About 83% of exposed land lies between 5 and 20 m. The low approach from the ship leads to a 30 m wooden bridge, then the road dips and crests through the meadows to a pennant gate near (−3, 84). The lighthouse trail turns south at (51, −9). A cache sits beside the light.

The six 1600 × 1000 PNGs in **renders** match the named cameras. Collection 08 holds the water cannon, 40 surfers and three posed instances of the same car with Nana Nitro seated. Hide that collection for the empty map. The render script only shows the matching car on each driving shot. It adjusts mist distance per camera. There is also a spare close camera by the crab.

## Driving lines

The main road is 367.2 m, with a peak longitudinal angle of 15.5° including both wheel lines. The lighthouse track is 50 m and peaks at 14.5°. Both were sampled every 25 cm along the centre and at ±1.22 m, using a two-metre pitch measurement and the deck height over water.

The grid beside the eastern bend runs from X 18 to 42 and Y −7 to 9 at 11.25 m. It fits six 8 × 8 m squares. The cannon is in the south middle cell at (30, −3).

The three cuts below use the shape of the ground itself. Travel distances are horizontal. The last column gives the farthest and nearest touchdown across three test lines at 17, 19 and 21 m/s.

| Shortcut | Run-up to takeoff | Centre at 19 m/s | Full range at 17–21 m/s |
|---|---|---|---|
| Gorge, east | (−37, −44) to (−8.5, −44) | 27.1 m | 23.9–30.6 m |
| West meadow, north | (−31, −32) to (−31, −7) | 27.9 m | 23.9–32.1 m |
| North bend, north | (−25, 34) to (−25, 48) | 22.3 m | 19.2–27.6 m |

The gorge runout sweeps left onto the eastern road. The west meadow hops from the beach approach to the inland S-bend. The north cut skips the long loop and rejoins the exit straight. The two meadow crossings are also traversable at ground level. Seven-metre-wide strips on the west and north cuts peak at 28.9° and 28.8°. The gorge landing strip, X 14 to 31, peaks at 12.7°. All three are clear of the sampled solid footprints.

The check uses the last 2 m of slope, a point launch, gravity of 9.81 m/s² and no drag. It compares the arc to ground every 5 cm on centre and ±2 m, at 13 through 23 m/s in steps of two. It also checks the three lines against approximate solid prop footprints. At 13 m/s the gorge trajectory hits the bank. At 15 m/s it only just gets across. The north cut can carry past the road at 23 m/s. These estimates need suspension, grip, collision and boost testing with the real vehicle.

## Ground access

The half-metre grid gives 28,294.5 m² of exposed land, excluding the spring. With a **30°** limit on the steepest local slope in any direction, 81.2% qualifies. Excluding approximate solid footprints leaves **75.8%** overall and **72.4%** away from the two roads. Small rocks, flowers and low plants count as passable. The tower counts as solid.

A stricter check requires the buggy centre to be 1.5 m clear of steep ground, water and prop footprints, then flood-fills from the bridge deck. **57.2%** of the dry area remains available for a connected centre line under that test, including 12,585 m² off the roads. The margin counts both sides of every narrow shoulder, flag and post. It excludes the start of the road in the surf and the final metres of trail at the lighthouse foundation. This is a conservative routing estimate. It does not predict steering radius or crowd behaviour.

## Geometry and materials

| Mesh group | Triangles |
|---|---:|
| Ground | 373,248 |
| Main road | 42,896 |
| Lighthouse trail | 3,306 |
| Kit, counted once each | 77,234 |
| Environment, unique meshes including sea and sky | 1,013,507 |
| Environment, all placements | 2,738,911 |
| Buggy with seated Nana, per placement | 168,992 |

The totals overlap. The environment excludes all of collection 08. Mesh instances share data. The separate terrain, road skins and water are in collections 01 and 02. Use terrain and a separate deck collider for driving. Assets use local ground or waterline origins with buried roots and footings where appropriate. Repeated natural pieces vary by mesh, rotation and scale. The ground uses the Dye vertex colour attribute. The roads add a Tread vector attribute for worn tread colour and inward bump. No raised strips are used.

All 53 file images in the scene are packed. Recreate the procedural materials, wind, two-sided foliage, water and collision when moving to Unreal. The dense render scene has no runtime LODs or performance measurements.

## Sources and rights

The environment uses the original Sunbreak Cay scripts and custom geometry, colours and shaders made for Wipeout Buggy. No downloaded packs, external textures or new licence obligations.

- hero-buggy/buggy.blend supplied HERO BUGGY.
- drivers/nana-nitro/nana-nitro.blend supplied the Seated action evaluated at frame 1 and baked into a local mesh in the car collection.
- surfers/surfer.blend and surfers/tower-breaker.blend supplied sampled walk poses with boards.
- water-cannon/water-cannon.blend supplied the tower.

## Rebuilding

Use Blender 5.3.1 with the sibling art folders present. Run `zsh source/rebuild.zsh` from map-coast to replace the new blends, reports and stills. The script uses three CPU threads and 16 samples. Use `zsh source/assemble.zsh` for just the blends and checks. The blends open without the scripts. See work/checks.txt for the route and trajectory samples, work/clearance.txt for coverage, scene and packing checks, and work/kit.txt for individual counts.
