# Redwater • first drive

Open **map-redwater.blend** in Blender 5.3.1. This is a playable layout study. The mine, tank, mill and arches are simple volumes. Sand ships, sandboards, planting, props and finished architecture are deliberately left for the art pass after the coast drive.

![Redwater route plan](renders/route.png)

[Six driver views](renders/driver.jpg) · [Garage](renders/01-garage.png) · [Mill](renders/02-mill.png) · [Mine](renders/03-mine.png) · [Wash](renders/04-bed.png) · [Cannon](renders/05-cannon.png) · [Mesa](renders/06-rim.png)

## First lap

Start south of the tank facing north. Go through the garage to repair or turn off before the entrance. The bright, curved roads are fast hard ground. Soft yellow basins offer shorter crossings with a penalty for stock tires. The hard orange riverbed is a continuous 1,193 m loop under the two stone arches. The shore of the playable space is the edge of the desert, 6 m inside the ends of the terrain grid. The high blocks in the distance are backdrop.

Open the approaches in order. Each run ends on its own side of the tank. Route distance is measured in 3D.

| Road | Spawn X, Y | Length | At 4 m/s | Max grade |
| --- | --- | ---: | ---: | ---: |
| 1 · Salt Flats | −254, −126 | 298.3 m | 74.6 s | 21.9% |
| 2 · Kiln Bend | 250, −72 | 305.0 m | 76.2 s | 17.0% |
| 3 · Old Mine | −255, 72 | 326.7 m | 81.7 s | 17.9% |
| 4 · North Rim | 105, 203 | 242.6 m | 60.7 s | 22.8% |

- Take the mine between the two bends of road 3. Its 141 m line replaces about 195 m of road. The tunnel itself is 68 m long and 24 m wide. Its underside is 4.6 m above the nominal floor.
- Go east along Y −113 to jump onto the mill. At 60 and 75 km/h all three roofs link, each 1.55 m lower than the previous one. The gap is 7.5 m. There is no underfloor space. At 95 km/h the car clears the first roof, so slow down for its prize.
- Start the long jump eastbound at −43, −181. The airborne prize is 31 m past the lip at the height of the 95 km/h flight. At 60, 75 and 95 the predicted ranges are 27.1, 38.5 and 57.4 m. A new car can land safely. Boost alone takes it below the high prize.
- Cross the basin from the cannon at −172, 24 to the shelf at 141, 24. The design flight takes 6 seconds over 313 m. Its centre line reaches Z 52.3 m. Interior sightlines leave the tank in view.
- Loot 01 and 02 mark the two main mesas, 03 and 04 the first and last roofs, 05 the tunnel, 06 the wash arch, 07 a low dune, 08 the northeast table, 09 the cannon landing, 10 the north rim, 11 the west table and 12 the long jump.
- The gate stands at 224, 14. Raise **LOCK • rising barrier** by 6.2 m after victory. Transfer at 258, 14 facing east. Check victory at transfer as well, since it is possible to drive around the post.

## Import

This build uses the same 12 collection names and all 121 gameplay names as **map-coast**. The Blender script appends just the marker collection, substitutes every transform and replaces the path points. It keeps the original group footprints, local outlines, route numbers and square numbering. Coordinates are metres, Z up, forward local +Y. The stock game exporter reads the layout without a schema change.

| In collection 11 | Meaning |
| --- | --- |
| Tank, PlayerStart, Garage_Entry, Garage_Repair, Garage_Exit, GarageLine | Ground pivot at (0, 0, 8), start 44 m south, through lane on X 0 |
| Spawn_01…04, SurferPath_01…04, Attack_01…04 | Dry landings, ordered 3D POLY paths and four attack points |
| TowerSquare_01…35 | 8 × 8 m pads, 11 singles and 24 linked. Use the local rotation and group property |
| TowerGroup_01…10, GroupOutline_01…10 | Seven pairs, two trios and a quad. 18 m spacing in a group and at least 24 m between unlinked centres. Outline is closed POLY |
| Loot_01…12 | Nine on terrain, two on roofs, one airborne |
| Launch_PearlKey, Launch_GullKey, Launch_NetLoft, Launch_SunLoft | Coast-compatible legacy identifiers for east mesa, west mesa, mill and long jump |
| RaceGate, RaceTransfer, Recovery_01…30 | Victory blocker, onward transfer and facing-aware reset points |

**PC settings.** Point the map import at this scene and keep a separate Redwater destination. The future gate destination **race-redwater** is provisional. Keep the gate locked until the next race exists. The stock game importer treats the **Blowhole • spring** cylinder as its geyser actor. Its trigger radius is 4 m. Apply the single [launch setting](launch.json) to Redwater only. The stock importer reads geyser_launch_mps from map settings and ignores per-object velocity. The shared coast default only travels about 26 m and does not make this crossing. No game files were changed.

**Collision.** Use the ground, tank base, garage sides, mill volumes, mine, arches and gate. Tower squares, outlines, prizes, cannon art and flag blocks have no blocking response. Treat collection 12 as the healthy tank proxy. Collection 09 sits outside play. The terrain uses one Dye vertex colour layer. The supplied game exporter classified **71,911** slow sand faces and **166,097** hard dirt faces, with no mud or grass. The four lane centres, wash and mine stayed entirely on hard dirt.

## Replay

[Full measurements](drive-results.json). The checks read back the game's GLB ground, compare every exported vertex height with the simulation grid and reconstruct traction from exported material assignments. Four road centres, the mine and the wash passed at 60, 75 and 95 km/h. Each route run sampled its path at 60 Hz. The steepest route grade was 22.8%.

A connected-space test rotates a 2.5 × 4.5 m car inside a 2.58 m radius, reserves that clearance around solid footprints, and rejects grades over 62%. It checks terrain cells at 1 m intervals. There were no isolated driveable cells. From PlayerStart it reached every sampled road point, all squares, all ten group centres, all resets and the nine ground prizes with the barrier down, plus the transfer after opening. Separate ballistic tests cover the roof and airborne pickups, using a 2.8 m wheelbase and gravity of 9.81 m/s².

The random test repeats the same 4,000 starting positions and headings at each speed. Each drive ends at its first hard contact, the desert boundary, or 160 m. Boundary exits are counted separately. After a stop the car probes 16 directions out to 4 m from the last clear position. A wedge means none led out. The sand speed multiplier is 0.87 from the stock buggy settings.

| km/h | Mean travel | Median | Full 160 m | Boundary | Solid stops | Grade stops | Wedged |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 | 115.5 m | 152.4 m | 1,920 | 1,515 | 565 | 0 | 0 |
| 75 | 115.6 m | 152.9 m | 1,925 | 1,516 | 559 | 0 | 0 |
| 95 | 115.8 m | 153.4 m | 1,931 | 1,515 | 554 | 0 | 0 |

**Limits.** A grid and a simplified vehicle cannot prove that every possible pose is escapable. These checks use ground heights, expanded wall footprints and ideal ballistic travel. They omit suspension, real tire forces, midair contact with overhead beams, other cars, deployed towers, controller input and the live gate and cannon scripts. Roof-to-roof clearance at 60 km/h is only 0.56 m on the two final gaps. Check those and the cannon with the stock buggy in Unreal before dressing the town.

## Reproduce

Run from this folder with the sibling map-coast folder present and the code and art checkouts adjacent. The external Python steps use NumPy, SciPy and Pillow. Blender provides its own Python. On Mac set LABEL_FONT to a local bold TrueType path before the last command.

```powershell
python source/land.py
blender -b --factory-startup -t 3 --python-exit-code 1 -P source/build.py
blender -b map-redwater.blend -t 3 --python-exit-code 1 -P ../../WipeoutBuggy/Game/Tools/export_art.py -- map work
python source/verify.py
python source/replay.py
blender -b map-redwater.blend -t 3 --python-exit-code 1 -P source/photo.py
python source/atlas.py
```
