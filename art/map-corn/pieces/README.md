# The corn field's own models

![The combine with the cow at the wheel](renders/combine.jpg)

Everything the corn field shows that isn't part of the map itself. [docs/map-tricks.md](../../../docs/map-tricks.md#corn) says what happens, [docs/map-pieces.md](../../../docs/map-pieces.md) how models get into the game.

| Piece | Size | Triangles | What you see |
|---|---|---:|---|
| `Combine` | 24 m wide, 21 m long, 15 m tall | 23,900 | HOLY COMBINE. The cow at the wheel has a license and a phone. Every four seconds she looks up. Popcorn jumps in the bin |
| `Combine_Wheel`, `Combine_Leg` | radius 1 m, height 1 m | 2,000, 300 | The game puts four wheels under it and lets them roll. Over a tower it stands on striped stockings, as long as they have to be |
| `Hay_Bale` | 0.95 m thick | 270 | Around a surfer who went through the combine. Fits the crowd's clip `Baled` |
| `Car_Bale` | 5.6 m long | 2,100 | The same around the car, with its headlights and its mirrors out |
| `Critics` | 19 m across | 11,200 | Three art critics in a saucer: an enthusiast with a beret, a bored one with coffee, a strict one with glasses |
| `Critics_Card_1` to `_10` | 1.9 × 2 m | 300 to 600 | Their score cards, the same from both sides |
| `Farm_Board` | 6 × 4.3 m | 2,500 | BEST CIRCLE OF THE EVENING. The game hangs the card on it |
| `Crow` | 1.9 m tall | 2,000 | Works for a newspaper. Takes a picture of the car, then flies |
| `Hen` | 1.6 m tall | 2,000 | Goggles and arm floaties, because everybody here is a surfer |
| `Pig` | 2 m long | 1,500 | Booked a beach. Lies on a towel with a drink |
| `Kelvin_Job` | 10 m wide, 9 m tall | 15,500 | King Kelvin is the scarecrow's assistant. ASSISTANT, PLEASE FEED. Three crows sit on him |

![The three critics](renders/critics.jpg)
![Crow, hen and pig when the car comes](renders/animals.jpg)
![The board, and both kinds of bales](renders/board-and-bales.jpg)
![King Kelvin at work](renders/kelvin.jpg)

One unit is one metre, Z is up, the front is −Y. The origin is on the ground, except for the saucer (middle of its disc), wheels (hub), cards and bales (their middle). Every moving part hangs stiffly on one bone.

## Clips, 30 frames a second

| Piece | Clip | Seconds | |
|---|---|---:|---|
| `Combine` | `Combine_Drive` | 4, loop | Reel, auger, beacon, exhaust lid, popcorn and the cow |
| `Critics` | `Critics_Look` | 4, loop | They look down at the corn, each in their own way |
| | `Critics_Score` | 2.6 | The cards pop up on the front of the desk one after the other, at 0.15, 0.95 and 1.6 seconds |
| | `Critics_Hold` | 2, loop | Cards up |
| `Crow` | `Crow_Sit`, `Crow_Photo`, `Crow_Fly` | 4 loop, 1.1, 0.5 loop | |
| `Hen` | `Hen_Peck`, `Hen_Startle`, `Hen_Run` | 4 loop, 0.6, 0.3 loop | |
| `Pig` | `Pig_Sun`, `Pig_Up`, `Pig_Run` | 4 loop, 0.8, 0.4 loop | Towel and drink vanish at the end of `Pig_Up` |
| `Kelvin_Job` | `Kelvin_Work` | 8, loop | He tries to scare them once. They hop up and sit down again |

The cards stand at the places `card_A`, `card_B` and `card_C` of `Critics`.

## Paint

One picture, 1024 × 64, for all pieces: a stripe for each colour, light at the top and shaded at the bottom. So the whole set is one paint. The soft shadows in the creases were worked out once by `rig.py`. The import makes the lighter versions for far away.

## Make it again

Blender 5.3.1 as a Python module, from `art/map-corn`:

```sh
python pieces/source/build.py                        # corn-pieces.blend
python pieces/source/look.py combine 900 16          # a quick picture, see views() for the names
blender -b --factory-startup -P ../../Game/Tools/export_pieces.py -- .. --beside Corn     # the .glb files
```

## Weak spots

- Each face has one colour, so nothing here has a fine pattern.
- The cow's phone is hard to see from the ground. From the ramp it's easy.
- Two critics sit close together when the saucer turns away from the car.
