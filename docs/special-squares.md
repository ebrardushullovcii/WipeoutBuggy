# Special tower squares

*Built 29 December 2026 for the version after 13.1. The owner decided: few squares, 6 to 8 on each map, each gives a tower something extra, and the map shows what. The kinds, places and numbers are the agents' choice. Nobody has seen or played it in Unreal yet.*

Towers can stand almost anywhere, so 35 to 43 marked squares had no point any more. Now each map has seven. Building there is worth something, and each one stands where that costs you something: far from the tank, off the road, or right at the end.

![All eight maps with their squares](special-squares/maps.svg)

`python3 docs/special-squares/draw.py` draws this picture again after a change.

## The six kinds

Five wear the build view's own signs. Only the double arrow for XP is new.

| Kind | Color and sign | What a tower gets | Number |
|---|---|---|---|
| Crowds | blue, three people | more damage to ordinary surfers: everybody who neither flies nor wears the crown | 25% |
| Strong | red, crown | more damage to bosses and everybody with the crown | 35% |
| Slow | teal, snowflake | whoever it hits walks slower for 1.5 seconds. A stronger slow stays | 25% |
| Flyers | green, wing | more damage to flyers. No help for towers that never hit them | 50% |
| Far | violet, crosshair | more range | 25% |
| XP | orange, two arrows up | saves XP faster | 40% |

The numbers are in `data/square_kinds.csv`, the places in the column `Kind` of `data/map_sites.csv`. `node sim/check-data.mjs` holds that every map has 6 to 8, at least one of each kind, and none closer than 24 m to another.

**Max Volume** has no range and no hits of his own, so only the XP square helps him. The build view says so when you hold him over another one.

## What you see

- **While building:** the square in its color with its sign. Point at it and it says what it gives, like "25% more range". Under a tower the color and a small sign stay. The preview's ring already has the extra range.
- **While driving:** the same color on the ground, and the sign over free squares up to 90 m away. Chests go first when there is no room.
- **The old squares are only ground.** Their stones, chains and painted stands are hidden when a map opens.

## How it works with everything else

- **Pointing within 8 m of a free special square builds on it.** Between 8 and 14 m the build view says no, so nobody blocks one by accident.
- **Undo and selling** free the square, and undoing a sale brings tower and square back.
- **Merged pairs** have the square of either half, for the pair's own attack and for both halves. No two squares are close enough for one pair to have both.
- **Knocked out or on the tow truck's hook,** a tower gives and gets nothing. Repaired or set down, it has what its place gives.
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

The names come from the maps' Blender files. None of these models stops a car. The markers lie 15 cm above the ground, on top of the stones, so towers there now get the base that towers on a slope have.

**Nothing has to be imported.** To check in Unreal, on every map:

1. No stones, chains or stands are left, and F1 → Special squares → "The old squares' stones lie on the ground" brings them back.
2. What lies under them is finished ground, without a hole or a color that doesn't fit. If it isn't, that map needs a new import without its berths, and grass there.
3. The colored rings lie on the ground and don't flicker, also on the Ship and in the snow.
4. The signs are readable from the car and in the building view.

**Later, if somebody wants more:** real models for the six signs would need one import for each map. Nothing waits for that.

## All squares

X and Y are metres, as in `map_sites.csv`. Distances are to the middle of the road.

### Sunbreak Cay (Coast)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 5 | 13, 72 | Strong | The last stop: whoever is left passes here, 18 m from Orchard. Hardly anything before that is in reach |
| 6 | -59, -35 | Crowds | A long stretch of Shipwreck close by. Too far out to help the tank or another road |
| 15 | 96.3, 46.7 | Far | 40 m from Shipwreck and 27 m from Beacon. Only more range covers both well |
| 19 | 161, 6 | Slow | Slows Beacon before other towers get their turn. Useless for the other three roads |
| 21 | -137, 170 | XP | Learns fast far out on Orchard, but stands alone |
| 22 | -38, 83 | Flyers | Late on Orchard, so few get past, but it covers one road |
| 29 | -30.3, 140 | Far | 39 m from Orchard and 23 m from High Tide. The bonus brings the second road into reach |

### Redwater (Redwater)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 5 | 33, -11 | Strong | 16 m from the end of Kiln Bend, with the end of North Rim in sight. Only the last metres |
| 9 | -102, -86.6 | Crowds | In the bend of Salt Flats, halfway. One road only |
| 12 | -9, -68 | Far | 29 m from Salt Flats, 45 m from Kiln Bend. Without the bonus it sees one |
| 18 | 213, -83 | XP | Near the landing of Kiln Bend, 229 m from the tank |
| 22 | -64, 29 | Flyers | Beside Old Mine, late. One road only |
| 25 | -119, 101 | Slow | In the middle of Old Mine, early enough for others to use it |
| 30 | 73.3, 101.7 | Far | 25 m off North Rim, but over a double bend: a longer range pays twice |

### The giant dam (Dam)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 1 | 133.5, 46.1 | Slow | Slows the Fish Ladder early. Nothing else comes by |
| 4 | -90, 76 | Flyers | Above the bend of the Sunken Town road, by the shore |
| 5 | -103, -28 | Crowds | Long straight of the Boat House road. One road only |
| 7 | -254.7, 68.8 | XP | 264 m from the tank, near the first landing |
| 10 | -123.5, 11.1 | Far | Between the Boat House road (30 m) and the Sunken Town (39 m) |
| 29 | 61.3, 98.4 | Crowds | In the last bend but one of King's Road, which opens late |
| 42 | 38, -15 | Strong | 24 m from the end of the Fish Ladder. King's Road is only just in reach |

### Unsinkable 7 (Ship)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 6 | -67, 118 | Crowds | Where Port back bends inwards. One road only |
| 17 | 171, -83 | XP | Far out on Starboard front, 190 m from the tank |
| 21 | -134, -36 | Crowds | Beside the long bend of Starboard back. One road only |
| 29 | 7.4, 44.4 | Far | 27 m from two roads at once, close to the tank, where it is late |
| 35 | 157, 79 | Slow | Early on Port front. Nothing else comes by |
| 36 | 15, -69 | Flyers | 26 m off Starboard front, late |
| 38 | -31, 25 | Strong | 16 m from the end of Port back. The other roads end out of reach |

### Crop Circle County (Corn)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 5 | 40, -14 | Strong | 24 m from the last bend of the Bus Stop road. Barn Dance is only just in reach |
| 10 | -113, 64.8 | Crowds | 13 m from Stranded Bow, halfway. One road only |
| 18 | 194, -118 | XP | Near the landing of the Bus Stop road, 227 m from the tank |
| 19 | 118, -14 | Flyers | Halfway on the Bus Stop road |
| 22 | -66, 60 | Far | 20 m from County Fair, 41 m from Stranded Bow. The bonus adds the second |
| 24 | -106.4, 169.1 | Slow | Early on County Fair, 200 m from the tank |
| 34 | 66, 40 | Crowds | 14 m from Barn Dance, which opens last |

### Lost Luggage International (Airport)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
| 1 | -46, 3 | Far | Between the ends of Hall A (24 m) and Hall C (33 m) |
| 3 | 44, -10 | Strong | Between the ends of Hall B and Hall D. Only the last metres of both |
| 10 | -121, 54.8 | Slow | Halfway on Hall A, before the crowd spreads out |
| 19 | 112, 66 | Crowds | Over the long bend of Hall B, 26 m off it |
| 22 | -64, -38 | Flyers | Late on Hall C. One road only |
| 31 | 145.5, -83.8 | XP | 16 m from Hall D, but 168 m from the tank |
| 34 | 74, -44 | Crowds | 26 m off Hall D, which opens last |

### Off-Piste (Ski)

| Square | X, Y | Kind | Why there, and what it costs |
|---:|---|---|---|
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
| 4 | 40, 40 | Strong | 27 to 28 m from the ends of two roads. A short range hardly reaches either |
| 5 | -46, -26 | Far | 30 m from the Chin, 43 m from the Left Cheek. The bonus adds the second |
| 8 | -172.9, 38.4 | Crowds | Early on the Left Cheek, 177 m from the tank |
| 14 | 55, -7 | Flyers | Beside the last bend of the Right Cheek |
| 18 | 204, 84 | XP | Near the landing of the Right Cheek, 221 m from the tank |
| 31 | -0.9, 133.5 | Crowds | Halfway on the Forehead, which opens last |

## Counts

Being counted. The numbers follow in the same pull request.
