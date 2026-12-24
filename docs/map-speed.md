# What the hard moment of a round costs, map by map

**Counted and built by an agent in the cloud on 24 December 2026, on `next` (c1f4ba8f) with the maps' finished looks. Nothing here ran on the PC, and nothing here is decided.**

The goal is 144 pictures a second in the slowest moments, on every map. This page says what the slowest moment of a round holds on each of the eight maps, which of the five new maps is the heaviest and why, and what two small cheaper ways did. The scene it counts is the late round of [the speed check](speed-check.md#the-late-rounds): the last wave with 600 surfers, about 200 of them around the car, 35 towers, six merged weapons, the last boss and the map's big event, with the car driving through it.

**The short version.** In the hard moment the map hardly matters. On every map 1,200 of the 1,500 to 2,100 parts that are drawn belong to the 35 towers, and the surfers are most of the triangles. The five new maps are no heavier than the three old ones, with one exception: the corn field draws 470 more parts and 21,000 more instances than any other map, all of them corn. The cloud has no graphics card, so these are counts and the game's own thinking time. What a picture costs has to be measured on the PC.

## Which map is the heaviest

The highest of five counts, in the heavy places of the drive (what only one sample in twenty goes over), and the middle of the drive beside it:

| Late round | Draw orders, heavy | Draw orders, middle | Parts drawn | Groups | Instances | Bodies | Triangles, middle |
|---|---:|---:|---:|---:|---:|---:|---:|
| Coast | 1,415 | 551 | 1,664 | 1,485 | 9,359 | 4 | 1.8 million |
| Dam | 1,382 | 539 | 1,947 | 1,635 | 14,483 | 143 | 4.0 million |
| Cruise ship | 1,368 | 662 | 1,638 | 1,429 | 6,900 | 45 | 4.0 million |
| Corn field | 1,348 | 874 | 2,082 | 1,927 | 32,218 | 40 | 2.2 million |
| Airport | 1,280 | 614 | 1,594 | 1,460 | 8,041 | 0 | 2.0 million |
| Ski valley | 1,207 | 557 | 1,588 | 1,469 | 7,379 | 0 | 2.5 million |
| Redwater | 1,192 | 631 | 1,688 | 1,503 | 6,186 | 46 | 2.4 million |
| Moon | 1,084 | 751 | 1,534 | 1,423 | 5,374 | 0 | 3.1 million |

- **The corn field is the heaviest of the new maps,** and in the middle of the drive the heaviest of all eight: 874 draw orders where the others have 540 to 750. The corn is why. It is 471 parts with 20,945 instances and 145 draw orders, and it's in every picture. Without it the corn field would sit between the airport and the ski valley. The corn's drawing is PR 266's work.
- **The cruise ship is second.** In its heavy places it's level with the coast and the dam. Its towers come to more draw orders than on any other map (476 in the pools and 40 on the towers themselves, where the others have 370 to 440 and 23 to 28), because more of them are in view at once on the open deck. It also has the surfers with the most triangles of the new maps, 2.9 million on average, and 45 bodies.
- **The airport and the ski valley are in the middle,** and close to Redwater.
- **The moon is the lightest in its heavy places** (1,084), but steady: the middle of its drive is the second highest, because its towers stay in view. It has no plants, no sea and nothing loose.
- **Against the old maps:** the coast and the dam are still the heaviest in their heavy places. The dam has the most parts after the corn field (281 pieces of scenery in groups and 174 single ones), the most bodies (143) and the heaviest surfers.

### What the parts belong to

Averages over the drive, from the same five counts. "Tower pools" are the towers' moving pieces, which the round owns.

| Draw orders by | Coast | Redwater | Dam | Ship | Corn | Airport | Ski | Moon |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Tower pools | 393 | 422 | 371 | 476 | 432 | 433 | 427 | 442 |
| The map's own tricks (corn, loungers) | 0 | 0 | 0 | 2 | 145 | 2 | 3 | 0 |
| The car | 71 | 71 | 71 | 71 | 71 | 71 | 71 | 70 |
| Surfers | 54 | 65 | 72 | 60 | 65 | 59 | 65 | 62 |
| Weapons | 48 | 55 | 50 | 52 | 48 | 46 | 47 | 52 |
| Scenery in groups | 59 | 24 | 32 | 14 | 13 | 27 | 10 | 0 |
| Towers themselves | 28 | 26 | 24 | 40 | 25 | 27 | 23 | 23 |
| Water tank | 15 | 16 | 13 | 19 | 11 | 14 | 19 | 22 |
| Effects | 11 | 11 | 11 | 11 | 11 | 11 | 12 | 11 |

| Parts drawn by | Coast | Redwater | Dam | Ship | Corn | Airport | Ski | Moon |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Tower pools | 1,206 | 1,220 | 1,189 | 1,221 | 1,221 | 1,213 | 1,225 | 1,225 |
| The map's own tricks | 0 | 0 | 0 | 3 | 471 | 3 | 3 | 1 |
| Scenery | 181 | 157 | 455 | 111 | 110 | 109 | 101 | 54 |
| Towers themselves | 81 | 72 | 78 | 106 | 71 | 71 | 58 | 61 |
| Surfers | 56 | 68 | 71 | 62 | 69 | 62 | 69 | 67 |
| Weapons | 33 | 38 | 34 | 35 | 33 | 31 | 32 | 34 |
| Water tank | 34 | 34 | 34 | 34 | 34 | 34 | 34 | 34 |

What stands out, and whose work it is:

- **The towers' pools are 1,200 of the 1,500 to 2,100 parts drawn, on every map.** They are 1,225 groups with 1,226 instances: nearly every group holds one single instance, so the 35 towers are drawn piece by piece and not kind by kind. This is the biggest thing in the hard moment by far, and it's the same on all eight maps. PR 241 is on the towers.
- **The car is 71 draw orders here** because the cloud's content doesn't have the pieces with one paint. On the PC, with PR 242's pieces, it's about 10, and the water tank 1.
- **The surfers are half to two thirds of the triangles,** 0.9 million on the coast and 3.4 million on the dam on average, with the same 600 alive. The dam's and the ship's last waves are made of heavier kinds.
- **Nothing ticks more on a new map.** 12 to 15 actors and 5 to 6 parts tick in a late round, 14 and 10 on the coast. No late round has more than one light, and none stopped and waited for a file.

### The plain map scenes and Short Cut, with the corn showing

On `perf-all` alone the corn was invisible, so its earlier counts were made without it. Counted again here:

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

Without drawing, on the cloud's four slow cores, at whatever frame rate it reaches. This is the game's own code in a picture: surfers, towers, weapons and the map's tricks, and the lists it makes for drawing. It is not the drawing thread and not the graphics card. The better of two runs:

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
- **Letting the far ones truly rest needs a change in `InstancePool.cpp`:** sending only the instances that changed. Unreal can take them one by one or as a range, and it keeps track of each instance by itself. That would help every pool whose pieces mostly stand still, the towers' first. It's the heart of the speed work on the PC, so it isn't touched here.
- **Everything the ship does by itself is small.** The lean, the loose things, the ice cube and the car's slide together take 0.06 ms of the game's 4.5 ms in the ship's late round, and 0.08 ms in its slowest pictures. Sending the loungers is a part of that.
- **That's why it starts switched off.** The cloud counted it and saw no picture of it, and a change to what you see shouldn't go in unseen for a win this small.

### The shrines, Gnorman and the leaning ship read their numbers once

`Num("CastleSeconds")` made a name out of the text, looked the table up by another name, looked the row up, looked the column up and turned the cell's text into a number, every time. Abandon Ship's leaning ship did the first step for every racer in every picture.

Now the first call does that, and later ones find the answer by where the text stands in the program. A number is read again when the tables are: when a round starts, and when the F1 menu switches between the old and the new numbers. What the F1 menu made of a number counts at once, as before. `KeptNumbers.h` has it.

**What it does: also little.** A late round asks for 17 to 18 such numbers per picture, not hundreds. Gnorman only asks for a boss, not for every surfer, because the check for a boss comes first in that line. Reading a number from the table's text takes well under a thousandth of a millisecond, so this saves a few thousandths of a millisecond per picture, far less than two runs of the same code differ by. It wasn't timed for that reason. The count of numbers asked is on the F1 page.

## How it's hooked in

New files that build by themselves: `SpeedLate.h` and `.cpp` (the late rounds), `ShipRest.h` and `.cpp`, `KeptNumbers.h` and `.cpp`, `MapSpeedPage.cpp` (the F1 page). The speed check's own files learned the late rounds: `SpeedCount.cpp`, `SpeedCountPage.cpp` and `Game/Tools/speed_check.py`.

[map-speed/hooks.patch](map-speed/hooks.patch) connects the two cheaper ways, in files others work on. Apply it as [cloud-guide.md](cloud-guide.md) says. Without it the game builds and plays as before, and the two switches do nothing.

| File | What the patch changes |
|---|---|
| `ShipTrick.cpp` | A lounger remembers where it's drawn. `Draw` asks `FShipRest` whether its kind follows in this picture, and draws from that place. 12 lines |
| `Finds.h`, `Finds.cpp` | `AFinds::Num` also takes a text written in the code, and reads the table's number once. No call changes: `Num("...")` picks it by itself |
| `RaceLean.h`, `RaceLean.cpp` | The same for `ARaceLean::Num`, which keeps the name |
| `GameData.cpp` | Says when the tables were read again, in `Reload` and `UseOldNumbers`. 2 lines |
| `how-to-run.md` | The late rounds in the row "Speed test (counting)", and a row for "Map speed" |

## What was tried and what wasn't

Tried, all in the cloud on Linux without a graphics card:

- The game builds with the new files, with and without the patch.
- Eleven counts of the eight late rounds, five on `together` and six on `next`. Every one played its wave with 35 towers, the right boss and the event, and held 137 to 211 surfers around the car on average. The sixth on `next` was the finished check, and it passed.
- Both switches, on and off. With the loungers' switch off, every picture sends them. With it on, 93 to 95 in 100 do.
- **A round plays the same with each switch on and off.** `-ProofTest=play -ProofSwitch=TableNumbersOnce` on the coast and `-ProofSwitch=ShipThingsRest` on the ship played 40 seconds four times each: the same kills, the same XP and the same damage to the last digit.
- The new code was searched for names that hide other names, which is what stops Visual Studio.

Not tried:

- **Nothing ran on Windows or on a graphics card.** No picture of the loungers was looked at. That they don't jump follows from the rule and wasn't seen.
- **Real frame times of a late round.** `-SpeedTest=late_ship` and the other seven run on the PC like any speed scene, and the F1 page "Speed test" starts them.
- **The counts with the PC's content.** The cloud's has the old car and water tank, so the late rounds' limits are about 80 draw orders looser than the PC needs. `count --only late --tighten` on the PC lowers them once.
