# Two animals to look at on the moon

![The cow, and a mouse above and in its hole](renders/animals.jpg)

They do nothing in the game and nobody can hit them.

| | What it does | Triangles |
|---|---|---:|
| `MoonCow` | Jumps over the moon about every 75 seconds, each time from another side, with a milk bucket as a helmet and her lap number: LAP 4,012. 95 m high, 1.6 times as large as in the file | 3,126 (`_LOD1`) |
| `MoonMouse` | Seven holes, seven owners. A sieve against meteors, a flag that says MINE. It nibbles, and is gone when the car comes nearer than 20 m. Then the eyes come back first | 1,931 |

Origins: the cow's middle, and the ground in the middle of the mouse's hole. The holes are `MouseHole` rows in `data/map_zones.csv`, on ground that is level within 0.9 m, 14 m and more from every road, tower square and loot place.

**Clips, 30 fps:** cow `Run` 25, goes round. Mouse `Nibble` 121, goes round, `Duck` 15 and `Peek` 46, once.

**Cost:** one draw call for the cow while she's in the air, one for all mice. A mouse farther than 170 m from the car isn't drawn at all. Both share one picture.

**Weak spots:** the car drives through the rim of a hole. The rim can stand up to a hand's width off the ground on one side.

`python source/build.py` builds the .blend (Blender 5.3 as a Python module). Then `Game/Tools/export_pieces.py -- <art folder> --beside Moon`.
