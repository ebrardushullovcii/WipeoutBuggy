# The ski valley's look

![Up the black run](../renders/look-black-run.jpg)

A clear, late afternoon in the Alps: white snow with long blue shadows, red and yellow cabins, orange flags, a ring of mountains. Everything here dresses the plain layout in **../map-ski.blend**. The finished map is **../ski-look.blend**. Open it in Blender 5.3.1.

[Up the valley](../renders/look-up-the-valley.jpg) · [Fences fly away, in the running game](../renders/look-loose-things.jpg) · [Snowman](../renders/look-snowman.jpg) · [Hotel Igloo](../renders/look-hotel.jpg) · [Igloos](../renders/look-igloos.jpg) · [Rink](../renders/look-rink.jpg) · [Snow cannon](../renders/look-cannon.jpg) · [Start of the race](../renders/look-gate.jpg) · [Village](../renders/look-village.jpg) · [From above](../renders/look-overview.jpg) · [In the running game](../renders/look-in-the-game.jpg), where the car is only black because a cloud machine took the picture

## What's there

- **Four gondola stations**, one per run, with its colour, its number and a doormat: WELCOME, NOT YOU. Whoever arrives can read it. The fourth run still has no name.
- **Two chairlifts.** The game moves the chairs, so their mesh has to be called `Chair float`.
- **The snowman** is 40 m tall, wears a bikini and holds sun cream, factor 5000. His head is a piece of its own, because it comes off in wave 10.
- **The snow cannon** is a snow gun as big as a house: MAKES SNOW, ALSO DOES CARS.
- **Hotel Igloo** has ten domes laid in ice blocks and a palace behind the rim: ROOMS WITH ICE.
- **Small things** to find: a soup dog who drinks his own soup, surfers head first in the snow, a bar whose menu says ICE, and signs that ask you not to sneeze.
- **Behind the rim:** a village with a church, a judges' tower, 1,400 snowy firs and the mountains.

## What stops the car

**Exactly the same as before.** Every solid shape of the layout is still there. It's only renamed to `… Solid`, which the game never draws, and the new models stand on top without collision. `check.py` compares two exports, triangle by triangle: ground, grip, solid shapes, 133 markers, 44 chairs and 35 tower squares are where they were.

- The posts you see are as thick as the ones you hit.
- Nothing new in the valley stops a car: flags, fences, signs and young trees give way. In the game flags, fences, signs and the small jokes fly away, see `LooseThings.cpp`. The young trees stay where they are.
- The race's barrier is the only piece that's both, because it moves. It kept its box to the millimetre.
- The big firs have trunks that stop a car. They only stand behind the rim.

## When the layout changes

Run `build.py` again. It starts from the plain map every time and finds the pieces by name, so a post, a road or a square that moved takes its look along. Trees, signs and jokes look for a free place by themselves and keep away from roads, squares, jumps, igloos, the loaded slopes and the way of the snowman's head.

## The ground

`ground.py` paints it and `Game/Tools/ski_ground.py` with `shaders/ski_ground.hlsl` draws the fine things in the game: ridges on the pistes, drifts, coloured edges, rings on the jumps, sparkle. The points of the ground stay as they are.

- **`Dye`** is the paint. Its alpha says how smoothly a piste is groomed.
- **`Kind`** has the layout's old colours. The export sorts the ground into grass and dirt by them, and with it the grip.
- **Two UV layers** say how far it is to the middle of the nearest piste, to the middle of a jump and to a lip.

## For a race

The pieces are functions that each return one mesh, so a race can call them without this map:

| File | Has |
| --- | --- |
| `kit.py` | Snow that lies on things, heaps, icicles, logs, letters, boards |
| `lifts.py` | Station, its signs, cabins, pylon, chair, mast, wheel, rope |
| `sights.py` | Snowman, head, snow gun, race gate, barrier, igloos, rink |
| `small.py` | Flags, fence, piste discs, tower squares, signs, jokes, ski tracks |
| `far.py` | Mountains, chalets, church, hotel, judges' tower, clouds |
| `plants/Snow.blend` | Three firs and three young ones with four levels of detail, made by `firs.py` |

Its ground can use the same snow: `"ground": "ski_ground"` in its settings, plus `Dye` and the two UV layers.

## Is it light enough?

2,163 placed pieces, 1,610 of them trees, from 106 different models. The game draws them in 98 batches. The different models have 1.0 million triangles together, 0.8 of them ground, and Nanite is on for all of them except the trees, which have four levels of detail instead.

- **Nothing is see-through,** not even the ice or the igloos' windows.
- **Only the 44 chairs and the race's barrier move.** The chairs are one batch and cast no shadow.
- The snow on the ground is one material that reads one small noise texture five times.

Nobody has measured it on a real graphics card yet. These places have the most to draw:

1. The start of a round, looking up the valley.
2. The top of the ski jump, the highest view: the whole valley, all trees and the mountains.
3. In between the igloos in a late wave, with the crowd.
4. The same three with **Sunlight** and **Sparkle** at 0 in F1 on the page "Snow", to see what the ground costs.

If the trees cost too much, set `"shadow": false` for `Snowfir` in `Game/Tools/maps/Ski.json` first. They stand behind the rim, so hardly anybody sees their shadows.

## Build it again

From `art/map-ski`, with Blender's Python module or `blender -b --factory-startup -P … --`:

```
python source/land.py && python source/shapes.py       # work/map.json and work/map.npz
python look/firs.py                                     # the trees, only after a change
python look/build.py                                    # ski-look.blend, about 10 seconds
python look/photo.py start snowman                      # pictures, see the file for all places
python look/check.py <plain export> <new export>        # is it still the same to drive in?
python look/cover.py                                    # does snow poke through what lies on it?
```
