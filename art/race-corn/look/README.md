# Short Cut · how the race looks when it's finished

![The whole race from above](../renders/look-high.jpg)

The race from Crop Circle County to the airport, on the same evening. Lap 1 is corn, lap 2 is a road. Everything in this folder dresses the plain race in **../race-corn.blend**. The finished race is **../race-corn-look.blend**. Open it in Blender 5.3.1.

The theme follows [the plan for these maps](../../../docs/next-maps/corn.md), which agents wrote and **the owner hasn't decided on**. If it changes, only this folder has to.

[Start](../renders/look-1-start.jpg) · [Lap line](../renders/look-15-lap-line.jpg) · [First shortcut in lap 1](../renders/look-2-shortcut-lap-1.jpg) and [in lap 2](../renders/look-3-shortcut-lap-2.jpg) · [Butter silo](../renders/look-16-butter.jpg) · [Over the barn](../renders/look-6-barn.jpg) · [Tractor jump](../renders/look-14-over-the-tractor.jpg) · [Way out in lap 1](../renders/look-8-way-out-lap-1.jpg) and [in lap 2](../renders/look-9-way-out-lap-2.jpg) · [Over the fence](../renders/look-13-over-the-fence.jpg) · [Runway](../renders/look-11-runway.jpg) · [The hole](../renders/look-12-hole.jpg) · [Finish](../renders/look-10-finish.jpg) · [Airport](../renders/look-airport.jpg)

## What's there

- **The start:** corn on the cob over two hay towers.
- **The lap line** between two pitchforks: "LAP 1: CORN", "LAP 2: ROAD".
- **Both shortcuts** are straw lanes through the corn, with a gate at each end and planks where they jump.
- **The butter silo** stands by the road, the corn field's popcorn silo needs it.
- **The barn** has sunk into the ground up to its roof, and the roof is the ramp.
- **Hay drops** hang on stands: bales on the farm, suitcases on the runway.
- **The way out** is shut in lap 1 with a wall of hay: "EAT MORE CORN FIRST". In lap 2 it's gone.
- **The end** goes over the airport's fence and down a runway. The fence behind the finish has a hole shaped like you.
- **All around** are the corn field's farms, orchards and hills, and the lifeguard scarecrow looks over it all.

## What stays exactly the same

`verify.py` compares the game's own export of both races: the same 462 markers, the same line and jumps, the same ground with the same grip, the same hay drops and the same 6 solid shapes. Everything new is only there to be seen.

- **Solid shapes** of the plain race are now called `… Solid`. The game uses them to stop the car and never draws them.
- **Grip** depends on the ground's colours. The plain colours stay in a second layer, `Kind`, and `export_race.py` reads that one.
- **The race drives on its own invisible surface** from `source/route.py`. Road, lanes, planks and runway are only paint on it.

## Rebuild

After a change to the course, run its own steps first, see [the race's README](../README.md). Then, from **art/race-corn**:

```bash
python look/build.py               # everything in its place, under a minute
python look/verify.py              # its first lines say which two exports it needs
python look/photo.py [view ...]    # pictures
```

It needs **../map-corn/look** and, for the end, **../map-airport/airport-kit.blend** with **../map-airport/plants/Blossom.blend**, which come with pull request 199. The finished `race-corn-look.blend` needs neither.

| File | What's in it |
| --- | --- |
| `build.py` | Puts everything in its place |
| `pieces.py` | The race's own pieces: gates, stands, signs, silo, barn, fence with the hole |
| `paint_race.py` | The colours of ground, road, lanes and runway |

Corn, farms, hills, sky and palette are the corn field's. Fence, tower, lamps and planes are the airport's.

## Light enough?

| | Short Cut |
| --- | ---: |
| Triangles, plants left out | 877,000, 337,000 of them ground |
| Placed pieces, plants left out | 778 of 239 kinds, drawn in 86 batches |
| Pieces that cast a shadow | 222 |
| Small plants and trees | 1,402 of 15 kinds |
| Things that move | Only the hay drops, as before |

Nothing is see-through. Nothing that sways, and none of the paint, casts a shadow (`no_shadow` in `Game/Tools/races/ShortCut.json`). **Frame rate hasn't been measured,** the cloud can't do that. On the PC, look at:

1. **The start** with all eight cars.
2. **The first shortcut** in lap 1, in standing corn, and in lap 2, when it's flat. Compare "Show corn" on and off on the F1 page "Race corn".
3. **In the air over the tractor**, looking to the airport. Most pieces are in view here.
4. **The last jump and the runway** up to the finish. Compare "Show gates, signs, plants and the land around" on and off.

If something has to go: grass first (`Tuft`, `seen_m`), then `small_seen_m`, both in `ShortCut.json`.

