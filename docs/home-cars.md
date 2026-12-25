# Five cars that are at home somewhere

Five more cars, each with a driver of its own, and each at home on one map. A home car feels less of its map's trouble, or gets more out of its help. Everywhere else it drives like any other car, and nobody needs one to win.

![The five cars](home-cars/cars.jpg)

| Car | Driver | At home | What it does there |
|---|---|---|---|
| **Snow Cat** | Brrnard, a yeti who is always cold | Ski valley, Black Run | Its claws bring back 60% of the grip that ice takes away |
| **Popcorn Harvester** | Scaredy Crow, afraid of everything | Corn field, Short Cut | Standing corn slows it by only a fifth as much |
| **Runaway Piano** | Bella Forte, who never sings quietly | Cruise ship, Abandon Ship | Feels only 35% of the ship's lean |
| **Lost Luggage** | Captain Jetlag, sound asleep | Airport, Final Boarding Call | Belts that go its way carry it 50% faster, belts against it only slow it by a third as much |
| **Flying Saucer** | Auntie Gravity, with a cup of tea | Moon | Falls 15% slower, on every map |

Any driver can drive any car, as always.

## The numbers

They're in the same tables as every other car's: `cars`, `car_extras`, `garage_stats`, `garage_upgrades`, `finale_cars`, `duck_places`, `drivers` and `unlocks`. The top speed is without upgrades.

| Car | Top speed | Health | Price | First weapon | Trick | Tower bonus | Ground |
|---|---|---|---|---|---|---|---|
| Snow Cat | 12.1 m/s | 108 | 2200 | Frost exhaust | Hairball | Purring repairs towers nearby, 0.8% a second | Grass and snow |
| Popcorn Harvester | 12.4 m/s | 100 | 2600 | Seagull swarm | Hot popcorn | Surfers who reach a tower stop for a snack | Dirt |
| Runaway Piano | 13.6 m/s | 88 | 3200 | Giant octopus | High note | Towers nearby fire an extra shot every 5 seconds | Dirt and decks, drifts only |
| Lost Luggage | 15.8 m/s | 74 | 2800 | Beach ball | Dirty laundry | Racing past a tower fills 6% of its bar | Dirt and tarmac |
| Flying Saucer | 13.6 m/s | 70 | 3600 | UFO | Tea time | A beam lifts surfers away from towers | Dirt and moon dust, tricks only |

| Trick | How it goes |
|---|---|
| **Hairball** | The cat coughs up a ball that rolls ahead and grows with everybody it knocks over |
| **Hot popcorn** | Popcorn sprays to all sides for 4 seconds, and nobody around stays on their feet |
| **High note** | A deep breath and one very high note. Everybody around is thrown off their feet |
| **Dirty laundry** | The suitcase bursts open. Whoever gets the laundry on their head stands there until they trip over it |
| **Tea time** | The saucer hops, and its hot tea spills where it lands |

| Driver | Bonus | How you get them |
|---|---|---|
| Brrnard | Everyone you hit walks 8% slower for 3 seconds | Drive 5 km in the ski valley |
| Scaredy Crow | Whoever hits the car loses 8% of their health | Beat 200 surfers in the corn field by ramming |
| Bella Forte | Boost fills 12% faster | Drift for 2 minutes in total on the cruise ship |
| Captain Jetlag | Up to 12% more damage the faster you drive | 60 seconds in the air in total at the airport |
| Auntie Gravity | 30% more damage in the air and shortly after landing | A single jump of 4 seconds on the moon |

## The code

| File | What's in it |
|---|---|
| `HomeCars.h`, `.cpp` | What a car feels of its map, and the five tower bonuses |
| `CarsHome.h`, `.cpp` | Shape, wheels, driver's seat and steering feel |
| `HomeCarLooks.cpp` | The moving parts: the cat's head and tail, the reel, the piano's lid and pendulum, the suitcase's lid and tag, the spoon and the tea tag |
| `HomeCarTricks.cpp` | The five tricks |
| `HomeCarPages.cpp` | The five F1 pages |
| `NewCarLines.h` | Lines that all F1 pages of cars share. They were in `NewCarPages.cpp` before |

**How a car feels its map:** `ABuggyPawn::SetPlace` and `SetThrough` get what the map does to every car. `FHomeCars::Felt` and `Through` turn that into what this car feels. Rivals set their own values and never come here, so races stay as balanced as they were.

**One paint each:** a car is 7 pieces with one material, 28,900 to 61,900 triangles close by. `export_cars.py` and `build_content.py` now also bring in lighter versions called `<part>_LOD1` and `_LOD2`, shown from about 20 and 45 m on. Cars without them are imported as before.

**Engine sounds:** each car has its own set in `art/sound`, made from scratch like the others: a purring diesel, a combustion chamber full of popping corn, an old waltz that speeds up, suitcase wheels on tiles, and a wobbling hum. They're listed in `engines.csv` and `sounds.csv`.

![Each car with six weapons](home-cars/weapons.jpg)

**Two shelves on the piano:** `Rack_Back` and `Rack_Side` only show while a weapon stands on them, like the racks of the older cars.

Everything about the models is in [art/five-more-cars](../art/five-more-cars/README.md).

## How it was checked

All of it on 24 December, on a computer without a graphics card. So the driving is measured, but nobody has felt it yet, and how the cars look in the running game still needs a look on the PC.

| What | Result |
|---|---|
| **Robot drives** on eight maps, the same routes for every car. In brackets: seconds stuck, and how often the car had to be put back | Coast: buggy 24 of 30 routes finished (0, 0), the new cars 23 or 24 (0, at most 1). Redwater: buggy 13 of 19 (10, 0), the new cars 11 to 17 (1 to 8, 0) |
| **On the home map** | Ski valley: Snow Cat 11 of 16 (10, 0), buggy 11 (8, 0). Corn field: harvester 15 of 23 (10, 0), buggy 12 (10, 0). Ship: piano 19 of 23 (18, 3), buggy 19 (15, 1). Airport: suitcase 16 of 20 (8, 2), buggy 15 (12, 1). Moon: saucer and buggy 14 of 17 (9, 2) |
| **The simulation**, 12 rounds per car | Buggy wins 58%, monster truck 67%, stretch limo 58%. Snow Cat 42%, harvester 50%, piano 58%, suitcase 58%, saucer 50%. With 12 rounds that's the same within luck |
| **Full rounds with the game's own code** (`harness/`, coast, Medium, 12 waves, 24 rounds per car) | New cars won 119 of 120, buggy, monster truck and swan boat 72 of 72. The car did 40 to 44% of the damage with the new cars and 36 to 39% with the old ones. The buggy got down to 61% health on average, the new cars to 60% (saucer) up to 87% (harvester). These rounds are easy for everyone, so they show that nothing is far off, not which car is best |
| **Real rounds in Unreal**, 30 waves, Medium | Snow Cat won in the ski valley. The harvester got to wave 30 in the corn, then the tank burst. No crashes |
| **The tricks**, each in a crowd of 30 (`-MenuTest=homecars`) | Hit: Snow Cat 18, harvester 30, piano 30, suitcase 30, saucer 29 or 30. Until 25 December the test pressed the button before the saucer stood on its wheels, so on a fast computer its hop took longer and it hit only 18 to 22 |
| **Weapons** | All 5,627,180 sets of six have room on each of the five cars, together with all fifteen drivers |

**The dam's lake can trap any car.** A car that lands in the water near 214, 84 or 98, 116 or −150, 128 is put back at a marked spot that is under water too, again and again. It happened to every car on one route, and to the suitcase on two more. That's the map's marked spots, not the cars, and it isn't fixed here.
