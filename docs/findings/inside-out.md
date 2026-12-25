# Pieces that are inside out

**All three that were found are repaired since 25 December.** The game shows it once Black Run, Pipe Dream and the water tank are imported again. The tank stands on all eight maps.

A map's solid pieces collide by their own triangles in Unreal, and a triangle stops a car, a ray and a shot only from the side it looks to. A closed shape whose faces look inward is inside out: whatever comes from outside goes through its first wall, and is then stopped from inside by the far one. Unreal also draws only the side a face looks to, so such a piece shows its far inner walls.

They were found on 25 December in the exports of all eight maps and seven tracks, and in the `.glb` files that Unreal imports: each was one closed part with a negative volume. The harness test `every_map_stops_the_right_way` fails when another one appears.

| Piece | Where | Size | What a player noticed |
| --- | --- | --- | --- |
| `Ice bridge`, Black Run | Under the road at 660 to 735 m, where it crosses over the road of 1,030 m | One part of 524 triangles, 90 m long, 2 m thick under the road | Nothing while driving: the road's own surface carries the cars and lies above it, and the lower road is 17 m below. From below, the bridge showed the inside of its top instead of its underside |
| `Rock arch • bridge`, Pipe Dream | Under the road at 1,240 to 1,320 m, where it crosses over the road of 904 m | One part of 4,008 triangles, 80 m long, 1.3 m thick under the road | The same |
| `Water tank`, all eight maps | Eight posts, 0.6 m square and 10 m tall, starting 11 m above the garage floor | 32 triangles and 2 m³ each | Nothing: no car gets up there |

## What was turned round

- **The ice bridge** in `race-black-run.blend`. `look/place.py` paints it by the way its faces look, so its light ice is now on top and its dark blue below, as planned.
- **The rock arch** in `pieces/canyon/rock-arch.blend`, and the plain one in `race-canyon.blend`.
- **The tank's eight posts** in `water-tank.blend` and in `map-coast.blend`, where the game gets the tank from. The posts of the burst tank and its three lifebuoys were inside out too. They stop nothing, but showed their inner side.

Only the faces changed, no point moved, and nothing else in the files is different. The build scripts make all of them the right way round now.

## To repair another one

Turn its faces round in the piece's build script and in Blender (Mesh, Normals, Flip), and export. Turn only the closed parts that look inward: the tank's mesh also has parts that were right, and open ones. An export from before the repair still has the old piece, so make it again when the test names one of the three.

The same check found nothing else: every other closed part faces outward, every hull and trunk is closed, no ground face looks down on any of the eight maps, and no placement is mirrored.
