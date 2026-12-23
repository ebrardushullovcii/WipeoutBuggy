# The storm tide: models

The pieces for the coast's big event in wave 11. **What happens and why is in [docs/storm-tide.md](../../../../docs/storm-tide.md).** This folder has what it needs: the moon who comes to judge the surfing, the waves, his popcorn, and the fish who knows it's coming.

![On a wave, with the moon watching](renders/ride.jpg)

![He sits down in front of the island, the first wave comes in](renders/storm.jpg)

![Your score, and popcorn everywhere](renders/score.jpg)

| Waves 1 to 10: he only peeks | Barry in front of the garage |
|---|---|
| ![Peeking over the horizon](renders/peek.jpg) | ![Barry](renders/barry-garage.jpg) |

| The Big Cheese | His face |
|---|---|
| ![Big Cheese](renders/cheese.jpg) | ![Face](renders/cheese-face.jpg) |

![Peek, Come, Watch](renders/cheese-moves-1.jpg)

![Ooh, Score, Laugh](renders/cheese-moves-2.jpg)

![Barry's four stages, and how he lets go](renders/barry-stages.jpg)

More pictures are in [renders](renders).

## Pieces

One unit is one metre, Z is up, the front is −Y. Color is painted into the points in a layer called `Dye`, there are no textures. `storm-tide.blend` has the full pieces, `storm-tide-light.blend` the lighter ones as `_LOD1` to `_LOD3`.

| Piece | Size in the file, W × L × H | Triangles, full / 1 / 2 / 3 | Origin |
|---|---|---:|---|
| `Big Cheese` | 42 × 30 × 32 m. **Scale 7 in the game** | 35,639 / 18,211 / 8,231 / 3,874 | On the water, below the middle of his head |
| `Score 3` to `Score 10` | The figure on his card, 3.7 m high, also scale 7 | 118 to 298, no `_LOD3` | The same as the Big Cheese |
| `Storm Wave` | 36 × 22 × 6 m with foam, the water is 4.5 m high | 9,080 / 4,928 / 1,892 / 384 | On the calm sea, under the crest |
| `Storm Wave Solid` | 36 × 21.5 × 4.6 m | 240 | The same. For cars to drive on, never drawn |
| `Giant Popcorn 1` to `3` | 1.8 m | 620 / 260 / 90 / 30 | Its middle |
| `Barry Barometer` | 3.9 × 3.2 m, 5.5 to 7.5 m high | 9,443 / 4,133 / 2,689 / 932 | On the ground. The post goes 1.2 m deeper |

**Materials** by roughness: `Storm paint` 0.42, `Storm cloud` 0.85, `Storm foam` 0.62, `Storm water` 0.2. At most two on a piece.

## Clips

30 pictures a second, counted from frame 1. A loop of 96 has 97 keys, the last like the first. "Next" starts exactly where the clip ends.

| Clip | Frames | Loop | What | Next |
|---|---:|---|---|---|
| `Cheese_Peek` | 120 | yes | Looks left and right through his binoculars | `Cheese_Come` |
| `Cheese_Come` | 60 | | Puts them away, waves with both hands, reaches for the popcorn | `Cheese_Watch` |
| `Cheese_Watch` | 96 | yes | Eats popcorn, his eyes follow the surfers | |
| `Cheese_Ooh` | 45 | | Both hands on his cheeks | `Cheese_Watch` |
| `Cheese_Score` | 45 | | Thinks, then slams up the card. The card is there from frame 27 | `Cheese_Wait` |
| `Cheese_Laugh` | 75 | | Slaps his popcorn. It jumps at frames 16, 29 and 42 | `Cheese_Wait` |
| `Cheese_Wait` | 96 | yes | Holds the card, winks once | |
| `Wave_Run` | 48 | yes | Foam tumbles over the crest, the 16 places bob | |
| `Wave_Break` | 40 | | Falls on its face and runs out as foam. **Let the surfers go at frame 9** | Remove it |
| `Barry_Idle` | 60 | yes | Flat and calm | |
| `Barry_Puff` | 90 | | **Frames 1, 31, 61 and 91 are SUNNY, BREEZY, UH-OH and BATH TIME.** Play 30 frames for each step and hold | `Barry_Hold` |
| `Barry_Hold` | 60 | yes | Full of air, floats on his string and must not breathe out | |
| `Barry_Pop` | 75 | | Lets go, flies three rounds, lands flat and dizzy | `Barry_Idle` |

## How to hook it in

Suggested places and numbers are in [storm-tide.json](storm-tide.json): eight lanes, where the moon sits, and Barry's spot. Coordinates are metres on the map, as in Blender.

**1. The moon**
- He sits at (379, 577), 520 m from the middle of the island, on the sea, and looks at (20, 200). That's north-east. The design said north-north-east, but there a rock stands in front of him when you look from the northern beach.
- **While he only peeks,** he's on the same line, 1,500 m away, with his origin 114 m below the sea. Then his eyes are just above the horizon.
- **When he comes,** slide him in over 12 seconds and lift him to the sea level on the way. Play `Cheese_Come` when he starts, then `Cheese_Watch`.
- Raise him with the sea. He needs no shadow and no collision.
- **Four of the map's clouds hang right in front of him:** `Cumulus.004` to `Cumulus.007`. Hide them while he's near. The pictures do that too.
- **Sky behind him:** the pictures turn it to linear (0.03, 0.06, 0.20) in his direction, and the haze to (0.10, 0.17, 0.36). The light on the island stays the same.
- **Card:** draw only the one `Score` mesh that fits, on the same skeleton. Without any of them the card is blank.
- Because he's always far away, `_LOD1` is probably enough while he peeks. When he's near, he and his cloud are about 30 degrees wide, so use the full one then.

**2. The waves**
- Put `Storm Wave` at the start of a lane, front to the shore, at sea level. Move it 110 m at 12 m/s with `Wave_Run`, then play `Wave_Break`.
- **16 places:** bones `seat_01` to `seat_16`. The first eight are higher on the wave, the others stand lower and between them. A surfer's feet go on the bone, his front is the wave's front. They play `Ride` from the crowd, each from another frame.
- **Cars drive on `Storm Wave Solid`,** which moves along with the wave. The front is a ramp of 40 degrees at most in the middle, the back a hill of 26. It gets lower towards both ends, and there the steepest place is 45. There is no overhang. Drop it at frame 9 of `Wave_Break`.
- Foam doesn't touch anything.
- **At most three or four waves are in the water at once.** Suggested: the full wave within 60 m, `_LOD1` to 120 m, `_LOD2` to 250 m, then `_LOD3`. Not measured in Unreal.

**3. The popcorn** starts at his bucket, about (281, 587) and 77 m above the sea, at the three slaps of `Cheese_Laugh`. Half of a piece lies in the water when it floats. Use many copies of the same three meshes.

**4. Barry** stands at (41.5, 82), turned by −22 degrees, so you see him from the starting place, right of the garage door. The ground is flat and free there. He isn't solid.

**The ground is being changed right now:** steep hills are getting softer slopes. If the coast's walking grid changes, run `source/lanes.py` again. It finds the lanes from that grid.

**F1 menu, page "World",** next to what the design lists: "Next clip of the moon", "Score on his card" (3 to 10), "Barry's stage" (1 to 4), "Show the solid wave", and the moon's size and distance.

**Sounds and data** aren't touched here. The design lists what they need.

## Worth knowing

- **Not tried in Unreal,** only as GLB files that were loaded again. The arms and the mouth use up to five bones for a point. If the import keeps only four, the corners of the mouth may move a little differently.
- **His back is plain,** and you only see it if you fly around him.
- **From close up** the foam on the wave has visible corners, and its white streaks have straight edges.
- **The wave's color is painted on.** It's greener than the deep sea around it, so you see it coming, but its lower edge is a visible line where no foam lies.
- **He's really big.** From some places on the northern beach a rock or palm still covers his popcorn.
- Barry's words are readable from the starting place, but not from far away. His size and his needle have to do it there.

## Rebuild

With Blender as a Python module (`pip install bpy scikit-image pillow`, tested with 5.3.1). No graphics card needed. Run from this folder.

```sh
python source/lanes.py                 # storm-tide.json, from the walking grid
python source/build.py                 # both .blend files, about 20 seconds
python source/check.py                 # loops, weights, how clips follow each other, and a GLB of every piece loaded again
python source/look.py                  # each piece on its own
python source/scene.py ride 100 20     # or storm, score, peek, above, barry: on the map
python source/film.py cheese           # or barry, wave: the moves
```

`cheese.py` makes the moon and `cheese_moves.py` moves him. `wave.py` has the wave and the popcorn, `barry.py` the fish, `tide.py` floods the map for pictures. The scripts read the map, the crowd and the buggy and never change them.
