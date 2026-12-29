# Special tower squares

*Built 29 December 2026 for the version after 13.1. The owner decided: few squares, 6 to 8 on each map, each gives a tower something extra, and the map shows what. The kinds, places and numbers are the agents' choice. The in-game walkthrough checks the squares from the road and in the build view.*

Towers can stand almost anywhere, so 35 to 43 marked squares had no point any more. Now each map has eight, Redwater seven. Building there is worth something, and each one stands where that costs you something: far from the tank, off the road, or right at the end.

![All eight maps with their squares](special-squares/maps.svg)

`python3 docs/special-squares/draw.py` draws this picture again after a change.

## The six kinds

Five wear the build view's own signs. XP has the star from the wallet, on a pink nothing else on the map uses.

| Kind | Color and sign | What a tower gets | Number |
|---|---|---|---|
| Crowds | blue, three people | stronger against ordinary surfers: everybody who neither flies nor wears the crown | 25% |
| Strong | red, crown | stronger against bosses and everybody with the crown | 35% |
| Slow | teal, snowflake | whoever it hits walks slower for 1.5 seconds. It runs beside any other slow, and the stronger one counts | 25% |
| Flyers | green, wing | stronger against flyers. No help for towers that never hit them | 50% |
| Far | violet, crosshair | more range | 25% |
| XP | pink, the wallet's star | saves XP faster | 40% |

The numbers are in `data/square_kinds.csv`, the places in the column `Kind` of `data/map_sites.csv`. `node sim/check-data.mjs` holds that every map has 6 to 8, at least one of each kind, and only one pair closer than 24 m.

**Stronger means everything the tower does to them:** its damage, how far it pushes, how long it stops and how much it slows them. So the Freezer, the Giant Fan and the others that don't live from damage get as much from these squares as a cannon.

- **Decoy:** his handbag takes longer to come apart in the hands of those surfers, so they fight over it longer.
- **Max Volume:** his cheer is that much stronger when the others hit those surfers. On Far more towers hear him.
- **No help at all:** Slow for Max Volume, who touches nobody, and Flyers for the towers that don't aim at them (Lifeguard post, Auntie Ouch, Norbert and Clamantha). The Whirlpool and Sublet need tier 4 of one path first, and the sign names it. The build view says so before anybody builds.

**Two side by side.** One pair of squares on each map stands 18 m apart, with different kinds. Two finished towers there can merge, and the merged tower keeps both. That's a place to plan for.

## What you see

- **While building:** the square in its color with its sign. Point at it and it says what it gives, like "25% more range". With a tower in hand, the squares that help it light up with their gain, like "+25%", and the others step back. Beside the one you point at, its meters show the gain in gold, like beside an upgrade. Under a tower the color and a small sign stay. The preview's ring already has the extra range. Select a built tower to see the bonus at the bottom of its card. The card lists both bonuses after a merge.
- **While driving:** the same color on the ground, and the sign over free squares up to 90 m away. Chests go first when there is no room.
- **The old squares are only ground.** Their stones, chains and painted stands are hidden when a map opens. The Airport scenery controls leave those stands to the Special squares page. On Ship, loose deck chairs and beach balls start clear of the marked squares. They can still slide across them later.

## How it works with everything else

- **Pointing within 8 m of a free special square builds on it.** Up to 16 m around it the build view says no, so even Kicker's ramp still has room there.
- **Undo and selling** free the square, and undoing a sale brings tower and square back.
- **Merged pairs** have what either half stands on, for the pair's own attack and for both halves. On two squares they have both.
- **Knocked out or on the tow truck's hook,** a tower gives and gets nothing, also for what it threw before. Repaired or set down, it has what its place gives.
- **Endless:** moving a tower shows the special squares with their signs, and the old places as plain dots while you choose.
- **The tow truck** sets a tower down anywhere a tower may stand. Close to a free special square it goes onto that.
- **The tutorial** starts at good ground beside an open road, as before. With a gamepad the left stick still steps over the old places, because they are good ones.
- **The most towers in a round** is the number in F1 (45) alone, no longer at least as many as the map has squares.
- **A tower still faces like the closest old square,** so nothing turns around.
- **Sandcastles, chests, finds and Dustin** still keep clear of the old places as well. That costs nobody anything, and older rounds have towers there.

## Saved rounds

All old squares stay in `map_sites.csv` with their numbers. So a tower from an older round finds its place, faces the same way and can still merge with its neighbor. The test `saved_towers_stay_on_old_squares` loads `harness/saves/round-13-1-coast.json`, which the code of version 13.1 wrote with a tower on each of the Coast's 35 squares and two of them merged. No file from version 13 itself is tested. It names squares the same way.

## What was baked into the maps

| | Where it comes from | What happens now |
|---|---|---|
| Markers `TowerSquare_01` and so on | Points in each level | Stay. They give place and direction |
| Stones: `Berth…`, `Foundation…`, `Link_…` | Models of their own on six maps, in the level's `ArtInstances` | Hidden by code when the map opens |
| `Tower_squares` (Ship), `Aircraft_stands` (Airport) | One model for all squares of the map | Hidden by code as a whole |
| Color and signs | | Painted by code |

The names come from the maps' Blender files. None of these models stops a car. The markers lie 15 cm above the ground, on top of the stones, so towers there now get the base that towers on a slope have. Cars don't bump into that one.

**Nothing has to be imported.** To check in Unreal, on every map:

1. No stones, chains or stands are left, and F1 → Special squares → "The old squares' stones lie on the ground" brings them back.
2. What lies under them is finished ground, without a hole or a color that doesn't fit. If it isn't, that map needs a new import without its berths, and grass there.
3. The colored rings lie on the ground and don't flicker, also on the Ship and in the snow.
4. The signs are readable from the car and in the building view.

Run `-MenuTest=squares` on a defence map with its usual wave list. Each approach uses the chase camera, records the distance to the nearest road and checks the ground at nine points. Returning the car to its start before trying every square catches places the car would block. The same run buys, upgrades, sells, undoes, merges and continues a saved round. The merge is enabled for this test. On Coast, `-OldSquares=<file>` accepts the old fixture listed above. Use `-SquareCards` on Coast for the six bonuses and cases in which a tower gets nothing or needs a later tier.

**Later, if somebody wants more:** real models for the six signs would need one import for each map. Nothing waits for that.

## All squares

X and Y are metres, as in `map_sites.csv`. Distances are to the middle of the road.

### Sunbreak Cay (Coast)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 4 | -3, 103 | Flyers | 35 m from the tank, where kites from all four roads come together. The last stop for everybody else |
| 5 | 13, 72 | Strong | The last stop: whoever is left passes here, 18 m from Orchard. Hardly anything before that is in reach |
| 6 | -59, -35 | XP | Beside Shipwreck, the only road that is open from the start, so a tower earns from wave 1. 166 m from the tank and useless for the others |
| 15 | 96.3, 46.7 | Far | 40 m from Shipwreck and 27 m from Beacon. Only more range covers both well |
| 19 | 161, 6 | Slow | Slows Beacon before other towers get their turn. Useless for the other three roads |
| 21 | -137, 170 | Crowds | A long stretch of Orchard, far out. Only from wave 13 on, and one road only |
| 28 | -33.4, 122.2 | Crowds | Beside 29, and between the same two roads. **The pair of the Coast:** merged they have Far and Crowds |
| 29 | -30.3, 140 | Far | 39 m from Orchard and 23 m from High Tide. The bonus brings the second road into reach |

### Redwater (Redwater)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 3 | -38, 12 | Flyers | 40 m from the tank, where kites from all four roads come together. The last stop for everybody else |
| 5 | 33, -11 | Strong | 16 m from the end of Kiln Bend, with the end of North Rim in sight. Only the last metres |
| 6 | -219, -138 | XP | Near the first landing, on the road that is open from the start. 259 m from the tank, alone |
| 9 | -102, -86.6 | Crowds | In the bend of Salt Flats, halfway. One road only |
| 12 | -9, -68 | Far | 29 m from Salt Flats and 45 m from Kiln Bend. **The pair of Redwater with 14:** Far and Crowds between the first two roads |
| 14 | 9, -68 | Crowds | 29 m from Kiln Bend, beside 12. Off both roads, so short ranges reach little |
| 25 | -119, 101 | Slow | In the middle of Old Mine, early enough for others to use it |

### The giant dam (Dam)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 1 | 133.5, 46.1 | Slow | Slows the Fish Ladder early. Nothing else comes by |
| 2 | 122.5, 31.9 | Strong | 17 m off the Fish Ladder, beside 1. **The pair:** Slow and Strong, far from where bosses end up |
| 5 | -103, -28 | Crowds | Long straight of the Boat House road. One road only |
| 7 | -254.7, 68.8 | XP | 264 m from the tank, near the first landing |
| 10 | -123.5, 11.1 | Far | Between the Boat House road (30 m) and the Sunken Town (39 m) |
| 29 | 61.3, 98.4 | Crowds | In the last bend but one of King's Road, which opens late |
| 38 | -42, 19 | Flyers | 46 m from the tank. Kites from the Boat House and Sunken Town roads pass close, the others only just in reach |
| 42 | 38, -15 | Strong | 24 m from the end of the Fish Ladder. King's Road is only just in reach |

### Unsinkable 7 (Ship)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 6 | -67, 118 | Crowds | Where Port back bends inwards. One road only |
| 10 | -122.4, 115.9 | XP | 17 m from Port back, which is open from the start. Halfway, 169 m from the tank |
| 21 | -134, -36 | Crowds | Beside the long bend of Starboard back. One road only |
| 26 | -16.5, -36.8 | Flyers | 40 m from the tank, beside the last approach and clear of the starting car. The car blocked square 14 before the player moved |
| 28 | 21.6, 55.4 | Crowds | 19 m off Port front, beside 29. **The pair:** Far and Crowds, but late on the way |
| 29 | 7.4, 44.4 | Far | 27 m from two roads at once, close to the tank, where it is late |
| 35 | 157, 79 | Slow | Early on Port front. Nothing else comes by |
| 38 | -31, 25 | Strong | 16 m from the end of Port back. The other roads end out of reach |

### Crop Circle County (Corn)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 2 | 46, 11.2 | Flyers | 47 m from the tank, where kites from all four roads come together. Late for everybody else |
| 5 | 40, -14 | Strong | 24 m from the last bend of the Bus Stop road. Barn Dance is only just in reach |
| 7 | -213.6, 34.9 | XP | 18 m from Stranded Bow, which is open from the start. 216 m from the tank |
| 10 | -113, 64.8 | Crowds | 13 m from Stranded Bow, halfway. One road only |
| 11 | -95, 64.8 | Strong | 23 m off Stranded Bow, beside 10. **The pair:** Crowds and Strong, on one road only |
| 22 | -66, 60 | Far | 20 m from County Fair, 41 m from Stranded Bow. The bonus adds the second |
| 24 | -106.4, 169.1 | Slow | Early on County Fair, 200 m from the tank |
| 34 | 66, 40 | Crowds | 14 m from Barn Dance, which opens last |

### Lost Luggage International (Airport)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 1 | -46, 3 | Far | Between the ends of Hall A (24 m) and Hall C (33 m) |
| 3 | 44, -10 | Strong | Between the ends of Hall B and Hall D. Only the last metres of both |
| 4 | -26, 42 | Flyers | 49 m from the tank, beside Hall A. Kites from the other three halls only just come into reach |
| 7 | -190, 81 | XP | 27 m from Hall A, which is open from the start. 207 m from the tank |
| 10 | -121, 54.8 | Slow | Halfway on Hall A, before the crowd spreads out |
| 11 | -103, 54.8 | Strong | 24 m off Hall A, beside 10. **The pair:** Slow and Strong, on one road only |
| 19 | 112, 66 | Crowds | Over the long bend of Hall B, 26 m off it |
| 34 | 74, -44 | Crowds | 26 m off Hall D, which opens last |

### Off-Piste (Ski)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 1 | 55.2, 15 | Strong | 17 m off the red run, beside 2. **The pair:** Far and Strong, between two roads |
| 2 | 56.8, -3 | Far | 33 m from the red run and 29 m from the unnamed one |
| 3 | -42, 2 | Strong | Between the ends of the blue and the black run. The black one is 34 m away |
| 4 | -62, -82 | Slow | 25 m off the black run |
| 5 | -64, 15 | Crowds | Over the last bend of the blue run. Right beside the square for strong ones, so both cover the same ground |
| 8 | -154.5, 114.9 | XP | Early on the blue run, 193 m from the tank |
| 20 | 83, 67 | Flyers | 27 m off the red run, 107 m from the tank |
| 29 | 49, -58.8 | Crowds | 16 m from the unnamed run, which opens last |

### Moon Beach (Moon)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 1 | -47.8, -89.8 | Slow | In the bend of the Chin, with a long stretch in reach |
| 2 | -40.2, -106.2 | Strong | 17 m off the Chin, beside 1. **The pair:** Slow and Strong, on one road only |
| 4 | 40, 40 | Strong | 27 to 28 m from the ends of two roads. A short range hardly reaches either |
| 5 | -46, -26 | Far | 30 m from the Chin, 43 m from the Left Cheek. The bonus adds the second |
| 6 | -232, 42 | Crowds | Far up the Left Cheek, 236 m from the tank. One road only |
| 9 | -112, -15.6 | XP | 22 m from the Left Cheek, which is open from the start. 113 m from the tank |
| 14 | 55, -7 | Flyers | Beside the last bend of the Right Cheek |
| 31 | -0.9, 133.5 | Crowds | Halfway on the Forehead, which opens last |

## Counts

**What one tower gets out of it.** The same tower on the same square of the Coast with the effect and without, against the same crowd, all played in the game's own code: `python3 harness/harness.py run harness/scenarios/special-squares.txt`. 24 rounds each.

| Kind | Tower | Crowd | Damage |
|---|---|---|---:|
| Crowds | Water cannon | mixed | +5% |
| Crowds | Giant Fan | mixed | +14% |
| Crowds | Freezer | mixed | +35% |
| Strong | Water cannon | mixed | +13% |
| Slow | Lighthouse | ordinary and strong | +21% |
| Flyers | Lightning tower | only flyers | +50% |
| Far | Lightning tower | on two roads | +33% |

XP always saves 40% faster. A tower that hits rarely gets little from Slow: a lightning tower on Overcharge gained nothing.

**Do flyers come by, and does XP earn early?** Before the Ship’s Flyers bonus moved from square 14 to 26, kites were sent down each of the four roads of every map. A lightning tower without upgrades on the Flyers square hit some from every road. On the Dam and at the Airport it only just reached part of them. A water cannon on each XP square hits surfers in waves 1 to 3.

**Against the version before, whole rounds.** The same 64 rounds on each of the eight maps, once in 13.1 and once with special squares, 512 rounds for each number:

| Rounds won | 13.1 | Special squares | Difference |
|---|---:|---:|---:|
| Medium, `player: expert` | 55.7% | 56.4% | +0.8 (±5.1) |
| Medium, `player: goal builder` | 45.1% | 47.7% | +2.5 (±4.7) |
| Hard, `player: expert` | 16.4% | 17.8% | +1.4 (±3.9) |
| Hard, `player: goal builder` | 10.4% | 9.0% | −1.4 (±3.2) |
| Medium, both players | 50.4% | 52.1% | +1.7 (±3.5) |
| Hard, both players | 13.4% | 13.4% | 0.0 (±2.5) |

The Ship’s Flyers bonus has since moved from square 14 to 26 to clear the starting car. The Moon has since become easier in `next`; both sides were counted before that. All four measured differences are below 3 points. The ranges are wider than that, so a somewhat bigger difference on Medium can't be ruled out.

**Is a square a must?** The same strong player on Medium, 512 rounds each:

| Special squares | Rounds won |
|---|---:|
| never used | 51.6% |
| used like any other place | 56.4% |
| always taken first | 57.6% |

Taking them first instead of never is worth about 6 points (±5.1). That can be felt, and more than half of the rounds are still won without them. Single maps have only 64 rounds for each number, which is too few to judge a map alone. What each kind adds to a whole round, Far and XP for example, wasn't counted separately.
