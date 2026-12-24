# What Redwater and the dam draw

Counted on 24 December from the maps' exports with `Game/Tools/count_map.py`. These are counts, not frame times. The game's own numbers are in [speed-numbers.md](speed-numbers.md).

| | Redwater | Dam |
|---|---:|---:|
| Placed pieces without plants | 252 | 2,013 |
| Triangles without plants | 1.18 million | 2.80 million |
| of that, the ground | 0.79 million | 1.07 million |
| Plants | 912 | 7,120 |
| Triangles of the plants, all in their nearest version | not counted | 5.33 million |
| Kinds of paint | 11 | 14 |
| Loose things that can be knocked over, with shadows | 46 | 143 |

- **The pieces are already joined.** Equal ones are drawn as one batch, and everything but plants and pools is Nanite, which picks its own lighter versions. Joining more saves little.
- **The plants are the heaviest part of both maps.** They aren't Nanite. `PlantDraw.cpp` (branch `claude/project-thread-4whety`) deals with them in the game, for every map.
- **1,580 of the dam's pieces are weed, mussels and wet stones** (four, three and four kinds), 0.69 million triangles. The 16 drowned houses with their weed and mussels add 0.41 million in 48 pieces.

## What changed

Flat things that lie on the ground or stick to a wall cast no shadow any more, because it was hidden under them: weed, mussels, painted lines, tower squares, landings and the flat ground pieces. `no_shadow` in `Game/Tools/maps/Dam.json` and `Redwater.json` names them.

| Without plants | Pieces with a shadow | Kinds | Their triangles |
|---|---:|---:|---:|
| Dam before | 1,992 | 277 | 2.76 million |
| Dam now | 591 | 149 | 1.96 million |
| Redwater before | 213 | 84 | 1.13 million |
| Redwater after its next import | 168 | 72 | 1.12 million |

**Don't expect many frames from this.** Unreal keeps the shadows of still pieces and only draws the parts again that come into view. The gain is there while the car drives, and only at the dam. Redwater's map was already cheap: its fullest wave is slow because of the crowd, the towers, their shadows and the picture's sharpening, not because of the map.

## What was looked at and left alone

- **Hiding the sunken town under the full lake** saves nothing where it counts. The lake falls from wave 4 on, and in the heavy late waves all of it is in sight.
- **Redwater's flood water** is switched off whenever it's low, so it costs the graphics card nothing.
- **Redwater's ground** already skips the parts of its paint that a spot doesn't need (`desert_ground.hlsl` on `perf-all`).
- **Joining the 86 pieces of the dam's tower squares** would save 86 tiny draws, but tower squares stay exactly as they are.

## Cuts you would see

Counts, not measured frames. Try them on the PC one at a time.

| Cut | What it takes away |
|---|---|
| The dam's loose things cast no shadow (`"knock_shadow": false`) | 143 pieces, 107,000 triangles. They're redrawn in every picture in which something pushes them |
| The same in Redwater | 46 pieces, 13,000 triangles. Buoys 4 m tall would seem to float |
| Weed, mussels and wet stones end 130 m away | up to 1,580 pieces, 0.69 million triangles. Bare lake bed in the distance |
| Half as many grass tufts at the dam | 1,800 of 7,120 plants, 0.35 million triangles close up |
| Every third maple and birch at the dam goes | about 460 trees, 1.1 million triangles close up, with their shadows. The forest gets thinner |
