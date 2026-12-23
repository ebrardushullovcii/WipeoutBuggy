# Pieces for the giant dam

Landmarks that are still missing on the map, the most useful first. The king stole the lake, so everything here misses its water. The ferries, gates, guard house and Plughole are already built.

Each finished piece goes into its own folder here: the script, the `.blend`, and two pictures, one of them with the buggy from `art/hero-buggy/buggy.blend` for scale. The map's maker finds the exact spots, levels the ground and repeats all driving checks with each piece. They can arrive one at a time.

| | Piece and joke | Size (W × L × H) | What cars do | Triangles |
|---|---|---|---|---:|
| 1 | **`Lake Gauge`**: a giant ruler in the lake bed that shows how much lake is left. The marks at 20, 15, 10 and 5 m read "LAKE", "LESS LAKE", "PUDDLE" and "BATHTUB", and the foot says "OOPS" | 4 × 4 × 22 m | Hit the round foot from any side, at most 2.4 m thick | 12,000 |
| | **`Lake Gauge Duck`**, its own model: a grumpy duck in a swim ring around the ruler that sinks with the lake | 3 × 3 × 2.5 m | Nothing | 4,000 |
| 2 | **`Dam Horn`**: a foghorn as big as a truck, which sounds when the lake falls. Sign: "DO NOT BLOW. KELVIN, THIS MEANS YOU" | 6 × 9 × 6 m | Almost never touch it. It hangs on brackets on the side of a bridge | 12,000 |
| 3 | **`Boat House`**, which road 1 is named after: "BOATS FOR RENT. PLEASE RETURN WITH LAKE" | 14 × 10 × 8 m | Drive up the boat ramp at the back onto the flat roof and jump off the front. Hit the two sides | 18,000 |
| 4 | **`Fish Ladder`**, which road 2 is named after: fish with climbing helmets queue on a real ladder beside dry steps. "OUT OF ORDER. PLEASE USE THE STAIRS" | 8 × 18 × 6 m | Drive up it like a ramp and fly off the top. Hit the two sides | 18,000 |
| 5 | **`Gift Shop`**, by the road where you arrive: "LAKE IN A JAR. LAST ONE!" The jars hold tiny waves, and one holds a tiny surfer | 10 × 8 × 6 m | Hit it from any side | 15,000 |

## For every piece

- **File:** one `.blend` per piece, in metres, Z up, front facing −Y. The origin is on the ground in the middle. For the horn it's where the brackets meet the bridge, and for the duck in the middle of its ring at the waterline.
- **Names:** exactly as above, with a space and **without** `_LOD0` in the map version. The import treats every name with `_LOD0` as a plant. Lighter versions with about half, a fifth and a twentieth of the triangles go into a second file.
- **Collision:** a separate simple mesh called `Boat House Solid` and so on, under 300 triangles. Ramps are 28° at most and at least 7 m wide, with no gaps or hollows a car fits into.
- **Color:** painted into the points in a color layer called `Dye`, no textures. Front faces point outward, because Unreal doesn't draw the back.
- **Palette:** concrete a3b4bb, dark steel 31566b, orange ff7a2f, cream fff1d8, teal 2f8f8a, yellow ffc93a, rust a8552f, wood c99f6d, algae 4f9a6a. Chunky shapes, worn paint, big readable letters.
- **The old water line:** everything below it has algae and mussels, with a pale ring at the line. It's 17 m above the foot of the gauge and 5 m above the foot of the fish ladder. The horn, boat house and gift shop were never under water.
- **Only our own work:** no downloaded models, no real brands and no font files, so letters are real geometry.
