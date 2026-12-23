# The Drop: the flood in models

![Behind NO HURRY, right before the start](renders/chase.jpg)

After 115 years one drop falls out of the giant tap, and Redwater gets its sea for one wave. The idea, the numbers and the steps are in [docs/the-drop.md](../../../../docs/the-drop.md). These are its models.

| | |
| --- | --- |
| ![The start arch, STARTED! ONLY 115 YEARS LATE](renders/start.jpg) | ![A boat goes through the surfers](renders/crossing.jpg) |
| ![The drop has landed](renders/landing.jpg) | ![Everything goes back up into the tap](renders/slurp.jpg) |

The water in these pictures is a stand-in made for them. The game uses its own.

## The files

- **`the-drop.blend`**: everything at full detail, with the nine moves. One unit is one metre, Z up, scale 1.
- **`the-drop-light.blend`**: the same names with `_LOD1` and `_LOD2`, the same skeletons and the moves they need.
- **`the-drop.json`**: the river as one closed path in driving direction, where the roads cross it, its sandbars, where the boats start, and where seat, chest and wave belong on a boat.

No textures, no fonts. Paint is in the colour layer `Dye`, as everywhere in Redwater. Materials: `Redwater enamel` and `Redwater drop` as on the map, and one new one, `Redwater foam` (colour from `Dye`, roughness 0.62, no metal). Nothing here stops the car, except perhaps the wave, see below.

## The boats and their crew

![All eight](renders/fleet.jpg)

![The rower](renders/rower.jpg)

He rowed in 1911, waited, and became a skeleton. He couldn't be happier. One rower for all boats, with eight hats: number 8's hat is folded from his treasure map, and DRY RUN trusts a rubber duck.

| Mesh | Size in metres | Triangles, full / LOD1 / LOD2 |
| --- | --- | --- |
| `Regatta boat 1 afloat` to `Regatta boat 8 afloat` | 5.4 long, 2.7 wide, 2.8 to 4.3 high | 538 to 704 / 322 to 422 |
| `Rower` | 2.2 high, sitting | 4,866 / 2,043 / 675 |
| `Rower oars` | 7.2 from blade to blade | 464 / 232 / 113 |
| `Rower hat 1` to `Rower hat 8` | | 40 to 520 / 24 to 260 |

- **The boats** are the finished ones from the [Regatta](../regatta/README.md), painted and named the same, but without their folded oars and with a bench. Bow along +X, origin on the ground between the wheels. **While the water is there, they take the place of `Regatta boat 1` to `8`.**
- **On the water** a boat's origin is 0.15 m above the surface and its bow points 5° down: it surfs on its own wave. On a sandbar it stands level on its wheels, without a wave.
- **The rower,** his oars and his hats hang on one skeleton, `Regatta rower`. His seat is at (0.85, 0, 1.225) on the boat, turned by −90° around Z. He looks back at you, because that's how rowing works. Hat 1 belongs to boat 1, and so on.
- **A chest** stands at (−1.15, 0, 1.225).

![Waking up, and losing his head](renders/moves.jpg)

30 frames a second. Every loop ends on a copy of frame 1.

| Move | Frames | | |
| --- | ---: | --- | --- |
| `Rower_Sit_Up` | 1 to 91 | Once | Lies in the boat, wakes up, looks left and right, stretches, grabs the oars. Frame 1 is also how he waits before the flood, and backwards he lies down again |
| `Rower_Row` | 1 to 37 | Loop | The blades are in the water from about frame 3 to 15. Splash and sound at 3 |
| `Rower_Cheer` | 1 to 41 | Loop | Arms up, when he has bowled somebody over |
| `Rower_Toss` | 1 to 41 | Once | Throws you the chest. It leaves his hands at frame 20 |
| `Rower_Bonk` | 1 to 73 | Once | You bumped into the boat. Head and hat fly off at frame 5. He catches the head at 32, wrong way round, and turns it back from 48. The hat lands at 51 |

`Rower_Toss` and `Rower_Bonk` begin and end where `Rower_Sit_Up` ends: ready at the oars. Blend into and out of `Rower_Row` and `Rower_Cheer` for about 0.15 seconds.

## The wave behind a boat

![The wave](renders/wave.jpg)

| Mesh | Size | Triangles |
| --- | --- | --- |
| `Boat wave ramp` | 14.7 long, 7.1 wide, 1.15 high | 616 / 308 / 154 |
| `Boat wave foam` | 15.3 long, 12 wide | 2,506 / 1,368 |

Origin on the water, under the crest, which belongs 2.1 m behind the boat's origin. `Boat_Wave` (frames 1 to 49, loop) moves only the foam. The ramp never changes shape, so it can be solid. It has `solid` 1 for that. The slope grows from flat to about 9° at the crest. Its lower 0.4 m are under water, so no edge shows.

## The water

![Crown, column and spring](renders/water.jpg)

| Mesh | Move | What the game does with it | Triangles |
| --- | --- | --- | --- |
| `Drop crown water` | `Drop_Crown`, 1 to 55, once | Where the drop lands, turned to follow the ground. 10 m wide at frame 12 | 2,312 |
| `Slurp water`, `Slurp foam` | `Slurp_Loop`, 1 to 31, loop | On the water under the tap. It's 10 m high: stretch it in Z until it reaches the tap's mouth at 21 m, and keep stretching while the sea falls | 2,317 and 1,551 |
| `Sand spring water`, `Sand spring sand` | `Sand_Spring`, 1 to 31, loop | 3.5 m high, for seconds 3 to 17. Eight places are in the JSON. Let each start at another frame | 1,122 and 112 |

These have no lighter versions. The column and the crown are there only once, and the column's trick is that it turns by exactly a third.

## The signs

![Four signs](renders/signs.jpg)

| Mesh | Where | When | Triangles |
| --- | --- | --- | --- |
| `Sign • next drop today` | Instead of `Sign • next drop`, same place | From the end of wave 7 until the slurp | 1,547 / 773 / 338 |
| `Regatta start • now` | On top of `Regatta start`, same place | From second 18 until the slurp | 864 / 432 / 216 |
| `Regatta stand • today` | On top of `Regatta stand`, same place. Covers POSTPONED, so it reads TODAY! UNTIL FURTHER NOTICE | From second 18 until the slurp | 132 / 78 |
| `Regatta flag • now` | On top of `Regatta stand`, same place. Slips over the skeleton's SOON! | From second 18 until the slurp | 194 / 116 |

## Into the game, step by step

1. **The water** rises and falls, as described in [the design](../../../../docs/the-drop.md#what-it-takes). Nothing here is needed for that.
2. **The tap.** `The Drip • drop` falls, `Drop_Crown` plays, the springs start. At the end the column runs and `The Drip • drop` comes back small.
3. **The signs** switch on and off.
4. **The boats.** Hide the eight on the map. Move eight new ones along `river` at 11 m/s, starting at the metres in `boats.first`, and turn them along the path. Height: `level` + 0.15 m, or the ground where that's higher than the water minus 0.2 m. They don't collide.
5. **The wave** follows its boat on the surface, and shrinks to nothing within a second in front of a sandbar.
6. **Moves:** `Rower_Row` is the normal state, the others play once on top. A crew that isn't near the car can row at half the rate.

**For the F1 menu:** a line for each move ("Rower: lose your head"), "Drop now", "Slurp now", height of a boat over the water, and the signs on or off.

**Cost:** a boat with its crew and wave has about 9,400 triangles at full detail, 4,500 as LOD1. The closest one in full and the other seven as LOD1 are 41,000.

## Weak spots

- **Not tried in Unreal,** and nobody has jumped over a boat yet. The height of the wave is a first guess.
- From straight behind, a boat's rear wing hides the rower's body. You see his hat, and the head when he looks over.
- The crown is flat underneath. On a steep dune one side of its ring disappears in the sand.
- **The wave's flat end shows as a pale line** on the water, about 11 m behind the boat. In the game its colour should fade into the sea there.
- Water here is painted, not see-through. Next to the game's own water it will need a look, and maybe the game's own water material.
- While he waits in the dry boat, his head and hat stick out a little. Hide the crews until wave 8 if that gives the joke away.
- `Rower_Toss` is made for a chest about 0.8 m wide. The chest itself isn't part of it.
- The river has 300 points. On `the-drop.json`'s sandbars the boats roll over ground that's up to 5 m higher than the water (metres 941 to 980), so they need the ground's real height there.

## Build it again

```sh
pip install bpy pillow
python source/build.py              # both .blend files, a few seconds
python source/check.py              # loops, bones, sizes, and to a GLB and back
python source/closeups.py           # the pictures on a plain background
python source/stage.py chase 100 24 # or start, crossing, landing, slurp
```

`crew.py` has the rower, `fleet.py` boats and wave, `water.py` crown, column, springs and signs. The Regatta's own script is only read.
