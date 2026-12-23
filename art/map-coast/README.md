# Sunbreak Cay · the playground

Open **map-coast.blend** in Blender 5.3.1. **kit.blend** holds the single pieces, marked as assets. Both files are self-contained.

![Sunbreak Cay from above, with the four roads, tower squares and loot](renders/plan.png)

One Blender unit is one metre. North is +Y, up is +Z and sea level is 0. The ground covers X −364…374 and Y −156…436 with the sea floor. The dry island is where it was.

![Before: the first version from the driver's seat](renders/before-hills.png)
![After: the same spot](renders/seat-hills.png)

More pairs from the same seats are in **renders**: `before-…` and `seat-…` for the town, village, ship, bridge, gate, meadow and pasture.

## What it is for

You can go flat out in almost any direction, and wherever you look something invites you to jump. The first version was full of trees, rocks and scattered houses. Now the dense places are few and the hills between them are open.

| Place | What you do there |
| --- | --- |
| **Town**, X 112…180, Y 161…221 | Eleven joined houses with flat roofs in three rows. Rows step down from north to south (12.8, 10.8, 9.4 m), so a new, slow car hops down from row to row. Striped launch humps on the lower roofs throw it back up again, and coming from the north you land on their long, soft backs. Streets are 12 m wide |
| **Village**, X −125…−73, Y 60…96 | Five houses in two rows below West Bluff |
| **Banks** | Seven long, smooth curves of grass run up to a roof edge. The top is rounded, so a car stays on the roof |
| **12 beach-ball kickers** | Round ramps, 24 m across and 2.3 m high. They throw you whichever side you come from |
| **Four ships** | Up the bow, over the deck, off the stern and onto a sandbank. The shallows lead back to the beach |
| **Gorge** | The big jump is twice as wide. The bridge is 13.6 m wide and has low rounded edges instead of posts |

Both neighborhoods lie in hollows with their streets at +5.6 m, so the roofs are level with the hills around them. House walls are the only new upright faces. A plank bridge joins the two blocks of the middle row.

## A round on the island

Start on the south garage straight facing north. Open the roads in number order as waves grow.

| Road | Landmark and approach | Spawn X, Y | 3D length | Surfer at 4 m/s |
| --- | --- | --- | ---: | ---: |
| 1 · Shipwreck | Southwest beach, bridge over the gorge, east bank | -157, -46 | 346.4 m | 86.6 s |
| 2 · Beacon | East beach, striped light, fast uphill hook | 226, 21 | 230.0 m | 57.5 s |
| 3 · Orchard | West beach, citrus orchard, two sweeping bends | -219, 168 | 296.2 m | 74.0 s |
| 4 · High Tide | North cove, wind pump, descending S near the rear door | 113, 283 | 277.6 m | 69.4 s |

Only road 1 changed: the crest near (45, −13) is now one long dip. Its path was resampled, and nothing moved sideways.

## Where towers go

There are **35 level 8 × 8 m squares**: 11 stand alone and 24 belong to 10 linked groups. Two finished towers in a group can merge into one, and an extra-large tower can take the whole foundation.

| Group | Kind | Covers | Center X, Y | Squares |
| --- | --- | --- | --- | --- |
| 01 · Garage Pair | 2 | Tank, behind the rear door | 54, 129 | 01 02 |
| 02 · Shipwreck Pair | 2 | Road 1, early | −99, −15 | 07 08 |
| 03 · Bridgehead Three | 3 | Road 1, after the bridge | 33, 10 | 09 10 11 |
| 04 · Crossroads Four | 4 | Roads 1 and 2, where they come together | 84, 50 | 12 13 14 15 |
| 05 · Beacon Pair | 2 | Road 2, inside the bend | 154, 69 | 16 17 |
| 06 · Orchard Pair | 2 | Road 3, early | −162, 118 | 23 24 |
| 07 · Citrus Pair | 2 | Road 3, second bend | −95, 133 | 25 26 |
| 08 · Twin Roads Three | 3 | Roads 3 and 4 | −37, 132 | 27 28 29 |
| 09 · Windmill Pair | 2 | Road 4, lower bend | 31, 185 | 30 31 |
| 10 · North Cove Pair | 2 | Road 4, upper bend | 30, 224 | 32 33 |

Single squares: 03, 04 and 05 at the tank, 06 on road 1, 18–20 on road 2, 21 and 22 on road 3, 34 and 35 on road 4. They stand exactly where they stood in the first layout.

**Spacing.** Neighbors in a group are 18 m center to center, which leaves 10 m between two squares of a pair. Diagonal squares in the group of four are 25.5 m apart. Squares that are not linked are at least 24 m apart, so a single never looks like part of a group.

**What is built.** Each group stands on one level sandstone foundation with a navy and yellow edge. A brass chain runs from every square into a ring in the middle, and head-high bollards with a lit chain link mark the inner corners for the driver. The chain is at most 0.4 m high. The buggy can drive between any two towers and across the middle.

**Do finished towers clear each other?** `source/neighbours.py` loads all eight tier 6 + tier 2 builds of the four towers and tests every pair of them at 18 m.

- 27 of the 36 pairs can never touch, with the heads turned any way and nodded fully up or down.
- The other nine were tested on real triangles with level heads in 15° steps. Five of them touch at some angles. Over all pairs, 0.7% of head angles touch.
- All five involve the water cannon. Two Tsunami Machines side by side overlap their waves by up to 3 m when both aim straight across the pair. A Boss Melter barrel can reach a neighboring water cannon, or a tier 6 freezer, when it points almost straight at it.
- None of the builds touches the chain or bollards.
- The test covers towers placed with the rotation of their square. That also points Livewire's charging boom away from its neighbors.

## Pickups and recovery

Gold chevrons and chests indicate possible drops. Treat them as pass-through previews.

| Loot | Marker X, Y, Z | How to get there | Speeds that reach it, km/h |
| --- | --- | --- | --- |
| 01 · Pearl Key | 131, -52, 6.1 | South from (131, 12) | 47, 60 |
| 02 · Gull Key | -126, 249, 6.1 | North from (−126, 186) | 47, 60 |
| 03 · Net Loft | -111, 66, 11.6 | East from (−172, 66) onto the village roof | 60 |
| 04 · Sun Loft | 128, 191, 11.6 | East from (66, 191) onto the town roof | 47, 60 |
| 05 · Light Ledge | 69, -69, 14.8 | Up the lighthouse hill from the north. **Moved** with the hill | 47, 60, 75, 76, 95 |
| 06 · Gorge Flight | 21, -44, 23.3 | East over the gorge from (−42, −44). **Moved.** Hangs 30 m past the lip, only for an upgraded car with boost | 95 |
| 07 · Spray | 13, -10, 12.9 | Ride the blowhole out of the ford. **Moved** with it | any (the blowhole throws you there) |
| 08 · North Cut | -25, 61, 15.6 | Take the meadow shortcut north | 47, 60, 75, 76, 95 |
| 09 · West Bluff | -106, 29, 17.1 | The western summit, above the village | 47, 60, 75, 76, 95 |
| 10 · Spring | 1, 18, 16.8 | The pool above the falls, from the north | 47, 60 |
| 11 · East Knoll | 94, 28, 17.0 | Cut east across the hills behind Beacon | 47, 60, 75, 76, 95 |
| 12 · Windmill | 66, 221, 21.8 | North over the pasture crest from (66, 160). **Moved.** Hangs 30 m past the crest, only for an upgraded car with boost | 95 |

A new car drives about 60 km/h, or 75 with boost. An upgraded one drives 76, or 95 with boost. The speeds come from `source/newcar.py`, which tries 47, 60, 75, 76 and 95. A fast car can fly over a low spot, so slow down for those.

The blowhole **Blowhole • spring** moved 2.65 m north to (6, −9.9), clear of the wider bridge. Launch velocity and trigger radius are unchanged.

## Unreal handoff

Keep the scene in metres and convert to centimetres once. Gameplay markers use local +Y for travel. All collection and marker names are the same as before, and the tower squares, groups, spawns, attack points, tank and gate have not moved.

**Solid:** the ground, trunks (only the trunk), big rocks (`Tuff`), `Town house 0–2`, `Roof wedge 18`, `18 low` and `8`, `Roof bridge`, `Beach-ball kicker`, `Reef runner • landing ship`, `The stitch • causeway`, `Salt Rush • arch`, `Salt Rush • departure pier`, `LOCK • rising barrier`, `Derby • far grid`, `Sunbreak Light`, `Wind pump` and the tank. Use their own meshes, because their slopes are what makes the car climb.

**Not solid:** everything else. That includes `Link • bollard`, `Link • chain`, `Link • lamp`, `Foundation •`, `Berth`, sails, flags, stakes, bends, chests, bushes, flowers and `Reef runner • sail and pennants`. Every object in collections 03, 04, 06 and 07 also carries a custom property `solid`, 1 or 0.

**One change the import needs.** `export_art.py` still makes the foundations and links solid. Add `|^link|^foundation` to `NOT_SOLID`. Without it the bollards keep stopping the car. In `trunk()`, change `startswith('Coconut')` to `startswith(('Coconut', 'Palm'))`.

**The ground is larger.** Its mesh grew from 544 × 452 to 738 × 592 m, so play bounds taken from its bounding box grow too. Outside the old edge there is only sea and four sandbanks.

**Depth.** The sea floor is real ground: 0–0.6 m of splash along the beach, gullies and offshore bars, then down to 8 m. The game puts the car back below 1.1 m, so the sea is the border. The river has five pools of up to 0.85 m, and the spring is up to 0.9 m deep. `Reef • tide` is the same water sheet over the new ground, coloured by depth.

**Plants** come from the **plants** folder. Each one is a shared mesh named like `Palm_00_LOD0`, on the map's own leaf material. The other distance levels and the trunk colliders aren't connected yet.  No two trunks are closer than 5.2 m.

**New markers.** `Recovery_25`–`28` stand on the four sandbanks, `29` in the town and `30` in the village.

**Lighthouse hill.** It stands 17 m further south, at (75, −71), with `Loot_05` on it. Where it was, a long slope falls away to the east. Whoever jumps the gorge at 95 km/h lands there softly and rolls down to the beach.

**Beaches** are light golden sand with a warm beige wet strip. They are painted paler than they should look, because the game makes colours stronger and more orange.

**Gone:** `Boathouse`, `Net shed • roof deck`, `Piles • fish market`, `Bridge • capstan`, `Ironwood knots`. `Launch_NetLoft` and `Launch_SunLoft` still mark the same two lips.

| Collection 11 object | Meaning |
| --- | --- |
| `Tank` | Ground pivot of High Tide at (32, 104, 17). Replace collection 12 with the game actor. |
| `Garage_Entry`, `Garage_Repair`, `Garage_Exit` | Y 88, 104 and 120 on X 32. The open doors support either direction. |
| `GarageLine`, `PlayerStart` | South to north service run and the first spawn at (32, 60). |
| `Spawn_01` … `Spawn_04` | Dry end of the four ship ramps, facing inland. Surfers and cars share a ramp 16 m wide. |
| `SurferPath_01` … `SurferPath_04` | Ordered 3D POLY curves from landing to attack, with route number, length and reference speed. Read points in spline order. |
| `Attack_01` … `Attack_04` | Targets on separate sides of the tank. Start spreading the front ranks before the end of the curve. |
| `TowerSquare_01` … `TowerSquare_35` | Centres just above the visual pads. Use the 8 m side property for the footprint. Route 0 means the shared base ring. Linked squares are **rotated**, so use the marker's rotation. `group` is the group number, 0 for a single square. `group_name` is the matching marker, empty for a single square. |
| `TowerGroup_01` … `TowerGroup_10` | Middle of each shared foundation, at pad height, turned like the foundation. Place a merged or extra-large tower here. `squares` and `routes` are comma-separated lists, `kind` is pair, trio or quad, `square_count` and `spacing_m` speak for themselves. `foundation_x_m` and `foundation_y_m` are the full size along the marker's own axes. `foundation_offset_x_m` and `foundation_offset_y_m` move that box off the marker, which only matters for a trio. `level_radius_m` is the largest circle that fits on the foundation. |
| `GroupOutline_01` … `GroupOutline_10` | Closed POLY curve round each foundation, 1 m outside the squares, for highlighting a group. `group` is its number. |
| `Loot_01` … `Loot_12` | Pickup centres, including four airborne targets. |
| `Launch_PearlKey`, `Launch_GullKey`, `Launch_NetLoft`, `Launch_SunLoft` | Centre and heading of each new island or roof lip. |
| `RaceGate`, `RaceTransfer` | Barrier at (198, 146) and transition at (232, 146). Travel east along +X to Salt Rush. |
| `Recovery_01` … `Recovery_30` | Upright resets near the ford, landing banks, service lanes, loot approaches and beaches. |

**Gate.** On victory, disable the blocker and raise **LOCK • rising barrier** 6.2 m along local Z. Keep the decorative gantry and the pier fixed. Gate the transfer by victory state even if a player drives around it. The matching duck gantry past the trigger is scenery for the handoff to **race-coast**.

The pier now lies on a causeway of sand with sloping sides, so nothing can drive under it.

## What was checked

`source/roam.py` lets a simple car drive off flat out from 4,000 random spots in random directions. Both maps get the same spots. It drives against the triangles the game collides with, loses speed in sharp kinks as measured in the game, and stops when a hit takes more than half its speed. "Old" is the map before this change.

| Speed | Old: stopped | Old: between stops | Old: first 200 m clear | New: stopped | New: between stops | New: first 200 m clear |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 km/h | 61% | 209 m | 45% | 25% | 773 m | 79% |
| 76 km/h | 59% | 222 m | 47% | 22% | 911 m | 82% |
| 95 km/h | 56% | 246 m | 50% | 20% | 1024 m | 84% |

- **Traps** (`source/traps.py`): crawl spaces lower than the car went from 25 places with 918 m² to 4 with 9 m². Gaps narrower than the car went from 83 to 11: five between rocks along the gorge walls, four beside the tank's garage and two beside the plank bridge.
- **Roofs** (`source/roofs.py`): all 18 hops from row to row work in both directions at 60, 76 and 95 km/h. Coming from the north, the car keeps 57, 72 and 91 km/h.
- **New car** (`source/newcar.py`): all four roads both ways, the bridge, the race road, the garage, the four ways out of the gorge from a standstill, and every ship and sandbank work at 60 km/h.
- **Faces** (`source/faces.py`): the houses, kickers, ships, bridge and pier turn their front faces out. Unreal draws and collides with fronts only.
- **Jumps** (`source/jumps.py`): ships, kickers, roofs and loot, straight and from odd angles. None of 576 angled runs onto a ship was stopped. The kickers were hit from 24 directions, up to 7 m off the middle: at 75 km/h 98% of runs flew, and 1.1% were stopped by something behind the kicker.
- The map's older checks for tower ground, air above the squares, slopes, jumps and connectivity still run. Their reports are in **work**.

These are checks on the geometry with a simple car. The feel of it needs a drive in the game.

## Rebuild and stills

`sh source/assemble.sh` builds the map, the kit and the checks on the shared PC. It starts from the finished tower map in Git, so the older Mac scripts are only needed to change towers, roads or the base hills. `source/run.sh` runs one Blender at a time, waits for free memory and stops while the game is open.

| File | Job |
| --- | --- |
| `source/playplan.py` | Where everything stands: houses, banks, kickers, bridge, pools, sandbanks, moved loot. **Change the map here** |
| `source/playland.py` | The ground and the sea floor |
| `source/shapes.py` | Houses, kickers, ships, bridge, pier |
| `source/setpieces.py` | Trees, rocks and which old dressing stays |
| `source/playground.py` | Puts it all into Blender |
| `source/seats.py` | The driver's-seat cameras |
