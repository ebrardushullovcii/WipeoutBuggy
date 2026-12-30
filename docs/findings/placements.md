# Placement check for rounds and original races

The 30 December pass looked at 46,573 exported placements across 15 levels. It found 137 scenery objects to adjust in rounds and 43 in the original races, plus one race item box whose model cut into a ramp. Counts below are objects changed. A building with separate windows counts once. Moving one of two overlapping objects counts once.

## Repeat it

From the repository root with Blender 5.3 on PATH and the race export's SciPy and scikit-image installed for its Python, run

```
python Game/Tools/check_places.py
```

Append names to narrow the run, for example `Corn AbandonShip`. See [how to run](../how-to-run.md) for installation paths and the F1 **Inspect scenery** camera. Each level gets its own CSV in the ignored folder `notes/places`. Run the same command after changing a level. The extra `-new.csv` file then lists just the new and changed measurements since the previous run. The script runs the real export in memory, one level at a time. It leaves the source art and the normal export cache alone.

Use the coordinates in the reports to review the scene. They use Blender axes in metres. Gaps use samples from the bottom and rim of a mesh. Wall checks cast sideways through the back of a frame. Road checks sample the centre four metres of each round route and the width of each race road and shortcut. Overlap checks use bounding boxes to select neighbours and test their triangles. A row calls for inspection. For example, a roof above a road, a planter under a flower and a buoy over the seabed can all produce rows. Small features between samples and parts joined into one mesh can escape the checks.

## Round maps

| Level | Changed | What moved | Art to export again, relative to `art/` |
|---|---:|---|---|
| Coast | 12 | Six pairs of palms and myrtles on the outer rocks | `map-coast/map-coast.blend` |
| Redwater | 10 | Three boats on the dry starting grid, a cactus, three clumps of flowers and three signs 34 cm from their walls | `map-redwater/redwater-look.blend` |
| Dam | 24 | Ferns along the seam with the outer land | `map-dam/map-dam.blend` |
| Ship | 0 | The cabin roofs form a driving route. The flowers stand in boxes | None |
| Corn | 69 | 62 trees, five cows, a tractor and a farmhouse with its windows | `map-corn/corn-look.blend` |
| Airport | 4 | Extend both legs of each taxiway sign to meet the slope | `map-airport/map-airport.blend` |
| Ski | 18 | 13 firs outside the play bounds, four chalets with their windows and a slope flag on road two | `map-ski/ski-look.blend` |
| Moon | 0 | The lever turns on its post and the floating props in the sky are intentional | None |

Use `Game/Tools/export_art.py` and `Game/Tools/round_scenery.csv` together. From Game/Tools run `.\Import-Art.ps1 -Only map -Map Corn` once for each changed level, replacing Corn with its name. Use a fresh Blender export. The changes affect level placement and four Airport meshes named `Way_sign_0_float` through `Way_sign_3_float`. Paired diagnostic views are in the affected map folders under `renders/placement-check.jpg`.

All 296 tower markers had a connected approach when unlocked. The test reserves one grid cell on each side of a route from the start area, then looks within five metres of each marker and two metres of its height. It checks each water stage, including Dam’s changing shoreline, and both Airport grids. Six Dam sites were isolated before their unlock waves. Four gained access at stage 4 and two at stage 11. The 96 chest coordinates and walking grid fingerprints matched the passing buggy trials in `data/loot-checked.json`. The walking check alone missed Coast 03 and 08, Redwater 04 and 05, and Dam 08. The road to a roof or bridge and the flight of the car can differ from a walking route. Coast's Spray sits above the blowhole and Spring is in the pool above the falls. Those chest spots stayed as authored. The checker reads the saved trials. To drive them again with fresh harness maps run `python harness/harness.py chests`. The walking check cannot establish that every car or every tower type fits.

## Original races

| Level | Changed | What moved |
|---|---:|---|
| SaltRush | 0 | Spectators carry boards. Flags attach to bridge supports |
| PipeDream | 0 | The front row carries the Pool Roofs shortcut. The hillside intersects the backs of five solid houses across the street. Raising them would change collision |
| DownTheDrain | 1 | Only the drawing of the item box above the second roof ramp rises. The pickup and the rivals' target stay put |
| AbandonShip | 21 | Three cabin doors, eight deck signs, three kitchen menus, two stacks of plates, one fridge, a trolley, a table, a duck boat and a group of trees. Two menus on tight bends are smaller |
| ShortCut | 7 | The cow stand, two cows, a baggage train and three blossom trees |
| FinalBoardingCall | 9 | Three bollards and six hangars |
| BlackRun | 6 | Five roadside posts and a snowman at the edge of the shortcut |

Rebuild only the four scenery levels with `build_race.py`, `original_scenery.py` and `race_scenery.csv` together. With current original meshes and layouts in ArtCache use `.\Import-Race.ps1 -Only map -Track AbandonShip -NoExport` for AbandonShip, ShortCut, FinalBoardingCall and BlackRun. The layout inputs are `race_AbandonShip/layout.json`, `race_ShortCut/layout.json`, `race_FinalBoardingCall/layout.json` and `race_BlackRun/layout.json`. If the original caches are missing, use `-Only track,map` and omit `-NoExport`. The long levels skip this pass. The race folders under `art/` contain the corresponding `renders/placement-check.jpg` views.

Of 356 race pickups, one was at a roof ramp. The model's centre was 17 cm above the roof tiles, with the lower part inside them. Recompile for the drawing fix and the F1 controls. DownTheDrain needs no level or art import. Its comparison in `art/race-drain/renders/box-over-roof.jpg` uses the frame dimensions. The drawn lift is measured against the solid ramp at race setup. F1 **Race** switches it off and on.

The pictures are flat-colour geometry views, with selected objects in orange. The blue strip on the Ski comparison marks the tested corridor. These checks used the Blender export and local C++ syntax checks. An Unreal build and a look in the rebuilt levels are still needed. Physics props such as loose chairs, pots and suitcases, planned jumps and closed exits keep their original gameplay placements.
