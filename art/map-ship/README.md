# UNSINKABLE 7

**A cruise ship at high noon that sank years ago and hasn't been told.** Wooden decks, a red running track where running isn't allowed, a sunken pool, a wedding cake you can drive over, and a king who watches it all through his window. The idea is in [docs/next-maps/ship.md](../../docs/next-maps/ship.md).

![The whole ship](renders/overview.jpg)

![On deck](renders/deck.jpg)

![Before and after, in the running game](renders/before-after.jpg)

[Tank](renders/tank.jpg) · [Up a gangway](renders/gangway.jpg) · [Wedding Cake](renders/cake.jpg) · [Pool](renders/pool.jpg) · [Over the cabins](renders/cabins.jpg) · [Water slide](renders/slide.jpg) · [In the net](renders/net.jpg) · [Lifeboats](renders/lifeboat.jpg) · [The king's window](renders/kelvin.jpg) · [From the bow](renders/bow.jpg) · [Next to the coast, same camera and light](renders/beside-the-coast.jpg) · [From the running game](renders/in-the-game.jpg), where the green water and the black car are faults of the cloud's graphics card

The plan with all names: [plan](renders/plan.jpg). Three pictures of the plain gray ship show what leans and bounces: [rail](renders/rail.jpg), [the deck's waves](renders/waves.jpg), [the Ice Cube](renders/cube.jpg).

One unit is one metre. The bow points to +X, port is +Y. The ground covers X -400…400 and Y -240…240, sea floor included. The deck is 618 × 300 m, and with the net round it you can drive on about 219,000 m².

## The look

**It lies on top of the plain ship and changes nothing you can touch.** `source/dress.py` opens the plain ship, colours it and adds things around it. Every solid piece, the ground and its grip came out of the game's export point by point the same as before. Whatever needs a free place looks for it itself, so after a change of layout you only run it again.

| What | Count |
| --- | ---: |
| Triangles, 768,000 of them ground | 1.16 million |
| Placed pieces, from 60 models | 355 |
| Plants, borrowed from the coast | 144 |
| Things a car knocks away | 45 |
| See-through surfaces | the pool's water |

- **Planks, tiles, ropes and the Wedding Cake are drawn by the game's material** (`Game/Tools/shaders/deck_ground.hlsl`), so they stay sharp up close and cost no pictures. The ground's paint only says where each of them goes.
- **The material also lights and darkens the hills** by which way they face, so slopes can be read at noon. `deck.slopes` in `Game/Tools/maps/Ship.json` keeps the strength.
- **The cake's stripes, icing and sprinkles** follow the sizes in `deck.cake` in the same file. If the cake moves, change them there too. Blender's pictures only show the soft paint underneath.
- **The paint's old gray lives on as a second colour layer called `Kind`.** The game reads from it how the car grips.
- **Words and lines are one flat mesh,** 3.5 cm above the deck. Its material pulls it a little towards the camera, so it doesn't flicker from far away.
- **The 43 tower squares are one mesh** instead of 86.
- **Flat paint, letters, flags, flower boxes and loose things cast no shadow.**
- **The F1 page "Ship's deck"** has planks, tiles, ropes, the light and dark sides of the hills, the sharp cake, the depth of all colours, words, wrecks, sunlight and haze.

Who walks here has clothes of the map's own: [the six surfers](../surfers/crowd-ship/README.md), [the other five](../more-enemies-ship/README.md) and [the kite captain](clothes/captain/README.md), who believes that this is his ship.

The Ice Cube, the loungers that slide and what else only this map shows are in [pieces](pieces/ice-cube/README.md). The band, the buffet queue and the others who are only there to look at have [a page of their own](pieces/company/README.md). So do [the penguins, pelicans and dolphins](animals/README.md), and [the three hats](ship-hats/README.md) the tank can win here.

For the races: `source/ship_kit.py` makes the pieces (flags, letters, loungers, parasols, signs, cabins, wrecks) and knows nothing about this layout. `source/dress_ship.py` and `source/dress_things.py` place them.

### What to measure on the PC

The cloud has no graphics card, so nobody knows the frame rate yet.

1. **Frame rate** on the main deck (start, looking at the bow), on top of the cake and in the net, against the plain ship and the coast.
2. **F1, "Ship's deck":** switch off words and wrecks, and set planks to 0, one after the other. What gets faster is what's too expensive.
3. **The 45 loose things** while a wave walks through them.
4. **Words on the deck from far away and while the ship leans:** do they flicker or float?
5. **The brightness.** It was matched to the coast in pictures from the running game, but without the game's tone correction, because the cloud's software card turns that purple. "Sunlight" and "How deep the colours are" on the same page help to find better numbers, and `sun` and `dye_gamma` in `Game/Tools/maps/Ship.json` keep them.

### What's weak about the look

- **The big pictures here are from Blender.** The cake and the before and after are from the running game, drawn without a graphics card.
- **The deck is big and still open between the pieces,** because the crowds need the room.

## What there is to drive on

[Approach](renders/jump-approach.jpg) and [jump](renders/jump-clear.jpg) in Unreal, before on the left. The deck now meets the tilted rims after the tower sites have been levelled. The high side of the first jump used to stop the buggy. The same approach now gives a clean 27.3 m jump. Try it in F1 under **Ship test drives**.

| Place | What you do there |
| --- | --- |
| **Deck** | Long waves, 4.8 m high and 46 m apart. Their crests run from side to side, so loose things slide along the troughs when the ship leans |
| **Rail** | A bumper round the deck, 1.1 m high. It throws you back instead of stopping you |
| **Safety net** | A soft gutter, 24 m wide, all the way round. A lap is 1.7 km. Fall in and drive on, or let it throw you back |
| **Wedding Cake** | Three round steps up to 26 m, from any side |
| **Dry pool and high dive** | A half-pipe 4.6 m deep, with a 16 m wide ramp that throws you over it |
| **Cabin Crescent** | Eight flat roofs in a bow, 0.6 m lower each time. Hop along them, or drive up from the stern and jump off |
| **Funnel and water slide** | 60 m tall. The slide is 11 m wide, climbs 20 m round it and throws you towards the tank. [A ledge](renders/ledge.jpg) closes the slot between the two, where cars got stuck |
| **Bottle launcher** | Drive in and fly 349 m across the ship, 60 m high |
| **Lifeboats and kickers** | Eight upside-down lifeboats and eight round ramps. Every side works |
| **Helipad, sun decks, pool** | Low hills with flat tops, and water 0.8 m deep |

## Roads

| Road | From wave | Start X, Y | Length | In a straight line |
| --- | ---: | --- | ---: | ---: |
| 1 · Port back | 1 | -198, 202 | 330 m | 283 m |
| 2 · Starboard front | 4 | 188, -200 | 322 m | 275 m |
| 3 · Starboard back | 7 | -190, -202 | 344 m | 277 m |
| 4 · Port front | 11 | 186, 200 | 317 m | 273 m |

All four start on gangways that are 24 m wide and go on under water, so a surfing car can come back up. The steepest part is 28%. Nothing solid stands closer than 17 m to the middle of a road, so every boss fits.

There are 43 tower squares, like on the other maps: 35 near the roads, of which 24 can merge, and 8 more near the tank. For building anywhere, half of the deck is even enough for an 8 m square.

## The rail

**Going overboard now takes a jump, a gap or a real mistake.** At 60 km/h, a car that never steers for 25 seconds goes over the edge 27% of the time. Without the rail it was 85%.

| Never steering for 25 s | Without the rail | With it |
| --- | ---: | ---: |
| 60 km/h | 85% | 27% |
| 75 km/h | 89% | 37% |
| 95 km/h | 92% | 56% |

- **It's open in 18 places,** a fifth of the way round: the four gangways, behind every lifeboat and sun deck, and where races come in and go out. Its ends slope down, so there's no post to hit.
- **From the net you can drive back over it anywhere.** Its outer side is a ramp.
- **Fast cars can still jump over it.** At 95 km/h that's about four in ten of those who go over.
- **It gives back 70% of the speed** you hit it with. That's a line on the ship's F1 page, and 0 makes it an ordinary low wall.

## Its own waves

**A slow crowd that wins because it's so many.** 4,009 surfers in 15 waves, against 2,257 on the coast, in groups of 11 to 22. Most of the others walk with them: nine kids in one coat, and tower breakers. Only 26 car hunters come in a whole round. Kites grow towards the end, because the last boss is one.

| Wave | What happens |
| ---: | --- |
| 1, 4, 7, 11 | A gangway opens |
| 8 | **The board giant** with 210 surfers |
| 9 | Something white on the horizon |
| 10 | **The Ice Cube,** with the big lean and three chests |
| 11 | A calmer moment |
| 14 | 540 surfers and everybody else |
| 15 | **The kite captain** |

The numbers are in [source/waves.py](source/waves.py). In 144 simulated rounds, players who mostly drive, do both, or mostly build won this often:

| | Drive | Both | Build |
| --- | ---: | ---: | ---: |
| Easy | 81% | 94% | 100% |
| Medium | 69% | 81% | 94% |
| Hard | 69% | 56% | 75% |

29 rounds were lost: 11 in the board giant's wave, the others spread from wave 4 to 15. These are first numbers, not balanced ones. The simulation knows neither the lean nor the Ice Cube.

## The lean

Every 45 seconds gravity turns by 6° to one side. That takes 12 seconds, stays for 8 and goes back. **The ground never moves,** so towers, walking and collision stay as they are. All numbers are in [lean.json](lean.json).

| | At 6° | At 12°, wave 10 |
| --- | ---: | ---: |
| Sideways pull | 10% of gravity | 21% |
| Car at 60 km/h without steering, after 3 s | 1.6 m to the side | 3.2 m |
| Car at 95 km/h | 1.8 m | 3.6 m |
| Loose lounger, one lean | 37 m | |
| Beach ball | 27 m | |
| Stunned surfer | 13 m | |

The **Ice Cube** lies in a trough of the bow deck that leads it from side to side, 190 m in all. It stays 35 m away from every tower square and 200 m from the tank.

## What was checked

With the coast's test car and its walking grid, not in Unreal:

- **Ground:** nothing too steep, no sharp edges, no holes, and the rim is closed all the way round.
- **A new, slow car** drives all four roads both ways, a lap of the net, the garage, the slide, the cabins and the way in and out of the races, and reaches all 12 chests. It also does the roads while the ship leans 6° and 12°.
- **Sizes:** the monster truck, tow truck and ice cream truck get everywhere on the open deck. Nothing a car can get under is lower than 4.1 m.
- **Stuck:** of 2,000 starts from rest, 3 didn't get away in two tries. From the bottom of the net you always get back onto the deck.
- **Driving straight on without steering,** 4,000 times: one solid thing in the way every 2.4 km on deck, as before the rail. The rail itself never stops anybody. There's a jump every 66 to 93 m.
- **Enemies** reach the tank from all four entrances and from every open spot on the deck and in the net, 271 to 281 m from the gangways.
- **Whole rounds** run in the simulation, 144 of them, with the ship's own waves.
- **The game's own export** has all 121 markers, 31 new ones, and every solid piece exactly where it was tested.

## What's weak

- **The rail's bounce is a guess.** The test car simply turns round when it bounces. In the game the car flies backwards, still facing the rail, and nobody knows yet how that feels.
- **Fewer jumps than on the finished maps** at 60 km/h: every 93 m, against 58 to 84 m.
- **The waves aren't balanced.** Driving wins less often than building, and in wave 14 the average peak was 424 surfers at once, close to the game's limit of 450.
- **The kite captain is a light last boss.** He has a quarter of the surfer king's health, so the crowd around him is the real danger. [The plan for all new maps](../../docs/next-maps.md) says he needs more, once balancing starts.
- **The sea can't lean the full 6°** in the picture. At the rail that's 18 m, so it would flood the deck. Tilting the camera instead looks right and needs no other change. That's what the pictures show.
- **The lean's numbers for the car are estimates.** The test car has no real tyres.

## What needs a drive in the real game

1. Is the lean fun? Try 4°, 6° and 8°, and how often.
2. Does the net feel better as a road, as a trampoline, or as both?
3. Do the deck's waves throw the car nicely at 60 and 95 km/h, or do they get tiring?
4. Does the rail feel like a bumper or like a wall? Try a bounce of 40, 70 and 100%.
5. Does the big, open deck feel empty?

## Putting it into the game

All of this has happened: the ship is in the game, and leans. These were the steps:

1. **Tables and walking grid:** `python art/map-ship/source/hook_in.py` shows what it would change, and `write` does it: the map's rows in `data/`, the ship's grid, and its two entries in `grid.py`. The checker then asks for one more row, the race that unlocks the ship. That race doesn't exist yet, so the F1 page **Maps** is the way in until then.
2. **Level:** export `map-ship.blend` with `export_art.py -- map <folder> Ship` and build a level named Ship from it, like the other maps. `launch.json` has the launcher and the water level.
3. **The lean, the rail, the net and an F1 page "Ship":** [game/ShipLean.h](game/ShipLean.h) and [game/ShipLean.cpp](game/ShipLean.cpp) go into `Game/Source/WipeoutBuggy`. Three places have to ask them:

| Where | What |
| --- | --- |
| `FBuggySim::Step`, right after the line that adds the missing gravity | `Body.AddForce(FVector(0, FShipLean::Pull(), 0) * Mass);` |
| `Crowd.cpp`, where a surfer's `Usual` pace is worked out | times `FShipLean::Walk(direction it walks in)` |
| `ABuggyPawn`, where the camera gets its rotation | add `FShipLean::Roll(direction it looks in)` to the roll |

New markers in the map: `RailGap_01` to `18`, `NetEdge`, `ShipLean`, `IceCube`, `IceTrough`, `RaceExit`. The cube itself, sliding loungers and pools that spill over aren't built yet.

## Building it again

From this folder, with Blender 5.3 as a Python module (`pip install bpy numpy scipy numba contourpy pillow matplotlib`) and Node:

```
python source/land.py && python source/parts.py          # the ground, then the solid pieces
python ../map-coast/source/steep.py work/collision.npz    # nothing too steep
python source/ways.py roads                               # also: places loot safe sizes net lean
python source/roll.py 16.7                                # free driving, speed in m/s
python source/build.py && python source/verify.py export  # map-ship.blend, and the game's export read back
python source/game_data.py                                # data/ with the waves, without touching the real tables
python source/look.py && python source/plan.py            # pictures of the plain ship, and the plan
```

Then the look, on top of a plain ship that's saved next to it:

```
python source/paint.py                                    # the colours of the ground
SAVE=work/base.blend python source/build.py               # the plain ship
python source/dress.py                                    # map-ship.blend
python source/cover.py                                    # does the deck poke through words, lines or tower squares?
python source/same.py <export before> <export after>       # everything a car can touch, point by point
python source/photo.py                                    # the pictures
```

**`build.py` without `SAVE` writes the plain ship into `map-ship.blend`,** so run `dress.py` afterwards.

`design.py` has every place and size. `place.py` finds new tower squares after bigger changes, and `lean.py` has the lean.

### The folding signs

The two faces now meet at the top. [The view from the deck](renders/pool-sign.jpg) shows the old open top on the left and the upright sign on the right. **F1 → Ship test drives** takes you to both sides of the same sign. It still tips when hit.
