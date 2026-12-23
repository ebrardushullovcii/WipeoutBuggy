# Wipeout Buggy · Eight more weapons

Tornado drift, bubble blower, meteor landing, fire trail, loud speakers, disco ball, harpoon chain and giant octopus. Each has its own `.blend` and `.glb`, an icon and a picture on the coast map. `surfer-actions` and `breaker-actions` hold what they do to the original surfer and tower breaker.

One unit is one metre, Z is up, everything faces −Y like the buggy, 24 fps. Positions below are in Blender axes. No downloaded models or generated images were used.

![Six weapons on the buggy, and the hot sauce on the motorcycle](renders/on-the-cars.png)
![The newer four, first places on the left, second and third on the right](renders/on-the-cars-2.png)

The second places are in [renders/second-places.png](renders/second-places.png).

## The jokes

- **Tornado drift.** Drifting sets off the spin cycle of a washing machine on the roof. Its dial goes Silk, Wool, Jeans, Tornado. Somebody left a red sock in the white wash, so the tornado comes out pink. It wears heart boxers, but a tornado has only one leg, so the other trouser leg flaps empty. When it runs out of wind, the boxers drop and the sock lands on top.
- **Bubble blower.** A pufferfish has the best lungs on the beach, so he plays a tuba full of soap. Every bubble carries a THIS WAY UP sticker, and the surfer inside is always upside down.
- **Meteor landing.** A T-rex in a hi-vis vest waves the meteors in with two light sticks. Of all animals, he should know better. The meteors are proud little pilots, and every landing leaves one giant dinosaur footprint.
- **Fire trail.** A bottle of hot sauce hangs upside down over the exhaust, and a flip-flop smacks its bottom on every boost. The sauce is so hot that the flames themselves pant and fan their mouths.
- **Loud speakers.** A bored largemouth bass in headphones and a gold chain trampolines on an upturned woofer. Every time he lands, the bass drops. The volume goes to eleven.
- **Disco ball.** An armadillo with a mirrored shell has waited his whole life for this. Afro, star shades, bell-bottoms. He shoots up over the car and is the disco ball. Tower breakers turn out to have had ballet lessons.
- **Harpoon chain.** Long, thin and pointed at the front: that is a dachshund. He is fired from his kennel on an anchor chain and bites surfers by the seat of their shorts. He is also too long for the kennel at both ends.
- **Giant octopus.** He came for a quiet day with a deckchair, a drink and The Daily Splash. The surfers are flies, so he swats them with giant fly swatters and never looks up.

## Places on the car

| Weapon | Part | First | Second | Third |
|---|---|---|---|---|
| Personal wave | `WaveTaps` | Both sills<br>(1.12, 0.02, 0.72) | – | – |
| Shark pack | `ChumBucket` | Tow hitch<br>(0, 1.98, 0.44), turned 180° | – | – |
| Beach ball | `BeachBlaster` | Roof, front<br>(0, -0.42, 2.13) | – | – |
| Coconut mortar | `Mortar` | Left rear fender<br>(0.93, 1.02, 1.31) | – | – |
| Rubber duck army | `DuckDispenser` | Right rear fender<br>(-0.93, 1.02, 1.31) | – | – |
| Boomerang surfboard | `Catcher` | Roof, rear<br>(0, 1, 2.24) | – | – |
| Whale drop | `WhaleSignal` | Left front fender<br>(0.86, -1.2, 1.14) | – | – |
| Tornado drift | `Washer` | Roof, middle<br>(0, 0.28, 2.18) | Passenger seat<br>(0.33, 0.04, 0.96), turned 180° | – |
| Bubble blower | `Tuba` | Right front fender<br>(-0.76, -1.24, 1.165), turned 32° | Right edge of the roof<br>(-0.8, 0.26, 2), turned 180° | – |
| Meteor landing | `Rex` | Rear wing, middle<br>(0, 1.72, 1.505), turned 180° | Hood, middle<br>(0, -1.06, 1.035) | – |
| Fire trail | `HotSauce` | Right exhaust<br>(-0.56, 1.835, 0.78) | Left exhaust<br>(0.56, 1.835, 0.78) | – |
| Loud speakers | `Speakers` | Left edge of the roof<br>(0.8, 0.13, 2) | Hood, middle<br>(0, -1.02, 1.045) | – |
| Disco ball | `Podium` | Right edge of the roof<br>(-0.8, 0.13, 2), turned 180° | Hood, middle<br>(0, -1.02, 1.045), turned 180° | Front bumper<br>(0, -2.08, 0.6), turned 180° |
| Harpoon chain | `Kennel` | Rear wing, middle<br>(0, 1.6, 1.505), turned 180° | Passenger seat<br>(0.33, 0.04, 0.96), turned 180° | Front bumper<br>(0, -2.08, 0.6) |
| Giant octopus | `Octopus` | Roof, middle<br>(0, 0.28, 2.18), turned 180° | Hood, middle<br>(0, -1.02, 1.045), turned 180° | – |
| Pinball | `PinballMachine` | Whole roof<br>(0, 0.3, 2.18) | – | – |
| Tsunami | `TsunamiFlippers` | Both sills<br>(0, 0, 0) | – | – |

+X is the car's left. Turns are about Z. `places.json` has the same list, with what blocks what, for the game.

**How to use it.** Give each part its first place that nothing blocks. If a new part finds no place, move the others. `solve()` in `source/places.py` is the whole rule, and there is always an answer.

**Checked.** `source/places.py` sweeps every part through all its clips, and the mortar through a full turn, on real triangles against the car, Nana and every other part. Then it tries all 7,909 possible sets of six. A super weapon never meets its own parents, because they are gone for the round. **Every set fits.** Add each new part to `source/place_list.py` and run it again, it takes about 20 seconds.

- **Motorcycle** (`source/fit.py fire` checks it): `HotSauce` goes on the right burner at (−0.467, 1.284, 0.962), turned (18°, 0, 4.1°), or on the left one at (0.467, 1.284, 0.962), turned (18°, 0, −4.1°). The clamp grips both kinds of pipe.
- `*_RoofArms` belong to the places on the edge of the roof (tuba second, speakers and podium first). `*_BumperArms` belong to the front bumper (podium and kennel third). Hide them everywhere else.
- The kennel's kick when it fires and the dog's return reach past its own space for a moment and were left out of the test.
- The tow truck and the ice cream truck have no models yet. The speakers and the kennel only need a flat spot of 0.6 × 0.6 m.

## Pieces

| Weapon | In the world | Triangles | On the car | Triangles |
|---|---|---:|---|---:|
| Tornado drift | `Tornado_Mesh`, 23 bones | 12,034 | `Washer` | 3,592 |
| Bubble blower | `Bubble`: shell 1,188, sticker 144, burst 1,696 | 3,028 | `Tuba` | 9,092 |
| Meteor landing | `Meteor` | 5,002 | `Rex`, 8 bones | 4,628 |
| | `Footprint` | 3,844 | | |
| Fire trail | `Flame_Orange` or `Flame_Blue`, 7 bones | 2,148 each | `HotSauce` | 3,632 |
| | `Trail_Orange` or `Trail_Blue`, one tile | 3,768 each | | |
| Loud speakers | `BeatRing` | 6,464 | `Speakers`, 6 bones | 5,104 |
| Disco ball | `DiscoBall`, 10 bones | 9,770 | `Podium`, 10 bones | 10,670 |
| Harpoon chain | `HarpoonDog`, 10 bones | 4,270 | `Kennel`, 10 bones | 7,690 |
| | `Chain_Meter` | 864 | | |
| Giant octopus | `OctoArm`, 11 bones | 4,506 | `Octopus`, 10 bones | 5,740 |

The first four share one 2048 colour map and one 2048 roughness/metal map (green is roughness, blue is metal). The newer four share a second pair in the same layout. The tornado also uses a 512 wind map that tiles. Materials: paint, glow, glass, wind, at most three per file.

## What the game code needs

**Size.** Scale evenly by the level's `Radius` from `weapon_levels.csv`, except where noted.

| Piece | Size at scale 1 | Scale |
|---|---|---|
| `Tornado` | 3 m catch radius, about 8 m tall | Radius ÷ 3 |
| `Bubble` | 1.3 m radius, fits the surfer | About 1.5 for the tower breaker |
| `Footprint` | 6 m radius | Radius ÷ 6 |
| `Meteor` | 0.9 m radius | 1.3 to 1.5 looks best |
| `Trail_*` | 4 m wide, 2 m long, for Radius 2 | X only: Radius ÷ 2 |
| `BeatRing` | 8 m reach, around the car | Reach ÷ 8 |
| `DiscoBall` | 10 m reach, shell 1 m in radius, 5.2 m up | Reach ÷ 10 |
| `HarpoonDog` | 1.9 m long | 1 |
| `OctoArm` | 9 m reach, swatter 2 m in radius | Reach ÷ 9 |

**Clips.** Loops end on a copy of their first frame.

| Clip | Frames | What happens |
|---|---:|---|
| `Tornado_Appear`, `_Loop`, `_Vanish` | 25, 49, 31 | Loop turns twice. Vanish leaves boxers and sock on the ground, so remove them after a moment |
| `Washer_Idle`, `Washer_Spin` | 49, 25 | Spin while drifting and while a tornado is out |
| `Tuba_Idle`, `Tuba_Blow` | 49, 25 | The bubble leaves the bell on frame 18. Start `Bubble_Grow` there |
| `Bubble_Grow`, `_Float`, `_Pop` | 21, 49, 25 | Pop bursts on frame 4 and the sticker flutters down |
| `Meteor_Fly` | 25 | In place. Point −Y along the flight |
| `Footprint_Stomp` | 25 | Frame 1 is touchdown. It ends on the finished print |
| `Rex_Wave`, `Rex_Brace` | 25, 30 | Start Brace 9 frames before touchdown |
| `Flame_Ignite`, `_Dance`, `_Out` | 13, 25, 13 | Turn faces towards the camera |
| `Sauce_Idle`, `Sauce_Slap` | 49, 13 | The flip-flop hits on frame 6. Loop while boosting |
| `Speakers_Beat`, `Speakers_Rest` | 25, 49 | He lands on frame 1. Stretch the loop to the `Interval` |
| `BeatRing_Pulse` | 21 | Start it on frame 1 of the beat. Full size on frame 15, then it sinks |
| `Dillo_Groove`, `Dillo_Tuck`, `Dillo_Dizzy` | 49, 15, 43 | On the podium. Tuck ends with him gone |
| `Disco_Rise`, `_Party`, `_Fall` | 25, 49, 21 | Start Rise on frame 13 of Tuck, and Dizzy when Fall ends |
| `Kennel_Wait`, `_Fire`, `_Reel`, `_Home` | 49, 15, 25, 13 | The dog leaves on frame 6. Spawn `HarpoonDog` there |
| `Dog_Fly`, `Dog_Bite`, `Dog_Hold` | 13, 10, 25 | Bite snaps shut on frame 7. Hold while he drags |
| `Octopus_Read`, `Octopus_Swat` | 73, 30 | Start Swat together with `Arm_Swat` |
| `Arm_Hover`, `Arm_Swat` | 49, 30 | Hits on frame 13 |

**Newer four, in more detail**

- `BeatRing` and `DiscoBall` sit on the ground under the car and are not turned with it. Lay the beams (`Disco_Beams`) on the slope, or replace them with real lights.
- `HarpoonDog`: the origin is the chain ring on his back, his nose is 1.9 m ahead. While dragging, put him between surfer and car with his nose on the surfer. Fill the way to the kennel with `Chain_Meter`, one per metre, stretched a little to fit. Its links repeat without a break.
- `OctoArm`: the origin is where it leaves the octopus, at `Arm_Spot`, and the swatter lands 2.4 m lower at size 1. For other sizes, tip the arm up by (2.4 × scale − height above the target) ÷ (9 × scale) radians. One arm per `Count`.

**Surfers.** `surfer-actions` has eleven loops on the surfer's own 20-bone skeleton: `Surfer_Spun`, `_Bubble`, `_Dropped`, `_Blasted`, `_HotFeet`, `_Loud`, `_Dance_Point`, `_Dance_Swim`, `_Dance_Twist`, `_Dragged` and `_Swatted`. They play the same on all six looks of the mixed crowd (`source/crowd_try.py` checks it). Use the clips on the surfers already in the game, not the mesh in this file. Hide the board, on the crowd by shrinking the bone `board` to zero. Spun, Bubble, Dropped and Blasted have their root at the middle of the body, for free flight. The others have it on the ground.

`breaker-actions` is the same for the tower breaker: `Breaker_Headbang` (loud speakers), `Breaker_Ballet` (disco ball), `Breaker_Dragged` and `Breaker_Swatted`. He also has one for each of the first four: `Breaker_Spun`, `Breaker_Bubble` (inside `Bubble` at size 1.5 playing `Bubble_Strain`), `Breaker_Blasted` and `Breaker_HotFeet`.

- Both Dragged loops move towards +Y, seat first. Loud and Headbang are one beat long, so stretch them like the fish.

- Attach caught surfers to the tornado's bones `catch_1` to `catch_3`, and bubbled ones to `Bubble_Catch`.
- Show only one flame colour at a time. Both share one skeleton. Blue is for level 4 and up, and so is `Trail_Blue`.
- Put a trail tile every 2 m along the drive. The front and back edges match. A few faces per 2 m are enough, because the small flames on the tile have none.
- `Meteor_Fire` can be hidden once the game has its own fire effect.
- Lay `Footprint` and `Trail_*` on the slope. They are flat and do not bend over bumps.

## Only in the pictures

Exhaust fire, dust and scenery are staging. Wind, fire and soap need real effects in the game.

## Known limits

- Import into Unreal is not tested, and there are no collision shapes or simpler versions for distance.
- On the mixed crowd, raised hands press into big hair and hats in a few poses.
- The surfer's face is fixed, so he smiles through everything.
- The footprint and the trail are flat, so they can poke into sharp bumps.
- Rex's hard hat brushes the tail of the roof surfboard when he ducks.
- The tuba's bell and Rex on the hood block some of the driver's view. The game camera sits behind the car, so it only shows from the front.

## Export and rebuild

Git ignores GLB files. To write all ten from the `.blend` files, on any machine:

```sh
blender -b --factory-startup -P source/export.py
```

To rebuild from the scripts, from `source/`, with Blender 5.3.1:

```sh
./run.sh package.py tornado     # or bubble, meteor, fire, speakers, disco, harpoon, octopus: writes the .blend and .glb
./run.sh surfers.py save        # surfer-actions, and breakers.py save for breaker-actions
./run.sh check.py tornado       # imports the GLB again and compares it, also: surfers, breakers
./run.sh places.py              # all parts, all places, all sets of six, writes places.json
./run.sh icon.py tornado && python finish_icon.py tornado-drift
./run.sh shot.py tornado-drift 100 32 renders
```

`run.sh` waits for a free slot, enough memory and runs at low priority. On Windows use `blender -b --factory-startup -t 3 -P script.py -- args`. `paint.py` and `paint_b.py` redraw the maps and need Pillow, NumPy and Mac fonts, but the finished maps are included. Pictures read the sibling art folders and never write to them. On 16 GB, render one picture at a time.
