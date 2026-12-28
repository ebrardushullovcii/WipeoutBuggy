# Wipeout Buggy · Super weapons

Ten super weapons, each with its own `.blend` and `.glb`, an icon and a picture on the coast map. The design for an eleventh, Slip and slide, is in `source/slip_and_slide.md`.

| Super weapon | Parents | The joke |
|---|---|---|
| **Pinball** | Beach ball + boomerang surfboard | The road becomes a pinball table. The giant ball's angry eyebrow is the boomerang: every bounce throws it off, and it lands back on his face. Surfers he hits get stuffed into beach balls and bounce around too |
| **Tsunami** | Personal wave + whale drop | Ten Belly Flos do the stadium wave for you. They ride the ring backwards, cheering, and never notice they are bulldozing the crowd behind them. They start as babies beside the car and grow with the ring |
| **Sharknado** | Shark pack + tornado drift | The tornado is a fairground swing ride, and the sharks are having the best day of their lives. One screams with his fins up, one is seasick, one wears sunglasses and holds an ice cream. Surfers end up in the empty seats |
| **Nuclear ducks** | Rubber duck army + bubble blower | Bath bombs. A giant duck in a shower cap floats in inside a soap bubble with its own bath plug in its beak, like a pin. It spits the plug out, swells up in three gulps and becomes an even bigger duck made of foam. The surfers leave squeaky clean, calmly shampooing in mid-air |
| **Meteor shower** | Meteor landing + coconut mortar | Flaming giant coconuts, each hanging on to a tiny cocktail umbrella as if it were a parachute. They land as cocktails: the lid flies off, a straw and a bigger umbrella spring out. And after all this time a T-rex finally gets to throw them |
| **Fire tornado** | Fire trail + tornado drift | A flamenco dancer in a skirt of flames, so hot that she has to fan herself, with flip-flops for castanets. When her time is up, she goes out with a deep curtsy. Surfers near her cannot stand still |
| **Kraken** | Giant octopus + harpoon chain | "Walk the dog" is a yo-yo trick, so giant octopus arms play yo-yo with giant dachshunds. A dog flies out rolled up on his chain, lands, gallops through the crowd with surfers riding on his long back, and gets reeled in again. The octopus sits on the kennel and reads KRAKEN SEEN: "NOTHING UNUSUAL," SAYS OCTOPUS |
| **Dance floor** | Disco ball + loud speakers | The bass drops: a giant, bored largemouth bass falls out of the sky onto a record as wide as the road. He is a fish out of water, so he flops, until one flop too many leaves him spinning on his lips. The armadillo jumps onto his tail and spins the other way. Everybody takes it for the new dance and copies all of it, headspin included. Then he drills himself into the ground, and a moment later he falls out of the sky again |
| **Ghost army** | Ghost cars + roof tower | A ghost says BOO, a baby says BOO-HOO. The ghosts of your buggy are baby buggies: six haunted prams on off-road tyres, each with a giant baby of one of your towers under a blankie that is too short. The pacifier pops out and hits somebody, then the crying starts. On the car, the ironing ghost has been moved to the night shift |
| **Storm grid** | Lightning link + laser headlights | A cat and a light can only end in one thing: the laser pointer. The ants aim it, and a thundercloud with the face of the cat on your car, as big as a bus, hunts the red dot over the crowd. Her lightning wool ties all towers together |

| | |
|---|---|
| ![Pinball](renders/pinball.png) | ![Tsunami](renders/tsunami.png) |
| ![Sharknado](renders/sharknado.png) | ![Nuclear ducks](renders/nuclear-ducks.png) |
| ![Meteor shower](renders/meteor-shower.jpg) | ![Fire tornado](renders/fire-tornado.jpg) |
| ![Kraken](renders/kraken.png) | ![Dance floor](renders/dance-floor.jpg) |
| ![Ghost army](renders/ghost-army.png) | ![Storm grid](renders/storm-grid.png) |

Five of them also from the building view:

![Pinball from above](renders/pinball-from-above.png)
![Tsunami from above](renders/tsunami-from-above.png)
![Sharknado from above](renders/sharknado-from-above.png)
![Nuclear ducks from above](renders/nuclear-ducks-from-above.png)
![Kraken from above](renders/kraken-from-above.png)

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z. Every piece has its own root empty. The roots stand in a row for inspection, so set the root position when spawning. Icons are in `icons/`, 512 × 512, transparent. The gold and teal seal behind them marks a super weapon. `finish_icon.py` draws it, so all 14 can share it.

## Pieces

All clips run at 30 fps, stay in place and loop on a copy of frame 1, unless they say once.

| Piece | What | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---:|---:|---|
| `Boing` | Ball, 4 m | 10,066 / 3,200 / 884 | 7 | `Boing_Bounce`, `Boing_Flip`, 20 frames |
| `Bonk` | Boomerang board with a clown nose, 4.5 m, same face on both sides | 7,988 / 2,555 / 708 | 5 | `Bonk_Bounce`, 20 |
| `BallKid` | The approved surfer stuffed into a beach ball | 5,073 / 1,723 / 811 | 7 | `BallKid_Bounce`, 16 |
| `PinballMachine` | Car part | 8,752 / 2,799 / 785 | 10 | `Machine_Fire`, 32, once |
| `FloWave` | One tenth of the ring: `FloWave_Water` and `FloWave_Flo` | 6,926 / 2,281 / 727 | 13 | `Flo_StadiumWave`, 24 |
| `BigWave` | The Big One: a straight piece of the same wave, 20 m long and open at both ends, in `big-one.blend`. Its foam is in the next row | 752, the same for near and far, so the ends keep fitting | 1 | none |
| `BigWaveFoam_1` to `BigWaveFoam_4` | The foam of that piece in four quarters of 5 m, each around its own middle, so the game can take away the ones right in front of the camera | 486 to 544 each | 1 | none |
| `BigWaveEnd_L`, `BigWaveEnd_R` | The two outer ends of the whole wave, 9 m, running out into foam. L is the one at +X | 1,140 each | 1 | none |
| `BigFoam` | The foam around a Flo where she breaks through, in her own space | 1,084 / 650 / 324 | 1 | none |
| `WaveKid` | The approved surfer carried off on his board | 6,072 / 2,063 / 910 | 5 | `WaveKid_Ride`, 24 |
| `TsunamiFlippers` | Car part | 5,656 / 1,808 / 508 | 7 | `Flippers_Wave`, 30, once |
| `Sharknado` | Tornado, canopy, five sharks, three empty seats. 5 m to the sharks, 14 m tall | 16,038 / 5,111 / 1,400 | 28 | `Sharknado_Loop`, 48. `Sharknado_Appear` and `_Vanish`, 30, once |
| `SharkWasher` | Car part. `SharkWasher_HitchArms` (600) only for its place at the back | 2,938 / 1,013 / 345 | 5 | `SharkWasher_Idle`, 48. `SharkWasher_Spin`, 24 |
| `BathDuck` | Duck, 3 m tall, swells to about 7 m. `BathDuck_Bubble` is a second, see-through mesh | 3,598 / 1,150 / 356, bubble 856 / 385 / 154 | 10 | `Duck_Float`, 48. `Duck_Fuse`, 41, once |
| `FoamDuck` | The blast: foam ring of 7.5 m and a duck of foam | 8,984 / 2,510 / 1,147 | 11 | `FoamDuck_Boom`, 42, once |
| `BathTub` | Car part | 3,984 / 1,295 / 435 | 7 | `BathTub_Idle`, 48. `BathTub_Fire`, 30, once |
| `CocoMeteor` | Coconut, 4.2 m, with everything it needs to become a drink | 6,505 / 1,907 / 532 | 13 | `Coco_Fall`, 24. `Coco_Land`, 59, once |
| `RexMortar` | Car part | 6,946 / 2,080 / 683 | 11 | `RexMortar_Idle`, 48. `RexMortar_Fire`, 32, once |
| `FireTornado` | Dancer, 6 m to the hem, 14 m tall | 13,546 / 4,045 / 1,157 | 21 | `FireTornado_Loop`, 48. `FireTornado_Appear` and `_Vanish`, 30, once |
| `SauceDancer` | Car part | 4,240 / 1,398 / 465 | 8 | `SauceDancer_Idle`, 48. `SauceDancer_Dance`, 24 |
| `KrakenArm` | Arm, pool, chain and dog. The arm is 12 m tall, the dog 10 m long, the middle of the hit is 10 m in front of the arm | 11,840 / 3,788 / 1,420 | 33 | `Kraken_WalkTheDog`, 60, once |
| `KrakenKennel` | Car part | 15,348 / 4,599 / 1,514 | 30 | `KrakenKennel_Read`, 72. `KrakenKennel_Throw`, 29, once |
| `MegaBass` | The fish, 9 m, and his record in three rings, 13 m across | 7,186 / 2,296 / 790 | 16 | `Bass_Drop`, 90, once. `Bass_Worm`, 24. `Bass_Headspin`, 12 |
| `DiscoStar` | The armadillo as a golden disco ball, 8 m. `DiscoStar_Beams` is a second, see-through mesh: ten beams of light, 600 / 402 / 204 | 10,290 / 2,872 / 902 | 13 | `Star_Party`, 90. `Star_BuildUp`, 90, `Star_Appear`, 24, and `Star_Vanish`, 20, once |
| `DanceTile_1` to `_5` | One light-up tile, 2.6 m, in five colours | 70 / 68 / 30 | – | – |
| `DanceShaft_1` to `_5` | A wall of light for a tile, 1 m high, see-through | 8 / 8 / 8 | – | – |
| `DJBooth` | Car part. `DJBooth_RoofArms` (416) only for its place on the edge of the roof | 13,944 / 4,413 / 1,785 | 21 | `DJBooth_Groove`, 48. `DJBooth_Drop`, 29, once |
| `GhostPram` | One ghost: `Pram_Mesh`, `GhostFace_Mesh` and one of `Blankie_1` to `_6`. 6.8 m tall. The baby is `Baby_<tower>` from `last-weapons/roof-tower` | 9,210 / 3,401 / 1,215 | 21 | `Ghost_March`, 24. `Ghost_BooHoo`, 18. `Ghost_Appear`, 18, and `Ghost_Vanish`, 20, once |
| `Pacifier` | What hits, 1.5 m | 716 / 286 / 114 | – | `Pacifier_Fly`, 12 |
| `BooHoo` | The two words and a ring of tears, 16 m in radius | 2,404 / 1,202 / 528 | 4 | `BooHoo_Pop`, 21, once |
| `NightShift` | Car part | 7,518 / 2,479 / 819 | 25 | `NightShift_Rock`, 72. `NightShift_Panic`, 18 |
| `StormCat` | The thundercloud, 6 m long without the tail | 16,012 / 5,099 / 1,586 | 22 | `Storm_Chase`, 16. `Storm_Pounce`, 46, `Storm_Appear`, 25, and `Storm_Vanish`, 24, once |
| `Wool_A` to `_C` | 8 m of lightning wool, three shapes that take turns | 296 / 148 / 62 | – | `Wool_Crackle`, 6 |
| `WoolBall`, `RedDot`, `Laser_Line` | The ball of wool, 3 m. The dot, 4 m. One metre of beam | 4,212 / 1,474 / 913, 406 / 243 / 162, 36 / 34 / 34 | – | `WoolBall_Roll`, 24. `Dot_Jitter`, 12 |
| `LaserCat` | Car part | 17,254 / 5,483 / 1,859 | 31 | `LaserCat_Aim`, 48. `LaserCat_Zap`, 12 |

**Lighter versions.** The .blend holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `<name>-lod1.glb` and `<name>-lod2.glb` have them without clips, like the other enemies and the crowd.

## How many at once

A round can have two super weapons, several normal ones and 300 surfers on screen. These limits keep each super weapon at roughly 25,000 to 50,000 triangles, about as much as three or four surfers up close. They are suggestions, not measured in Unreal.

| Super weapon | Every | Most pieces at once | Which version | Triangles then |
|---|---:|---|---|---:|
| Pinball | 1.6 s | 10 balls and boards, 20 stuffed surfers. Remove the oldest first | 2 full, 4 LOD1, 4 LOD2 | about 45,000 |
| Tsunami | 1.5 s | 2 rings, so 20 `FloWave` | LOD1 for all, LOD2 beyond 45 m | about 45,000 |
| Sharknado | 5 s | 6, because old ones are leaving while new ones arrive | 1 full, 3 LOD1, 2 LOD2 | about 35,000 |
| Nuclear ducks | 2 s | 8 ducks and 6 foam ducks | 2 ducks and 1 foam duck full, the rest LOD1 | about 40,000 |
| Meteor shower | 2.2 s | 7 coconuts | 2 full, 5 LOD1 | about 25,000 |
| Fire tornado | 5 s | 4 | 1 full, 3 LOD1 | about 25,000 |
| Kraken | 1 s | 12 arms. Each needs 2 s, so start 6 to 8 per throw and keep the rest for later | 2 full, 6 LOD1, 4 LOD2 | about 50,000 |
| Dance floor | 3 s | 1 fish, 1 disco star with its beams, 120 tiles and up to 30 shafts as instances | full | about 27,000 |
| Ghost army | 0.6 s | 6 ghosts, each with a baby in its LOD1 | 2 full, 4 LOD1 | about 45,000 |
| Storm grid | 0.4 s | 1 cat, 1 ball, 1 dot, 10 links with about 50 pieces of wool as instances | full, wool beyond 45 m LOD1 | about 35,000 |

- As a rule: full up to 20 m, LOD1 up to 45 m, LOD2 beyond, and never more full ones than in the table.
- The car part is always LOD1 while driving. The full one is for the garage and the merge screen.
- With more than one super weapon, take LOD2 from 30 m on and update the skeletons beyond 45 m only every second frame.
- Caught or thrown surfers are the ones already in the crowd, so they cost nothing extra except their clip.

## Pinball in the game

- Five at once, for example three `Boing` and two `Bonk`. Frame 1 is the touch: Boing on the ground, Bonk on his target. Move the root along the jump and stretch the clip to the jump's length.
- Boing's origin is his centre, 2 m above the ground. Turn his face roughly towards the camera, that is where the fun is. Use `Boing_Flip` now and then.
- Tilt `Bonk` so his deck is a little towards the camera.
- Swap a beaten surfer for `BallKid` at the same place and heading, let it hop two or three times, then remove it. Cap how many exist at once.
- `PinballMachine` sits at (0, 0.30, 2.18) in buggy space and takes both roof places. Balls leave at `Ball_Spawn` on frames 10, 13, 16, 19 and 22. `reel_1` (left) to `reel_5` turn 36° about X per digit, so they can show the real number of hits.

## Tsunami in the game

**Since 28 December the game draws something else:** the whole whale of the whale drop leaps out of the waves, rolls over and dives back in. The ring's water is one closed wave made in code, see `RingPiece()` in `WaveFoot.cpp`. `FloWave` and `BigFlo` below, only a head and flippers, are what the F1 switch "whole whales" brings back. The game had squashed them to about half their height, and the calm view shrank each tenth of the ring on its own, so the ring fell apart into flat tiles.

- Spawn ten `FloWave` around the car, 36° apart. The origin is on the ground under Flo and the car is in her −Y direction. At distance `r` from the car, place each at that distance and scale it evenly by `r / 30`. Then the ten always close the ring.
- Go from `r` = 3 to 30 in about 2 seconds. A new ring starts every 1.5 seconds, so a baby ring and a big ring are visible together. Hit surfers when the ring reaches them. At the end, sink it into the ground.
- Start each clip `i / 10` later than its neighbour. Then the arms go round the ring like in a stadium.
- **Hills:** keep each Flo upright on the ground. The bones `end_L` and `end_R` move the two ends up or down. Set each to the ground height halfway to that neighbour, minus Flo's own height, divided by the scale. Neighbours then meet without a step.
- Scroll U of the water texture to make it flow, as with the personal wave.
- `RideSpot_1` to `RideSpot_4` mark the crest. Put `WaveKid` there at normal size, facing the car. The spots do not follow the end bones: add 80, 55, 55 and 80% of the height of the end on their side.
- `TsunamiFlippers` sits at the buggy's origin and takes both bath tap places. The whale signal's place on the wing stays free. The arms are up on frames 10 to 20, so spawn the ring on frame 10.

## The Big One in the game

![The Big One from the car and from the side, as a mock-up](renders/big-one.jpg)

The picture is a mock-up from Blender with posts for surfers and boxes for the tank and the car, not the game.

![A seam from close up, on flat ground and on a slope](renders/big-one-seam.jpg)

- `bake_props.py` makes `BigFlo` from `tsunami.blend`: Flo without her tenth of the ring.
- Lay `BigWave` end to end across the whole width, twelve times. It rolls towards its +Y, the same way round as `FloWave`. Scale Y and Z by the size, and X by the length a piece has to cover divided by 20 m. Lean each piece about the rolling direction so both ends are on the ground. What happens at one end of the model happens at the other, so neighbours close up, and the skirt reaches 1.1 times its height below the ground. Make every piece 3 % longer than its place and every second one 0.6 % bigger, so neighbours are tucked into each other. The model has a streak of foam down both ends that lies over the seam.
- Each piece gets its foam from `BigWaveFoam_1` to `_4`, with the piece's turn and size, at -7.5, -2.5, 2.5 and 7.5 m along the piece's X. `BigWave` itself only carries the streaks over its seams.
- Put `BigWaveEnd_L` and `BigWaveEnd_R` at the two outer ends, at the same size.
- `BigFlo` and `BigFoam` share one place and size: on the line of the wave, on the ground, scaled evenly. As many as fit side by side.
- At size 1 the crest is 0.86 m ahead of the middle and 3.37 m up. Whoever rides stands there.
- **On a slope the skirt shows**, because a wave is up to 35 m deep and lies on the ground under its middle. The game covers it with water made in code: `WaveFoot.cpp`, drawn with every `BigWave`, `BigWaveEnd_L`, `BigWaveEnd_R` and `FloWave` in the same place and size. Who changes the cut of the wave (`CURL` and the two skirt points) or its picture also has to look at `Cuts` there.
- All four water pieces use `M_Super_Water`, which isn't see-through, and none of them casts a shadow.

## Sharknado in the game

- Scale evenly by `Radius` ÷ 5. Move the root towards the crowd and turn it slowly so the face looks at the camera. The ride itself turns inside the clip.
- Attach caught surfers to `catch_1`, `catch_2` and `catch_3` with `Surfer_SwingRide`. The bone is the middle of the seat, so put the surfer's hips 0.4 m above it. Everyone else in reach plays `Surfer_Spun` from `more-weapons`.
- `SharkWasher` sits at (0, 0.28, 2.18), the washing machine's place. Pinball needs the whole roof. With both, put the washer at the back of the car at (−0.20, 2.40, 0.47) and show `SharkWasher_HitchArms`, which stay hidden on the roof. The shark pack's bucket is gone by then. Spin while a tornado is out.
- Scroll U of the water texture so the wind keeps turning between frames.

## Nuclear ducks in the game

- `BathDuck` floats in on `Duck_Float`, moved by the game, to a spot 0.95 m above the ground. Then play `Duck_Fuse`: the bubble pops, it lands on frame 6, spits the plug on frame 18 and is gone on frame 41. On that frame spawn `FoamDuck` at the same place and deal the damage.
- Scale `FoamDuck` evenly by `Radius` ÷ 7.5. The foam ring stays low and its middle is empty, so the crowd and road stay visible. Turn both ducks' faces towards the camera.
- Surfers that fly off play `Surfer_Shampoo` with `Extra_Shampoo` on their head.
- `BathTub` sits at (−1.04, 1.06, 1.31) in buggy space, turned 180°, on the right rear fender. That way the pufferfish faces the player. The tuba's place stays free. Bubbles leave at `Duck_Spawn` on frames 9, 13, 17, 21 and 25. With six ducks per round, let the last two leave together.

## Meteor shower in the game

- Play `Coco_Fall` while the game brings `CocoMeteor` down, flames up. Start `Coco_Land` on the frame it touches the ground: frame 1 is the hit and deals the damage. The straw comes out on frame 8, the big umbrella on frame 12. It sinks away from frame 49 to 60.
- The origin is on the ground in the middle of the hit. Scale evenly by `Radius` ÷ 7. The cracks reach 7 m, the rocks only 3.4 m, so the road stays free.
- Surfers that fly off play `Surfer_Blasted` from `more-weapons`.
- `RexMortar` sits at (1.02, 1.04, 1.31) in buggy space, on the left rear fender. The rear wing stays free. It fires on frames 5, 10, 15, 20 and 25, from `Meteor_Spawn`. Let the coconuts leave the top of the screen and come down a second later.

## Fire tornado in the game

- Scale evenly by `Radius` ÷ 6. Move the root towards the crowd and keep her face roughly towards the camera. Skirt and wind turn inside the clip.
- Surfers within about 1.5 times her radius play `Surfer_Flamenco` before the fire gets them. Start them at different points of the loop.
- Her wind uses `M_Super_Water` with a fire texture. Scroll U.
- `SauceDancer` sits at (−0.56, 1.835, 0.78), clamped to the right exhaust. Other places: the left exhaust (0.56, 1.835, 0.78) or the middle of the hood (0, −1.02, 1.25). The roof stays free. Play the dance while a tornado is out.

## Kraken in the game

- `KrakenArm`: the origin is the pool the arm comes out of, and the dog lands 10 m further along −Y. Put the pool 10 m from the crowd it should hit, best beside the road with the dog running across it, so the arm never hides him. `Kraken_WalkTheDog` lasts exactly 2 seconds: out of the ground by frame 7, hit on frame 15, gallop until 36, reeled in by 44, a bow, gone on frame 60.
- The hit covers `Radius` around the point 10 m ahead. For other radii scale evenly by `Radius` ÷ 4.
- `seat_1` to `seat_3` are places on the dog's back. Put surfers there with `Surfer_DogRide` between frame 15 and 36 and throw them off with `Surfer_BassDrop`. The others jump out of his way.
- `KrakenKennel` sits at (0, 1.60, 1.505), turned 180°, on the rear wing. Other places: rear bumper (0, 2.36, 0.47), turned 180°, or front bumper (0, −2.10, 0.60), both with `KrakenKennel_HitchArms`, or the middle of the hood (0, −1.07, 1.045), the right rear fender (−1.04, 1.06, 1.31) or the left one (1.04, 1.06, 1.31), all three turned 180°. It needs one of them next to Pinball or Fire tornado. Play `Throw` with every volley, `Read` otherwise.
- With giant mode, 1.25 times the size still looks right.

## Dance floor in the game

![The bass drops](renders/dance-floor-drop.jpg)
![The crowd's headspin](renders/dance-floor-crowd.jpg)

| Frame of `Bass_Drop` | The fish | The armadillo, `Star_Party` | The crowd, `Surfer_Copycat` |
|---|---|---|---|
| 1 to 15 | Falls | Hangs beside him, winds everybody up | Flat on their bellies, looking up |
| **16** | **Hits, the record shoots out of the ground** | Points down, his light goes on | Thrown up |
| 21 to 46 | One tired bounce, then he flops | Dances | Flop with him |
| 47 to 77 | On his lips, headspin | Jumps onto the tail and spins the other way | Headspin |
| 78 to 90 | Drills himself into the ground, the record closes | Stands on nothing, looks down, floats back | Topple over |

- Every 3 seconds `MegaBass` falls on the thickest crowd with `Bass_Drop`. Frame 16 is the hit and the loudest beat of the music. Scale him by `Reach` ÷ 17. His record then has a radius of 6.55 times the scale.
- **`DiscoStar` goes 11.5 m times the scale above `MegaBass`, along the fish's own up axis if he is tilted, with the same scale, turn and start frame.** Only then does he land on the tail. His place beside the fish is inside the clip. For the next spot, move his root there during the first 14 frames, before he points down.
- Tilt the fish with the ground, but by 10° at most: he should stand on his lips, not lean. The record goes 1.1 m times the scale into the ground, so small bumps are covered.
- `Bass_Drop` ends 1 m under the ground. Hide him until the next drop. `Bass_Headspin` and `Bass_Worm` are only for holding him in one move for longer.
- Everyone within `Reach` who is not beaten plays `Surfer_Copycat` from `surfer-dance`, tower breakers `Breaker_Copycat` from `breaker-dance`, all turned the same way as the fish and started on the same frame as `Bass_Drop`. It loops into the next drop. Who comes in late joins at the current frame. Nobody should stand on the record. Those near the hit fly off with `Surfer_BassDrop`.
- `DanceTile_1` to `_5`: lay them out like a chessboard, 2.75 m apart, up to `Reach` around the car, tilted with the ground. Every second field stays free, so road and grass remain visible. Leave out the tiles under the record.
- **The wave of light:** on every second beat, that is every 22.5 frames from frame 16, a ring runs outwards from the record at about 28 m/s. Where it passes, stand `DanceShaft_<same colour>` on the tile and stretch Z to 1.8 at the peak, then back to nothing. Higher ones hide the crowd. Leave out the ones closer than 13 m to the camera.
- **For an extra big drop** now and then there is `Star_BuildUp`, 90 frames, once, in place of the last `Star_Party` before it. He flies up over the spot, grows, spins faster and faster, and his light closes three times until one bright column shows where the fish will land. It ends on frame 1 of `Star_Party`, so start that and `Bass_Drop` right after it. The hit is frame 16 again. Make both 1.6 times as big for it, and let the wave of light run on over the whole map: beyond the tiles, `DanceShaft` can stand on the ground without one.
- `DiscoStar_Beams` and the shafts are the first to go if a slow computer has trouble with see-through surfaces. They also need the same calm option as the lightning link. The show works without them.
- **Weak spots:** a beam that points at the camera colours whatever is behind it for a moment. Car hunters, kite surfers, small surfers and crowd carriers have no headspin yet. The evolved disco ball also shows a giant armadillo in the sky, so he is the part that repeats. The fish, the record and the upside-down crowd are only here. `DJBooth` is unchanged.
- `DJBooth` sits at (−0.80, 0.13, 2.00), turned 180°, on the right edge of the roof with `DJBooth_RoofArms`. Other places: the middle of the hood (0, −1.02, 1.045), turned 180°, without the arms, or the left edge of the roof (0.80, 0.13, 2.00), not turned, with the arms. On frame 11 of `Drop` the paw hits the button.

## Ghost army in the game

- Six `GhostPram` follow the car's old track in a column, half a second apart. Each has another blankie: show `Blankie_1` to `_6` and hide the other five. Turn the wheels faster than in the clip if the car is faster than 6 m/s.
- Put a baby of the player's own towers on the bone `seat`, 7.3 times its size on the roof, with `Baby_Suck`. Its LOD1 is enough, most of it is under the blankie. Hide it on frame 5 of `Ghost_Vanish`.
- `Ghost_BooHoo` lasts exactly 0.6 seconds and loops. The pacifier leaves on frame 5: start `Pacifier_Shot` there. BOO is on frame 6, HOO from 10 to 15. Let the six start one after the other, 3 frames apart, or it is only noise.
- `BooHoo` stands on the ground under a ghost, faces the camera and shows who is crying. One or two at a time are enough. The ring has a radius of 16 m, scale it by `Radius` ÷ 16.
- Surfers near a ghost play `Surfer_Spooked` or `Surfer_Aww` from `last-weapons/surfer-last`.
- `NightShift` sits at (0, 0.30, 2.18), turned 180°, in the middle of the roof. Other places, all turned 180° unless noted: the hood (0, −1.10, 1.045), the rear wing (0, 1.76, 1.505), the rear bumper (0, 2.46, 0.50), the front bumper (0, −2.40, 0.60), the running boards (∓1.62, 0, 0.42), turned ∓90°, and the rear fenders (±1.16, 1.46, 1.34). `Rock` plays while nobody is near, `Panic` has the same beat as `Ghost_BooHoo`.

## Storm grid in the game

- The dot jumps to the thickest crowd. Put `StormCat` with its origin on the dot and −Y in the direction of her jump: `Storm_Pounce` starts 13 m behind it, leaves the ground on frame 18, and both paws hit the dot on frame 27. Then she looks for it. For longer ways play `Storm_Chase` and move the root, about 9 m per loop.
- Links: put `Wool` pieces end to end from tower to tower, from the car to the nearest two, and from the ball to one. They point along −Y. Stretch Y a little so that a whole number fits, and give neighbours a different start frame and turn about Y.
- `Laser_Line` runs from the pointer on the car to the dot. Stretch Y to the distance.
- Surfers in the wool play `Surfer_Zapped` with the X-ray bodies from `last-weapons/surfer-last`. The crackling needs the same calm option as the lightning link.
- `LaserCat` sits at (0, 0.30, 2.18) in the middle of the roof and looks ahead, so you see her tail and her bottom getting ready. Other places, never turned: the hood (0, −1.15, 1.045), the edge of the rear wing (0, 1.98, 1.53), the rear bumper (0, 2.50, 0.50), the front bumper (0, −2.45, 0.60), the running boards (±1.62, 0, 0.42) and the rear fenders (±1.16, 1.46, 1.34). The roof is taken when the beach ball or the boomerang is on board. Play `Zap` while the storm is out.

## What happens to the surfers

`surfer-super.blend` and `.glb` have eight clips on the surfer's own skeleton. That skeleton is identical in `surfers/animated` and `surfers/crowd` (checked: 0.000 m difference in every joint), so all six looks can play them. Hide the board.

| Clip | For | Root |
|---|---|---|
| `Surfer_Stuffed`, 16 frames, with `Extra_BeachBall` | Pinball. Use this instead of `BallKid`, which only exists as the blond surfer | On the ground |
| `Surfer_StadiumWave`, 24 | Tsunami, on the crest. Use this instead of `WaveKid`. Keep the board, laid flat under the feet | On the ground |
| `Surfer_SwingRide`, 24 | Sharknado seats | Middle of the body |
| `Surfer_Shampoo`, 24, with `Extra_Shampoo` | Nuclear ducks | Middle of the body |
| `Surfer_Flamenco`, 24 | Fire tornado | On the ground |
| `Surfer_DogRide`, 14 | Kraken, on the dog's back | Where he sits |
| `Surfer_Worm`, 24 | Dance floor. Lies on his belly, head towards −Y | On the ground |
| `Surfer_BassDrop`, 24 | Thrown up by the drop and still posing | Middle of the body |

`surfer-dance.blend` has two more for Dance floor on the same skeleton, both on the ground and both loops: `Surfer_Copycat`, 90, the whole show in step with `Bass_Drop`, and `Surfer_Headspin`, 12, the spin alone. `breaker-dance.blend` has the same two for the tower breaker, `Breaker_Copycat` and `Breaker_Headspin`. `Surfer_Worm` stays for the flop alone.

`Extra_BeachBall` (1,038 triangles, 120 light) and `Extra_Shampoo` (1,540, 320 light) are skinned to the same skeleton. Add them as a second mesh that follows the surfer's pose. Raise the foam by 5 to 10 cm for the looks with tall hair or hats. The tower breaker, car hunter, kite surfer, small surfers and crowd carrier have other skeletons and need clips of their own.

## Fit on the car

![Pinball machine with the other weapons](renders/pinball-on-the-buggy.png)
![Flippers with the other weapons](renders/tsunami-on-the-buggy.png)
![Shark in the washing machine with the other weapons](renders/sharknado-on-the-buggy.png)

`mount.py check` tests every frame against the parts of the first ten weapons, the driver and every mortar direction in 30° steps. At its first place no part touches anything, except `LaserCat` with the parts of the beach ball and the boomerang. `pairs.py` does the same for the parts of any two of the first six, and `sets.py` tries every possible set of six weapons with all parts, places and clips: all 655,825 sets fit. Not tested there: the super weapons together with the last four weapons. On the hood, the parts of Ghost army and Storm grid lean against the roll cage.

## Materials

`M_Super_Paint`, `M_Super_Glow` and `M_Super_Glass` share one 4096 colour map and one 4096 roughness/metal map in all files, so load them once. `M_Super_Water` has a 2048 water map of its own, or a 1024 fire map in the fire tornado. Kraken and Dance floor share a second pair of maps in the same way (`M_Super2_Paint`, `M_Super2_Glow`), which also holds the paint of their parents. Dance floor's record (`M_Super_Show`) and its light (`M_Super_Beam`) share one map of 1024. The light uses its alpha, shows both sides and looks best added to the picture, without writing depth. Ghost army and Storm grid share a third pair (`M_Super3_Paint`, `M_Super3_Glow`). `M_Flo` is Belly Flo's own paint at 2048. `M_Surfer` is the surfers' own material. Dust, swooshes, stars, spray and foam lines on the ground are staging and not in the files.

## Checks and rebuild

`verify.py` imports each GLB again and compares triangles, materials, weights and every clip with the .blend. All passed. `strip.py` shows a clip as a row of pictures, `film.py` as a film. The clips of the first eight and the main clips of the last two were looked at that way. **Unreal is not tested yet** and there are no collision shapes.

Run from this folder. The paint script needs Pillow and NumPy.

```sh
python source/paint.py                    # paint2.py for Kraken and Dance floor, paint_show.py for Dance floor's record and light, paint3.py for Ghost army and Storm grid
./source/run.sh package.py pinball        # or another name. Writes the .blend and three .glb files
./source/run.sh verify.py none pinball
./source/run.sh film.py pinball           # films into work/film
./source/run.sh mount.py check pinball
./source/run.sh shot.py pinball-all 100 40 renders
./source/run.sh icon.py pinball && python source/finish_icon.py pinball
./source/run.sh surfers_super.py          # surfer-super
./source/run.sh surfers_dance.py          # surfer-dance, and with "breaker" behind it breaker-dance
./source/run.sh batch.py "package.py pinball" "verify.py none pinball"   # several in one go
```

Building needs `surfers/surfer.glb`, `whale-drop/whale.blend` and `more-weapons/`, and pictures need `surfers/crowd/surfer-crowd.blend`. `look.py` makes small check pictures. Render one thing at a time: two at once can run out of graphics memory on 16 GB.
