# Pieces for the last ride

The giant dam cracks, the lake runs out, and you surf King Kelvin's golden board down the valley. These are the things you collect on the way: giant swim rings, and surfers who want a lift. The timing comes from [finale.md](../../finale.md).

![A ring ahead, three passengers on board](renders/rings.jpg)
![June wants a lift, the dam ahead](renders/lifts.jpg)

| Ring | Its back |
|---|---|
| ![Ring](renders/ring.jpg) | ![Back of the ring](renders/ring-back.jpg) |

![The six lifts](renders/lifts-close.jpg)
![Close up](renders/faces.jpg)
![Next to the finished king, same camera and light](renders/next-to-the-king.jpg)

## What's in here

| File | What |
|---|---|
| `last-ride.blend` | The ring and the six lifts, each with its bones and clips |
| `last-ride-lods.blend` | Three lighter versions of each, `LOD1` to `LOD3`, on the same bones |
| `surfer-last-ride.blend` | Kip with the five new surfer clips. All other surfers share these bones |
| `last-ride.json` | Where all twelve pieces float, and six places for passengers on the king's board |
| `source/` | The scripts that make all of it |

Metres, Z up, front facing −Y. Clips run at 30 frames a second. Color is painted into the layer `Dye`, there are no textures. The materials are the dam's own without their noise, because noise would crawl over moving things.

| Piece | Size (W × L × H) | Triangles, near to far |
|---|---|---:|
| `Ride Ring`: one of the king's secret spare swim rings. The front says "NOT THE KING'S", the back "HE CAN SWIM". The ring can't swim either, so it wears water wings | 11.3 × 4.3 × 14.4 m | 16,934 / 8,466 / 3,385 / 1,185 |
| `Lift Jetty`: Kip on a loose bit of jetty. "DAM OR BUST" | 4.4 × 3.3 × 7.2 m | 10,076 / 5,037 / 2,014 / 905 |
| `Lift Sofa`: Coco and a cat that hates water. "TO THE BEACH" | 4.8 × 3.2 × 7.2 m | 12,687 / 6,342 / 2,537 / 634 |
| `Lift Bathtub`: Finn, mid-shower. "OUT OF SOAP" | 3.8 × 3.1 × 6.9 m | 13,943 / 6,971 / 2,787 / 696 |
| `Lift Fridge`: Luna and a fish with a cold. "WILL PAY IN SPAGHETTI" | 4.7 × 3.6 × 6.7 m | 12,318 / 6,158 / 2,462 / 614 |
| `Lift Washer`: Bo and a goldfish in the porthole. "NOT A BOAT" | 4.6 × 3.7 × 7.9 m | 10,745 / 5,371 / 2,149 / 536 |
| `Lift Roof`: June on a roof from the sunken town, with a duck still in its night cap. "LATE SINCE 1911" | 4.4 × 4.0 × 7.5 m | 11,959 / 5,979 / 2,391 / 597 |

Sizes include what is under water. The hole in the ring is 7.2 m wide and starts 1.3 m under water, so the board and any car fit through.

## Origins and bones

Every origin is **on the water**, so set Z to the water level of the moment.

- **Ring:** the middle of the opening. Bones `root`, `ring`, `neck`, `head`, `crown`, `wing.L`, `wing.R`, `foam`.
- **Lifts:** the middle of the float. Bones `root`, `float`, `seat`, `sign`, `hand`, `extra`, `foam`. The surfer stands on `seat`. The names are the same in all six, but the bones sit in different places, so each lift needs its own skeleton. The rig's property `surfer` says who waits there.

## Clips

| Clip | Frames | Use |
|---|---:|---|
| `Ring_Bob` | 1–49, loop | Waiting |
| `Ring_Appear` | 1–23, once | Pops up out of the water, for a ring that would otherwise appear in plain sight |
| `Ring_Collect` | 1–19, once | Closes round the car, spins and pops. Attach the root to the board on frame 1, hide the ring at the end |
| `Lift_Bob` | 1–49, loop | Waiting |
| `Lift_Left` | 1–43, once | The surfer pushes off on frame 9, the float dips and the foam hand gives a thumbs up |
| `Lift_Wait` | 1–67, loop | Surfer on a float, thumb out |
| `Lift_Jump` | 1–31, once | Leaves the float on frame 9, turns once in the air, lands on frame 24 |
| `Lift_Party` | 1–43, loop | Dancing on the king's board |
| `Wave_Cheer` | 1–43, loop | Riding along beside you, arms up |
| `Wave_Belly` | 1–49, loop | Riding along lying down |

Start `Lift_Jump` and `Lift_Left` on the same frame. The clip only holds the hop and the turn. The game moves the surfer from the seat on the float to the seat on the board between frames 9 and 24.

`Wave_Cheer` and `Wave_Belly` travel towards −Y. The older `Ride` clip looks sideways: turn it by −73° so its board points along the way.

## Places

`last-ride.json` has one piece every two seconds from second 12 to 34, left and right in turn: six rings 8 m from the board's path, six lifts 13 m from it. Seconds count from the king's defeat, like in `finale.json`. A ring counts within 6 m of the board, a lift within 9 m. From second 29 the water is too shallow for rings, so only lifts come after that.

To get everything the board has to slide sideways at 6 m/s. `python places.py --all` prints water depth and distances for every second.

`seats` are six places for passengers in the space of `kings-board.blend`, first come, first served. The first three stand at the front and look at the driver.

## Worth adding to the F1 menu

- Play any ring, lift or surfer clip on a piece in front of the car
- Passengers on the board: 0 to 6
- Pick-up distance for rings and for lifts
- How fast the board slides sideways
- Things to collect: on or off

## Checked

`python source/check.py` does all of this again and stops if something is off.

- All three files exported as GLB and loaded again: same bones, same clips, poses equal to within a millimetre. A few triangles without any area get lost in the lightest versions
- All loops close
- From outside you only see front faces. The lightest versions have a few tiny holes, up to 2%
- Surfers stand on their floats to within 5 cm. Finn stands in his bath water
- Board and buggy pass through a ring with 0.4 m to spare on each side
- All twelve places are deep enough and clear of islands

## Not solved yet

- **Nothing here has been in Unreal.** The distances, the pick-up sizes and the sideways speed are worked out on paper
- **The pictures show a plain wake under the board** that isn't part of the files. The wave that belongs there is [`kings-ride-wave`](../../../bosses/surfer-king#the-wave-under-his-board)
- **The jokes are small.** At 31 m/s you read the ring and the foam hand from afar, and the sign for about a second. The animals are for screenshots
- **The front passenger and the two longest cars are close.** With arms out, the first passenger comes within 0.1 m of the monster truck and the ice cream truck, or touches them. If it shows, skip the first seat for those two
- The lettering turns to scraps in `LOD2` and is gone in `LOD3`, so don't switch to `LOD2` closer than about 60 m

## Build it again

With Blender 5.3.1 as a Python module, in `source/`:

```
python package.py      # the three .blend files
python places.py       # last-ride.json
python props.py        # freezes poses for the pictures into work/, which Git ignores
python check.py        # all the checks above
python shots.py rings 100 40 work        # or lifts: on the map
python portraits.py 1400 32 work         # each piece alone
```
