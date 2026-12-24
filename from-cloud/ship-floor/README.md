# Abandon Ship: a calm road and floor, and an open finish

**One commit to take, and one small archive to unpack.** It needs the finished look, which is already on `after`.

## Put it in

1. **Take the commit** "Abandon Ship: one clear road, a quiet floor and an open finish". The pull request names it.
2. **Unpack `ship-floor.tar`** in `Game/Content`, over what's there. `ship-floor-new-files.txt` lists all 74 files with their checksums. `Maps/AbandonShip.umap` is one of them.
3. **Delete what nothing uses any more,** if you like: `ship-floor-delete.txt` has 22 old paints.
4. **Compile.** `AbandonShipLook.cpp` changed.

If the level has changed on the PC, or to build it there: export the race anywhere with Blender, then `WB_RACE=track,map`.

## What was wrong

Road and floor were painted square by square. Unreal thins pieces out with the distance and doesn't care where one colour ends, so kerbs, golden stripes and parquet smeared into each other. The floor lies 18 cm under the road, and where the road was thinned out it came through, too. That gave the yellow and green stripes across the red carpet.

## What's new

| | |
| --- | --- |
| **Road** | One clear colour for each room, no stripes, with kerbs that stay sharp. A new material, `M_ShipFloor`, draws them pixel by pixel. It needs no picture |
| **Floor** | Thin planks or tiles with little contrast. Under the road it has the road's colours, so nothing shows if it comes through |
| **Shortcuts** | Teal with white and golden blocks, and the road runs through the fork without a line across |
| **Arrows** | Two before each crest instead of three, more pointed, in a colour that stands out in that room |
| **Finish** | Beside the last 150 m the corn begins 11 m further out, with mown stubble and straw in between. A lane goes on behind the gate |
| **Outer wall** | Eight holes between the road's walls and the shortcuts' are closed, the four of 2 to 3.7 m and four of about 1 m. Only for the eye, so `data/map_guards.csv` stays |
| **F1** | "Planks, tiles and seams on the floor: how strong" on the page "Abandon Ship: what you see" |

## Checked in the cloud

- **Same race:** ground, solid shapes, road, drops and markers are the same as in the plain race, 451 in all
- **Pictures from the running game** of the ballroom, the cabins, the fork, the car deck and the finish
- **It compiles,** and `check_package.py` finds every piece

**Not checked:** light and colours on a real graphics card, frame rate, and the F1 line by hand.

## Please measure on the PC

The speed test on Abandon Ship, against one from before. The material calculates more for every pixel than the plain paint did.
