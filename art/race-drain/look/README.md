# The look of Down the Drain

![The drain](../renders/look-the-drain.jpg)

A sunny holiday lake whose plug somebody has pulled. Turquoise water races out between grass and golden trees, takes the bathing beach along with it, and ends in a harbour with a cruise ship. Everything here dresses the plain race in **../race-drain.blend**. The finished pieces are in **drain-look.blend**. Open it in Blender 5.3.1.

[Start](../renders/look-start.jpg) · [The weir](../renders/look-weir.jpg) · [The quay](../renders/look-quay.jpg), also [in the running game](../renders/look-quay-in-the-game.jpg) · [The railing](../renders/look-railing.jpg), also [in the running game](../renders/look-railing-in-the-game.jpg) · [In the running game](../renders/look-in-the-game.jpg), where the car is only black and the colours are too strong because a cloud machine took the pictures

## What's there

- **The flood** really runs in the game: along the road, round every bend, white over the standing waves and into the drain.
- **The drain** swallows a ferry, a piano and a pair of boots. They circle in it. The plug hangs above on its chain, with a duck balloon that pulled it out.
- **The first finish** is a banner on rubber ducks, so it's no wonder it floats away.
- **Carpool Lane** is an old motorway with a gantry over it. **Express Shipping** goes over the lids of containers.
- **Drowned houses,** a gift shop, a fish ladder that's out of order, and beavers with score cards as the jury.
- **The sky** is a windy autumn day: gold at the horizon, blue above, and 22 clouds that the wind has torn to pieces. They hang more than 500 m outside the road, low enough for the camera, and stand still.
- **The quay** has rock faces on its steep edges.
- **The aqueduct** has a railing: a thick red and white tube, a thin blue one under it, and swim rings. Two boards on the landing before it tell you the rules of the pool.
- **The ship** has 0 DAYS SINCE WE SANK on its funnel, people in deck chairs who don't mind, and the ships before it beside it: UNSINKABLE 5 and 6.

The Gift Shop, the Boat House, the Fish Ladder, the gauges, the plug, the spouts and the toys come from the dam's map, and the plants from **../../plants-dam**.

## What stops the car

**Exactly the same as before.** `check.py` compares the plain race with the dressed one: ground and grass, 12 solid shapes, 3 trestles, 398 markers, 4 loads and the floating finish, and the places of 267 trees. All of it is where it was.

- What's new has no collision. It stands beside the road, never on it.
- The 12 solid shapes only got new paint. Bricks, tiles and planks lie on them as thin skins, at most 3 cm thick.
- 164 of the 267 firs are now golden and red maples and birches. They stand on the same spots, but the trunk you hit is a maple's, so it can be a little thicker or thinner.

## The flood

`water.py` lays three sheets a few centimetres above the road. `Game/Tools/flood_water.py` with `shaders/flood.hlsl` makes them run.

- **`UVMap`** counts metres across and along the flood, so the waves follow each bend.
- **`Foam`** says how white the water is there, and which way it drifts.
- Speed, foam and waves are three numbers that all sheets share. The F1 page "Down the Drain" changes them while you play.

Cars still drive on the road underneath. The wheels sink in by a few centimetres, which looks like water.

## The toys

The three objects called `WHIRL …` hang in the collection of moving things, after the loads and the finish. `DrainFlood.cpp` sends everything after the finish round the drain. The funnel is slanted, so the game looks up the water's height all round once and the toys follow it. A test measured them every four seconds for a whole race: they always sat 0.1 to 0.6 m above the ground of the funnel, where the water is.

## The sky and the rock faces

- **`sky.py`** heaps up four clouds from balls and pulls shreds out of their backs. The colours of the sky are in `Game/Tools/races/DownTheDrain.json`. `haze_spares_sky` has to stay there: without it the haze paints the whole sky in one pale gray.
- **`quay.py`** lays rock over every slope at the harbour that's too steep for paint. The ground only has one point every 2 m, so a colour on a wall 17 m high gets drawn out into a block. The rock follows the ground, stands out 40 cm at most and stops no car. It stays off the edge of the road.
- The F1 page "Down the Drain: the look" switches both off and on, and changes the gold and the haze.

## The railing on the aqueduct

The invisible walls in `data/map_guards.csv` keep cars from flying over the rims and from driving off beside the landing. `railing.py` shows where they are, from 858 to 1001 m.

- **It stands inside the walls.** They begin at their line and are 80 cm deep, and so is the railing. `check.py` compares the two, so change both together.
- **It stops no car itself.** Without the four rows called `DownTheDrain_Aqueduct` cars drive through it.
- It's 1.3 m high, so you look over it at the drain. The walls go up higher, for cars that fly.
- It's three pieces with 11,794 triangles in all, one paint and no shadow. The boards are pieces of their own, because a lighter version of the long railing would lose their letters first. The F1 page "Down the Drain: the look" switches it off and on. The walls stay either way.

## Is it light enough?

4,371 placed pieces, 3,419 of them plants, from 367 pieces and 23 kinds of plants. The game draws them in 87 batches.

- **Nothing is see-through.** The flood is opaque too.
- **Seven things move:** three loads that fall, the floating finish and three toys. The finish and the toys cast no shadow.
- Small things, water and thin skins cast no shadow either.

Nobody has measured it on a real graphics card yet. These places have the most to draw:

1. The start, with the hills of the dam behind you.
2. Up on the aqueduct, just before the drain. You see the whole loop, the plug and most of the plants.
3. The harbour, from the end of jump 3 to the ship.
4. The first two again with the three water lines in F1 at 0, to see what the water costs.

If the plants cost too much, set `"shadow": false` for them in the race's settings first.

## What's weak

- **The roofs in the flood stand still.** In the plan they float past as moving ramps.
- The floating finish still slides over dry land after jump 3.
- Behind the second half of the race the land is empty hills, further away than you usually look.
- The clouds don't drift.
- The ship's deck is big and rather empty between the finish and the sea.

## Build it again

From `art/race-drain`, with Blender's Python module:

```sh
python look/build.py                   # drain-look.blend and ground-paint.npz, about two minutes
python look/build.py water ship        # only these parts
python look/photo.py start drain       # pictures, see the file for all places. plug is look-the-drain.jpg. They need water.png: python ../../Game/Tools/make_water.py ../../Game/ArtCache
python look/check.py                   # is everything that touches a car still the same?
```

`Game/Tools/races/DownTheDrain.json` names `look/place.py`. The export runs it, and it swaps the plain pieces for the finished ones. Take that line out to get the gray race back.
