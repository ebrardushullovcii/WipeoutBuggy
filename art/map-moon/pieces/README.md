# The lamps of the gravity lever, and popcorn

![Asleep, awake and in panic](renders/lamps.jpg)

LOW sleeps, HIGH is wide awake and WHY panics. They took the place of three plain balls on the rim of the lever's dial.

Four meshes in the space of the lever's arm, so they all get the same transform: `Lever_lamps` has all three switched off (6,256 triangles), `Lever_lit_low`, `Lever_lit_high` and `Lever_lit_why` (1,096, 1,288 and 1,740) are one lamp each, switched on and a little larger, so they cover the dark one. Only one of them is drawn at a time: two draw calls altogether. The angles are those of `Settings` in `MoonTrick.cpp`.

![The lever from behind and from its two sides](renders/lever-from-behind.jpg)

`Lever_back_dial` (6,221 triangles) and `Lever_back_arm` (692) are the dial once more for the back of the post, cut out of the map's own lever. The game turns them round and draws the lamps there a second time.

`Moon_popcorn` is one piece of the popcorn that keeps raining down around the car (100 triangles, no shadow, 18 of them at a time).

One picture for everything, in a plain and a glowing paint. `source/atlas.py` turns colours in the points into that picture, because [a map's own models](../../../docs/map-pieces.md) can't use colours in the points. `source/rig.py` gives the hats and the animals their bones and clips.

`python source/build.py` builds the .blend. Then `Game/Tools/export_pieces.py -- <art folder> --beside Moon`.
