# Props for the small surprises

Six surprises, two for each map. The rules are in [docs/more-surprises.md](../../docs/more-surprises.md), the plan in [models.md](../../docs/more-surprises/models.md), part 7. This page says what's in each file and how to use it.

![Lunch break on the coast: everybody sits down and unwraps a sandwich](renders/map-lunch.jpg)

| Surprise | Map | File | On its map |
|---|---|---|---|
| [Lunch Break](#lunch-break) | Coast | `lunch-break/lunch-break.blend` | [picture](renders/map-lunch.jpg) |
| [Gull Heist](#gull-heist) | Coast | `gull-heist/gull-heist.blend` | [picture](renders/map-nest.jpg) |
| [Mirage](#mirage) | Redwater | `mirage/mirage.blend`, `mirage/mirage-dive.blend` | [picture](renders/map-mirage.jpg), [the bar](renders/map-bar.jpg) |
| [Tumbleweed Derby](#tumbleweed-derby) | Redwater | `tumbleweed-derby/tumbleweed-derby.blend` | [picture](renders/map-derby.jpg) |
| [Safety Inspection](#safety-inspection) | Dam | `safety-inspection/safety-inspection.blend`, `safety-inspection/beaver-inspector.blend` | [picture](renders/map-inspection.jpg) |
| [The Plughole burps](#the-plughole-burps) | Dam | `plughole-burps/plughole-burps.blend` | [picture](renders/map-burps.jpg) |

**The same everywhere:** one unit is one metre, Z up, front is −Y, 30 pictures a second. Frame 1 is the first, and loops end on a copy of it. Every moving part is one bone, straight on `root`. `_LOD0` is near, `_LOD2` is farthest. Names with `_Col` are the simple shapes that stop things, and everything else is only for looking at.

**For the import:** `Game/Tools/bake_props.py` finds loops by their name. It doesn't know these five yet: `Lunch_Chew`, `Lunch_ChewFast`, `Nest_Sway`, `Mirage_Stuck`, `Beaver_Point`.

## Lunch Break

![Hop, thump, chew, chew faster, up again](renders/close-lunch.jpg)

| Object | What it is | Triangles |
|---|---|---|
| `LunchHorn` | A factory horn on a pole, 7.7 m high, with a paper bag over it. Origin on the ground, in the middle of the pole. Only the pole is solid | 2,800 / 1,498 / 453 |
| `Sandwich`, `SandwichBite` | Whole, and with a bite out of it. Both hang on the crowd's bone `hand.R` | 1,076 / 420 / 128 |

| Clip | On | Frames | | What happens |
|---|---|---|---|---|
| `Horn_Idle` | horn | 1–61 | loop | The bag moves in the wind |
| `Horn_Blow` | horn | 1–91 | once | Three blasts **on frames 13, 37 and 61**. Each one blows up the bag |
| `Lunch_Sit` | crowd | 1–37 | once | A hop, and down on their behinds on frame 14 |
| `Lunch_Chew` | crowd | 1–61 | loop | One bite on frames 11–16, then a full mouth |
| `Lunch_ChewFast` | crowd | 1–25 | loop | For whoever gets hit |
| `Lunch_GetUp` | crowd | 1–35 | once | The rest goes in at once, and up |

- **Sandwich:** show `Sandwich` from frame 20 of `Lunch_Sit` and swap it for `SandwichBite` on frame 14 of the first `Lunch_Chew`. Hide it on frame 10 of `Lunch_GetUp`.
- **Surfboards:** these clips shrink the bone `board` to nothing, so the board is gone while they eat.
- `Lunch_Sit` starts and `Lunch_GetUp` ends in the first frame of the crowd's `Idle`. Blend from `Run` and to and from `Lunch_ChewFast` over about 0.15 s.
- Start everybody at another point of the loop, otherwise 200 of them bite at once.

[The horn up close](renders/close-horn.jpg)

## Gull Heist

![The nest](renders/close-nest.jpg)

| Object | What it is | Triangles |
|---|---|---|
| `Nest` | Straw and branches, 18 surfboards, 8 pairs of sunglasses, three eggs that are too cool for this, and one tuba | 24,902 / 6,401 / 1,733 |
| `Nest_Col` | What the car drives on | 960 |

- **Size:** 7 m at the rim, 17 m at the foot, 1.57 m high, with a dip of 0.6 m in the middle. The tuba reaches up to 4.7 m.
- **The ramp is 17.6° on every side**, and nowhere steeper. Boards, glasses and tuba aren't solid, so nothing in the nest can stop the car.
- **The ground at X 126, Y 40 isn't flat.** It goes from 1.3 m below the middle to 1.0 m above it. Tilt the nest with the ground, which is about 3.6° there: 0.040 up for each metre along X, 0.048 along Y, middle at Z 11.66. The ramp also goes on 0.7 m under its foot, so it still ends in the ground where that is lower. On the uphill side the car climbs those 3.6° on top.
- **Plants:** keep a circle of 9 m free of them, otherwise flowers grow through the straw.

| Clip | Frames | | What happens |
|---|---|---|---|
| `Nest_Sway` | 1–91 | loop | Boards and tuba rock a little |
| `Nest_Burst` | 1–76 | once | Squashed, and on frame 5 everything flies up and out. The mound is flat by frame 50, the last things are gone by frame 75 |

Take `Nest_Col` away on frame 5 of `Nest_Burst`. The gulls are the ones in [art/finds](../finds/README.md).

## Mirage

![The bar gives away everything](renders/map-bar.jpg)

| Object | What it is | Triangles |
|---|---|---|
| `Mirage` | A lake 36 m across, three palms, the bar, a rubber duck and a deck chair | 20,588 / 7,231 / 3,281 |
| `DiveHeap` | The sand around somebody's neck, 2 m across | 468 / 180 / 77 |

- **Where:** X −186, Y −104, Z 4.74, turned by 90° so that its front looks along +X, towards the garage.
- **The lake is made for exactly that ground.** The road there goes up and down by more than a metre, and level water would be cut in two by it. So the lake lies on the ground like a cloth, up to 15 cm above it, and the car drives on top. If the map's ground changes there, run `python3 source/mirage.py ground` and `python3 source/mirage.py`. Anywhere else it won't fit.
- **No collision at all.** The car drives through the bar too.
- **See-through:** the material has an alpha of 0.86. **The shimmer is only movement:** in `Mirage_Idle`, every part gets a bit taller, shorter and pushed sideways, each in its own rhythm. A real heat haze needs a material in the game.

| Clip | On | Frames | | What happens |
|---|---|---|---|---|
| `Mirage_Idle` | mirage | 1–121 | loop | Hot air |
| `Mirage_Appear` | mirage | 1–45 | once | The water spreads, then everything else grows out of the ground |
| `Mirage_Vanish` | mirage | 1–31 | once | A shiver, one last stretch, and gone |
| `Mirage_Dive` | crowd | 1–33 | once | Headfirst. The head is in the sand **on frame 23** |
| `Mirage_Stuck` | crowd | 1–41 | loop | Pushes, and wriggles with both legs |
| `Mirage_Out` | crowd | 1–55 | once | Out on frame 13, sits down on frame 23, shakes the sand off, gets up |

They dive on the spot and don't move forward. Put a `DiveHeap` on the ground there on frame 23 and take it away on frame 13 of `Mirage_Out`. It has the colour of Redwater's sand. Both clips fit the crowd's `Idle` at the outer ends, and the board is gone meanwhile.

![From the jump to sitting there, a bit confused](renders/close-dive.jpg)

## Tumbleweed Derby

![Number 2 is in the lead](renders/map-derby.jpg)

Everything here goes on the skeleton of [`Tumbleweed`](../wildlife/README.md), with four versions like all wildlife. The colours are in the points, not in a picture, so use the wildlife's material.

| Object | What it is | Triangles |
|---|---|---|
| `GoldenTumbleweed` | Instead of the plain ball | 5,572 / 1,800 / 546 / 144 |
| `ChestInside` | Instead of the gopher: a chest with sunglasses. It uses his bones, so it peeks and pants like him | 2,333 / 1,865 / 236 / 148 |
| `StartNumber_01` to `_12` | Two round plates, one on each side, turning with the ball. Each number has a colour of its own | about 900 / 450 / 220 / 64 |

- **For the normal ones,** the game adds one `StartNumber` to the tumbleweed it has. With 40 of them, every number is there three or four times.
- **`Golden_Burst`**, 1–49, once: the last bump. The ball flies apart and is gone on frame 23, and the chest hops out and lands on frame 33. After that, put a real chest there.
- The other five clips are the tumbleweed's own. **Here they start on frame 1, in the wildlife's file on frame 0.**
- In the pictures they are 1.3 times as big as in the wildlife's file.

[Numbers up close](renders/close-numbers.jpg) · [The golden one bursts](renders/close-derby.jpg)

## Safety Inspection

![Everybody gets a hat](renders/close-hats.jpg)

| Object | What it is | Triangles |
|---|---|---|
| `HardHat` | Hangs on the crowd's bone `head`. One size, too big for everybody | 1,330 / 460 / 138 |
| `InspectionSign` | NO HELMET, NO ATTACK. 3 m wide, 3.9 m high | 1,060 / 900 / 262 |
| `HatCrate` | A crate of hats in other colours, 2 m wide | 2,472 / 1,100 / 340 |
| `Checklist`, `Whistle` | For the beaver's bones `hand.L` and `hand.R`. Four versions, coloured points | 1,219 / 1,219 / 48 / 48 and 278 / 180 / 36 / 28 |

- **The dam's crowd already wears hats,** and the hard hat goes on top. The plunger, the lampshade and the weather vane stick out through it. That's on purpose: it costs nothing and it's the joke. It also covers the hair of all six on the coast and in the desert.
- **Beaver:** `Beaver_Whistle`, 1–61, once, three blasts on frames 17, 28 and 39. `Beaver_Point`, 1–73, loop: goes down the list and points at the next one. Both are on the skeleton of [`Beaver`](../wildlife/README.md) and hide his log. They fit onto each other. Blend from his other clips.
- The hat stays on afterwards, so show it for as long as the 20 % lasts.

[The beaver up close](renders/close-inspection.jpg)

## The Plughole burps

![Eight lost things](renders/close-burps.jpg)

| Object | Size | Triangles |
|---|---|---|
| `Piano` | 2.5 m wide | 2,616 / 1,500 / 370 |
| `Fridge` | 2.4 m high | 2,882 / 1,498 / 332 |
| `TelephoneBox` | 3.5 m high | 2,594 / 1,500 / 408 |
| `LeftBoot` | 3.3 m long, 3.1 m high | 4,132 / 1,495 / 329 |
| `Bathtub` | 3 m long | 4,440 / 1,500 / 397 |
| `FishingRod` | 4.5 m long | 2,056 / 1,500 / 354 |
| `Sofa` | 3.3 m wide, with an octopus that has the remote | 4,664 / 1,496 / 327 |
| `WeedyChest` | 2.2 m wide. The eighth thing, a chest | 4,934 / 1,497 / 352 |
| `Shadow` | A round shadow, 4 m from the middle to the edge, soft towards the outside | 280 |

- **The origin is in the middle of each thing,** so they can tumble. No clips: the game throws and turns them.
- Each has one or two simple blocks for collision, named `_Col`, `_Col_1` and `_Col_2`.
- **`Shadow`** has its own see-through material, with the strength in the points' alpha. Put it 10–15 cm above the ground and tilt it with the ground.
- They are new models, not the ones on the lake floor, because those are parts of the map.

## F1 menu

One page for all six: a button that starts each surprise right in front of the car, and one that ends it. Then lines for the lengths and amounts in the table of [more-surprises.md](../../docs/more-surprises.md), the height of the nest, how see-through the mirage is, the size of the hard hat, and a switch that shows the simple shapes.

## Sounds

- **Horn:** three blasts, each a bit more muffled by the bag. Then paper, and chewing.
- **Nest:** the tuba plays one low note when the car drives in, and a long wrong one when everything flies.
- **Mirage:** a harp, a splash that turns out to be sand, and muffled talking while they're stuck.
- **Derby:** a starting bell, and a rattle for the golden one.
- **Inspection:** the whistle, and a plastic knock for every hat.
- **Burps:** the rumble, then one sound for each thing. The piano plays all its notes at once.

## What's weak, invented or untested

- **Nothing here has been in the game yet.** Everything was only looked at in Blender, on the finished maps.
- **The mirage doesn't shimmer** like hot air, it only wobbles. And while it appears and vanishes, the lake shrinks towards its middle, so for a moment it can be up to a metre above or inside the ground.
- **The nest is a big model.** 24,902 triangles is fine for one, but not for several.
- **Burst and tumbling** are simple curves, not physics. Boards can pass through each other.
- **In `Lunch_GetUp`** a foot goes up to 8 cm into the ground around frame 19.
- **Paint:** very thin slivers, up to one triangle in ten, share the paint of their neighbour. It only shows from very close.
- **Checked:** loops close to within 0.1 mm, clips that follow each other fit to within 1.1 mm, and all files came out of a GLB again exactly as they went in.
- **Invented here, not in the plan:** the eggs, the duck, the deck chair, the crate of hats, `DiveHeap`, `Horn_Idle`, `Mirage_Idle`, `Mirage_Appear`, `Mirage_Vanish` and `Golden_Burst`.

## Building it again

Blender 5.3.1, or Python 3.13 with `bpy` 5.3.1, plus Pillow for `maps.py`. All in `source`:

| Script | What it does |
|---|---|
| `maps.py` | Paints the lettering and the straw |
| `lunch.py`, `nest.py`, `mirage.py`, `safety.py`, `burps.py` | Build one file each, with paint. One to two minutes |
| `derby.py`, `beaver_clips.py` | The same with the wildlife's tools |
| `check.py` | Measures loops, transitions, slopes and simple shapes |
| `export.py` | Writes every GLB into `work/glb`, loads it again and compares |
| `pictures.py`, `scenes.py` | The pictures on the maps. **They use the stages of `art/super-weapons` and `art/surfers`** |
| `closeups.sh` with `look.py`, `people.py` | The pictures on a plain background |
