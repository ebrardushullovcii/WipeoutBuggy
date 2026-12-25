# Pieces that are inside out

A map's solid pieces collide by their own triangles in Unreal, and a triangle stops a car, a ray and a shot only from the side it looks to. A closed shape whose faces look inward is inside out: whatever comes from outside goes through its first wall, and is then stopped from inside by the far one. Unreal also draws only the side a face looks to, so such a piece shows its far inner walls.

Found on 25 December on that day's exports of all eight maps and seven tracks, and in the `.glb` files that Unreal imports: each is one closed part with a negative volume. The harness test `every_map_stops_the_right_way` names them and fails when another one appears.

| Piece | Where | Size | What a player notices |
| --- | --- | --- | --- |
| `Ice bridge`, Black Run | Under the road at 660 to 735 m, where it crosses over the road of 1,030 m | One part of 524 triangles, 90 m long, 2 m thick under the road | Nothing while driving: the road's own surface carries the cars and lies above it, and the lower road is 17 m below. From below, the bridge shows the inside of its top instead of its underside. Nobody has looked at it in the game yet |
| `Rock arch • bridge`, Pipe Dream | Under the road at 1,240 to 1,320 m, where it crosses over the road of 904 m | One part of 4,008 triangles, 80 m long, 1.3 m thick under the road | The same |
| `Water tank`, all eight maps | Eight posts, 0.6 m square and 10 m tall, starting 11 m above the garage floor | 32 triangles and 2 m³ each | Nothing: no car gets up there |

To repair one, turn its faces round in the piece's build script or in Blender (Mesh, Normals, Flip), export, and take its name out of the test's list.

The same check found nothing else: every other closed part faces outward, every hull and trunk is closed, no ground face looks down on any of the eight maps, and no placement is mirrored.
