# What the hard moment of a round costs, map by map

**Counted and built by an agent in the cloud on 24 and 25 December 2026, on `next` with the maps' finished looks. The counts are from 407a335d with every tower as one mesh (PR 241's meshes) and PR 291's fix, the times from c1f4ba8f before that. Nothing here ran on the PC, and nothing here is decided.**

The goal is 144 pictures a second in the slowest moments, on every map. This page says what the slowest moment of a round holds on each of the eight maps, which of the five new maps is the heaviest and why, what two small cheaper ways did, and three things that were found on the way. The scene it counts is the late round of [the speed check](speed-check.md#the-late-rounds): the last wave with 600 surfers, about 200 of them around the car, 35 towers, six merged weapons, the last boss and the map's big event, with the car driving through it.

**The short version.** With every tower drawn as one mesh, the hard moment of a round is 360 to 590 draw orders and 370 to 910 parts drawn. With the towers drawn piece by piece it was 1,100 to 1,400 and 1,500 to 2,100, on the same content. The 35 towers went from 1,200 parts to 60. What is left differs by map: the corn field is the heaviest by far, because of its corn, and the coast is second. The surfers are most of the triangles. The cloud has no graphics card, so these are counts and the game's own thinking time. What a picture costs has to be measured on the PC.

## Which map is the heaviest

The highest of five counts. "Heavy" is the heavy places of the drive (what only one sample in twenty goes over), "middle" is the average of the drive. Parts, groups, instances and bodies are from the heavy places.

| Late round | Draw orders, heavy | Draw orders, middle | Parts drawn | Groups | Instances | Bodies | Triangles, middle | Instances sent per picture |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Corn field | 585 | 437 | 908 | 746 | 29,989 | 40 | 3.5 million | 2,482 |
| Coast | 513 | 324 | 519 | 344 | 8,229 | 4 | 2.1 million | 2,130 |
| Cruise ship | 453 | 263 | 476 | 264 | 5,608 | 45 | 4.7 million | 3,168 |
| Redwater | 437 | 303 | 541 | 344 | 5,184 | 46 | 2.7 million | 2,529 |
| Dam | 437 | 320 | 804 | 493 | 13,398 | 143 | 7.1 million | 2,999 |
| Airport | 407 | 274 | 422 | 300 | 7,226 | 0 | 2.0 million | 2,350 |
| Ski valley | 384 | 306 | 416 | 305 | 6,154 | 0 | 3.0 million | 2,684 |
| Moon | 358 | 272 | 368 | 256 | 4,464 | 0 | 3.2 million | 2,809 |

- **The corn field is the heaviest of all eight,** in its heavy places and in the middle of the drive: 437 draw orders on average where the others have 260 to 325. The corn is why. It is 471 parts with 20,945 instances and 146 draw orders, and it's in every picture. Without it the corn field would be level with Redwater and the dam. The corn's drawing is PR 266's work.
- **The coast is second,** and the heaviest of the old maps. Its scenery in groups takes 68 draw orders, more than on any other map.
- **The cruise ship is the heaviest of the other new maps in its heavy places** (453), and the lightest of all in the middle of the drive (263). More of its towers are in view at once on the open deck: the towers themselves are 106 parts there, where the other maps have 58 to 81. It also has the surfers with the most triangles of the new maps, 3.1 million on average, and 45 bodies.
- **The airport, the ski valley and the moon are the lightest,** 358 to 407 in their heavy places. The moon has no plants, no sea and nothing loose.
- **The dam has the most parts after the corn field** (281 pieces of scenery in groups and 174 single ones), the most bodies (143) and the heaviest surfers, 4.1 million triangles on average.
- **Redwater goes two ways.** Two of the five counts had about 55 more parts and three times the triangles in the heavy places than the other three. The limits are made from the heavier ones.

### What the parts belong to

Averages over the drive, from the same five counts. "Towers, joined" are the towers' meshes and moving pieces, which the round owns. "Towers themselves" is what each tower's own actor still draws.

| Draw orders by | Coast | Redwater | Dam | Ship | Corn | Airport | Ski | Moon |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| The car | 72 | 72 | 71 | 71 | 71 | 72 | 71 | 70 |
| Surfers | 57 | 65 | 74 | 61 | 66 | 58 | 67 | 66 |
| Weapons | 50 | 55 | 51 | 49 | 47 | 44 | 47 | 53 |
| Scenery in groups | 68 | 24 | 37 | 13 | 16 | 30 | 10 | 0 |
| The map's own tricks (corn, loungers) | 0 | 0 | 0 | 2 | 146 | 2 | 3 | 0 |
| Towers, joined | 29 | 29 | 27 | 31 | 28 | 28 | 31 | 32 |
| Towers themselves | 30 | 24 | 23 | 35 | 24 | 26 | 24 | 23 |
| Water tank | 16 | 14 | 12 | 15 | 13 | 13 | 20 | 23 |
| Effects | 11 | 11 | 11 | 11 | 11 | 12 | 12 | 11 |
| Everything else | 9 | 11 | 8 | 6 | 4 | 4 | 4 | 4 |

| Parts drawn by | Coast | Redwater | Dam | Ship | Corn | Airport | Ski | Moon |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Scenery | 181 | 157 | 455 | 111 | 110 | 109 | 101 | 54 |
| The map's own tricks | 0 | 0 | 0 | 3 | 471 | 3 | 3 | 1 |
| Towers themselves | 81 | 73 | 78 | 106 | 71 | 72 | 58 | 61 |
| Towers, joined | 60 | 60 | 60 | 61 | 60 | 59 | 60 | 61 |
| Surfers | 58 | 67 | 73 | 63 | 69 | 61 | 69 | 71 |
| Weapons | 34 | 38 | 34 | 34 | 33 | 31 | 33 | 36 |
| Water tank | 34 | 34 | 34 | 34 | 34 | 34 | 34 | 34 |
| The car | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 11 |
| Effects | 9 | 9 | 8 | 9 | 9 | 9 | 9 | 9 |

What stands out, and whose work it is:

- **The 35 towers were the biggest thing in the hard moment by far, and PR 241 took it away.** Drawn piece by piece they were 1,200 of the 1,500 to 2,100 parts drawn on every map and 370 to 480 draw orders: 1,225 groups with 1,226 instances, so every piece by itself. That was counted on c1f4ba8f, without the joined meshes. With every tower as one mesh they are 60 parts and about 30 draw orders, on the same content. What each tower's own actor draws stayed the same, 58 to 106 parts.
- **The car is the biggest single owner of draw orders now, 72,** because the cloud's content doesn't have the pieces with one paint. On the PC, with PR 242's pieces, it's about 10, and the water tank 1. So the PC should count about 75 draw orders fewer in every late round.
- **The surfers are half to two thirds of the triangles,** 1.1 million on the coast and 4.1 million on the dam on average, with the same 600 alive. The dam's and the ship's last waves are made of heavier kinds.
- **Nothing ticks more on a new map.** 12 to 15 actors and 5 to 7 parts tick in a late round, 14 and 10 on the coast. No late round has more than one light, and none stopped and waited for a file.
- **Triangles say little in a late round.** The same code gave the coast 2.8 to 4.9 million in its heavy places, and Redwater 2.5 to 7.9 million.

### The plain map scenes and Short Cut, with the corn showing

On `perf-all` alone the corn was invisible, so its earlier counts were made without it. Counted again here, on c1f4ba8f with the towers still drawn piece by piece. The plain scenes of the maps hold towers too, so they count fewer parts and draw orders with the joined meshes, and their limits are looser than they need to be:

| Scene | Draw orders | For shadows | Parts drawn | Groups | Instances | Things that tick | Triangles | Pictures in view |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `map_coast` | 584 | 500 | 628 | 539 | 5,954 | 19 | 1,935,000 | 517 MB |
| `map_redwater` | 511 | 457 | 648 | 529 | 2,232 | 18 | 1,483,000 | 550 MB |
| `map_dam` | 541 | 504 | 867 | 639 | 9,782 | 19 | 1,458,000 | 334 MB |
| `map_ship` | 628 | 589 | 554 | 456 | 1,753 | 20 | 1,644,000 | 510 MB |
| `map_corn` | 720 | 486 | 1,087 | 997 | 27,327 | 18 | 1,517,000 | 522 MB |
| `map_airport` | 489 | 448 | 609 | 556 | 5,051 | 18 | 1,479,000 | 495 MB |
| `map_ski` | 489 | 472 | 521 | 470 | 3,393 | 17 | 1,497,000 | 515 MB |
| `map_moon` | 464 | 432 | 547 | 497 | 1,647 | 17 | 1,459,000 | 513 MB |
| `race_shortcut`, heavy places | 280 | 111 | 665 | 453 | 15,198 | 32 | 506,000 | 135 MB |

- **In the corn field's plain scene the corn is 527 parts with 20,929 instances and 190 draw orders,** half of all parts drawn there and a quarter of the draw orders. The three old maps' scenes count the same as before, within their limits.
- **Short Cut's corn is 335 parts with 13,072 instances and 87 draw orders,** of the race's 665 parts and 280 draw orders. It has more parts than any other race (195 to 461) and 2.5 to 11 times their instances. Short Cut and four other races had no limits before, because their levels weren't in the cloud's content. They have them now.
- The ship's plain scene has the most draw orders after the corn, 628, of which 419 are tower pools.

## What the game's own thinking takes

Timed on c1f4ba8f, with the towers still drawn piece by piece, and not timed again since. Without drawing, on the cloud's four slow cores, at whatever frame rate it reaches. This is the game's own code in a picture: surfers, towers, weapons and the map's tricks, and the lists it makes for drawing. It is not the drawing thread and not the graphics card. The better of two runs:

| Late round | A picture | The slowest 1% | Surfers | Towers | Weapons and shots | The map's own tricks |
|---|---:|---:|---:|---:|---:|---:|
| Coast | 3.3 ms | 5.6 ms | 0.33 | 0.33 | 0.64 | 0.00 |
| Redwater | 3.0 ms | 6.5 ms | 0.53 | 0.33 | 0.68 | 0.00 |
| Dam | 3.9 ms | 7.2 ms | 1.00 | 0.39 | 0.88 | 0.01 |
| Cruise ship | 4.5 ms | 7.4 ms | 1.12 | 0.50 | 1.05 | 0.06 |
| Corn field | 3.3 ms | 6.5 ms | 0.71 | 0.31 | 0.71 | 0.06 |
| Airport | 2.6 ms | 4.1 ms | 0.37 | 0.30 | 0.61 | 0.04 |
| Ski valley | 3.0 ms | 6.3 ms | 0.70 | 0.31 | 0.68 | 0.06 |
| Moon | 3.6 ms | 6.4 ms | 0.94 | 0.35 | 0.83 | 0.01 |

The columns after the second are the game's own measure of each part, in ms. They don't add up to the picture, because Unreal's own share isn't in them.

- **The cruise ship thinks the longest,** 4.5 ms, and the reason isn't the ship itself: its surfers, towers and weapons each take more than on any other map. A guess at why: its last wave is six kinds of surfers at the lowest health of all maps (38 times their own, where the coast has 106), so more of them die and come back.
- **A map's own tricks are 0.04 to 0.06 ms,** one to two hundredths of the picture: the ship's lean with its loungers and ice cube, the harvest, flight 9, the snowman. In the slowest pictures the airport's reach 0.18 ms and the others 0.08. Nothing there stands out, and nothing there was worth making cheaper.
- **Two runs of the same code differed by up to a third,** so small differences between maps mean nothing here.
- 144 pictures a second leave 6.9 ms for everything. The PC's processor is faster than the cloud's, but its game thread also has to hand the picture over, so this says only that the game's thinking is no map's problem.

## Two small cheaper ways

Both were found while `after` and `perf-all` were joined. Both are switches on the F1 pages **Map speed** and **What costs speed**, and `-SpeedCompare=MapSpeed` compares each with the game without it.

| Switch | Starts | On the command line |
|---|---|---|
| `ShipThingsRest` | Off, until somebody has looked at it on a real screen | `-SpeedOff=ShipThingsRest=1` switches it on |
| `TableNumbersOnce` | On | `-SpeedOff=TableNumbersOnce` reads every number from the table again, as before |

**Neither changes a frame rate you could measure.** They are here because they were asked for, they work, and they cost nothing. The numbers below say how little they are.

### The cruise ship's loungers and beach balls rest until you could see them move

About 75 of them slide over the deck when the ship leans, which is 225 pieces, and they went to the graphics card in every picture while one of them moved, also the ones at the far end of the ship.

Now a lounger is drawn where it was until one of its kind, on the screen or within a wide rim around it, is off by more than half a dot. Then all of its kind are drawn where they really are. Where a thing really is stays exact and is worked out in every picture as before, so sliding, bouncing off the rail and the car knocking it away are unchanged. Nothing on the screen is ever further from its real place than half a dot, and what is outside the rim is put right before it comes in, so nothing jumps when you come near or turn round. `ShipRest.h` has the rule.

**What it does: little.** In the late round, with the big event leaning the ship by 12 degrees the whole time and the car driving among the loungers, 94 of 100 pictures still sent them (93 to 95 in six counts at 60 pictures a second). The reason is in how a kind of shape is sent: as a whole, whenever one piece of it moved. One lounger sliding fast near the car sends all 225 pieces.

- It helps when what moves is far away or trembles against the rail, and at higher frame rates, where a thing moves less between two pictures.
- **Letting the far ones truly rest would need a pool to send only the instances that changed.** That was measured afterwards and isn't worth building: see [below](#sending-only-what-changed-measured-and-not-worth-building).
- **Everything the ship does by itself is small.** The lean, the loose things, the ice cube and the car's slide together take 0.06 ms of the game's 4.5 ms in the ship's late round, and 0.08 ms in its slowest pictures. Sending the loungers is a part of that.
- **That's why it starts switched off.** The cloud counted it and saw no picture of it, and a change to what you see shouldn't go in unseen for a win this small.

### The shrines, Gnorman and the leaning ship read their numbers once

`Num("CastleSeconds")` made a name out of the text, looked the table up by another name, looked the row up, looked the column up and turned the cell's text into a number, every time. Abandon Ship's leaning ship did the first step for every racer in every picture.

Now the first call does that, and later ones find the answer by where the text stands in the program. A number is read again when the tables are: when a round starts, and when the F1 menu switches between the old and the new numbers. What the F1 menu made of a number counts at once, as before. `KeptNumbers.h` has it.

**What it does: also little.** A late round asks for 17 to 18 such numbers per picture, not hundreds. Gnorman only asks for a boss, not for every surfer, because the check for a boss comes first in that line. Reading a number from the table's text takes well under a thousandth of a millisecond, so this saves a few thousandths of a millisecond per picture, far less than two runs of the same code differ by. It wasn't timed for that reason. The count of numbers asked is on the F1 page.

## How it's hooked in

New files that build by themselves: `SpeedLate.h` and `.cpp` (the late rounds), `ShipRest.h` and `.cpp`, `KeptNumbers.h` and `.cpp`, `MapSpeedPage.cpp` (the F1 page). The speed check's own files learned the late rounds: `SpeedCount.cpp`, `SpeedCountPage.cpp` and `Game/Tools/speed_check.py`.

[map-speed/hooks.patch](map-speed/hooks.patch) connects the two cheaper ways, in files others work on. **It's in `next` since 656f5f2,** so nobody needs to apply it again. The table says what it changed.

| File | What the patch changes |
|---|---|
| `ShipTrick.cpp` | A lounger remembers where it's drawn. `Draw` asks `FShipRest` whether its kind follows in this picture, and draws from that place. 12 lines |
| `Finds.h`, `Finds.cpp` | `AFinds::Num` also takes a text written in the code, and reads the table's number once. No call changes: `Num("...")` picks it by itself |
| `RaceLean.h`, `RaceLean.cpp` | The same for `ARaceLean::Num`, which keeps the name |
| `GameData.cpp` | Says when the tables were read again, in `Reload` and `UseOldNumbers`. 2 lines |
| `how-to-run.md` | The late rounds in the row "Speed test (counting)", and a row for "Map speed" |

## Three things found on the way

### Sending only what changed: measured, and not worth building

A pool of instances is sent whole whenever one of its pieces changed. The idea was to send only the pieces that did, in `InstancePool.cpp`, for the towers' pieces, the ship's loungers and the crowd at once. Before building it, a counter in `End()` compared every instance that was sent with what the same place in the pool held one picture earlier: its place, where it was before, and its own numbers.

| Late round | Coast | Redwater | Dam | Ship | Corn | Airport | Ski | Moon |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Instances sent that hadn't changed | 1.0% | 1.3% | 1.3% | 3.2% | 2.2% | 2.6% | 1.0% | 1.2% |

**So there is 1 to 3 in 100 to save, and the idea is dropped.** Why it's so little:

- **About half of what's sent are the effects** (47 to 59 in 100), and the light tubes alone are 17 to 31. A third to nearly half are the surfers, and 5 to 7 the weapons. All of these move in every picture, or their pool is filled in a new order.
- **A pool that rests as a whole is already skipped.** That's what a joined tower is, and the towers are 1 to 2 in 100 of what's sent.
- **The pools with pieces that rest are few and small.** The ship's loungers and ice cube are 10 in 100 of what the ship's round sends, and a fifth of them hadn't changed. The airport's own things are 12, with an eighth unchanged.

Counted on `next` at 3a0e020 with the towers' joined meshes, one count of 30 seconds per map. The counter isn't in the repo.

### Why `merged_crowd` sends more than its limit: the tornado jets

`merged_crowd` sends 913 to 930 instances per picture, its limit is 838, and it was 748 when the limit was made. The reason is commit 1659714, "Merged tornadoes without a model are thin jets, not clouds that hide the screen": a tornado without a model is 5 jets of 4 light tubes and a spot now. That's about 200 instances more per picture in this scene. They are all in one pool, so it's one draw order and no more parts, and they spin, so they can't rest.

How that was found, all on the same content and seed:

- The 748 was counted on `perf-all` at 8aa7c7cf. The same count gives 923 on `perf-all` at 259c5cc3 and 921 on `next`, so it came in between.
- A counter per pool showed one pool that grew: the effects' light tubes, from 22,482 to 84,811 instances over the run, while the old tornado's shape fell from 3,673 to 481.
- On `next` with the rule `ViewTwisters` at 0 in `data/rules.csv`, which is the cloud from before, the scene sends 723, and the effects hold 493 instances instead of 686. With the hit beams off instead it sends 942: they aren't it.

**What the jets cost in the hard moment,** counted the same way in two late rounds, with `ViewTwisters` at 1 and at 0:

| Late round | Instances sent per picture, jets | Clouds | The effects' instances, jets | Clouds | Draw orders, jets | Clouds |
|---|---:|---:|---:|---:|---:|---:|
| Coast | 1,881 to 2,130 | 1,521 and 1,635 | 1,240 to 1,335 | 832 and 875 | 295 to 324 | 308 and 328 |
| Moon | 2,697 to 2,809 | 2,180 and 2,242 | 1,428 to 1,497 | 1,026 and 1,044 | 266 to 272 | 263 and 268 |

So the jets are about a fifth of everything a late round sends, 420 to 520 instances per picture, and no draw order more. In the game's own thinking, timed on the moon on the cloud's slow cores without drawing, the weapons' drawing takes 0.89 and 1.05 ms per picture with the jets and 0.70 and 0.72 ms with the clouds, and 1.8 to 1.9 ms against 1.1 to 1.3 ms in the slowest pictures. What the graphics card makes of 400 thin tubes against a few big clouds can only be measured on the PC, and it may well favour the jets: the clouds cover much more of the screen.

**The limit wasn't raised,** because the owner is choosing between the jets and the clouds on film. With the jets it goes up with `count --accept`, with the clouds it fits again. Until then `Game/Tests/speed-limits.json` has the reason under "known", and `count` prints it next to the count that's over.

### A count without pictures kept its first camera cut

Since 684d3f38 `FViewCull` lets everything be drawn in the frame of a camera cut, and it reads Unreal's `bGameCameraCutThisFrame` for that. Unreal only takes that flag back when it draws a picture. A game started with `-nullrhi` never draws one, so the first cut of a run lasted until its end: a counter saw a cut in 600 of 600 looks. Every count without pictures came out about twice too heavy. The coast's late round counted 575 draw orders where it has about 300.

`CutWithoutPicture.cpp` (PR 291) takes the cut back at the end of the frame in a game that can't draw. With it a late round has a cut in 3 frames at its start, when the car is put in its place, and in none of the next 1,500. A game with a picture isn't touched, and wasn't affected as far as the code says: that was read, not seen.

## What was tried and what wasn't

Tried, all in the cloud on Linux without a graphics card:

- The game builds with the new files, with and without the patch.
- Sixteen counts of the eight late rounds: five on `together`, six on `next` with the towers drawn piece by piece, and five on `next` at 407a335d with the joined meshes, which the tables and the limits are from. Every one played its wave with 35 towers, the right boss and the event, and held 137 to 211 surfers around the car on average. Each of the last five stays within limits made from the other four.
- Both switches, on and off. With the loungers' switch off, every picture sends them. With it on, 93 to 95 in 100 do.
- **A round plays the same with each switch on and off.** `-ProofTest=play -ProofSwitch=TableNumbersOnce` on the coast and `-ProofSwitch=ShipThingsRest` on the ship played 40 seconds four times each: the same kills, the same XP and the same damage to the last digit.
- The new code was searched for names that hide other names, which is what stops Visual Studio.

Not tried:

- **Nothing ran on Windows or on a graphics card.** No picture of the loungers was looked at. That they don't jump follows from the rule and wasn't seen.
- **Real frame times of a late round.** `-SpeedTest=late_ship` and the other seven run on the PC like any speed scene, and the F1 page "Speed test" starts them.
- **The counts with the PC's content.** The cloud's has the old car and water tank, so the late rounds' limits are about 75 draw orders looser than the PC needs. `count --only late --tighten` on the PC lowers them once. The towers' joined meshes are the same as the PC's: the cloud made them with the same `build_tower_skins.py`.
- **The plain scenes of the maps and the game's own thinking weren't counted and timed again** with the joined towers.
