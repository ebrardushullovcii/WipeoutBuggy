# What the five new maps and races still miss

**Compared by agents on 24 December 2026** with the coast, Redwater and the dam. What's marked as built is our work and can change after playing. Nobody has played it yet.

**✓** is there and works like on the first three maps. **New** came with this comparison. **Missing** needs an idea or a model first.

## The maps

| | Ship | Corn field | Airport | Ski valley | Moon |
|---|---|---|---|---|---|
| Halfway boss | New: Kite captain | Surf van | New: Board giant | Shark rider | New: Surfer king |
| Last boss | New: Lord Thermidor | New: Big Brenda | New: Excess Baggage | New: Cuckoo Klaus | New: Planet Gouda |
| Boss's name, picture, tip, sounds | ✓ | ✓ | ✓ | ✓ | ✓ |
| Four shrines | New | New | New | New | New |
| Gnorman, three places | New | New | New | New | New |
| Chests, 12 places | ✓ | ✓ | ✓ | ✓ | ✓ |
| The map's own trick | ✓ leaning deck | ✓ corn | ✓ belts | ✓ avalanches | ✓ low gravity |
| Its big event | ✓ The Ice Cube | ✓ The Harvest | ✓ Flight 9 | ✓ The Snowman's head | ✓ WHY |
| Endless, stars, what they open | ✓ | ✓ | ✓ | ✓ | ✓ |
| Battle music | New: calypso, mambo | New: barn dance, stomp | New: bossa nova, samba | New: accordion and yodel, gallop | New: theremin, space disco |
| Background sound | The coast's sea | New | New | New | New |
| Color of dust and spray | ✓ | New: brown dirt | ✓ | New: snow | New: cheese |
| Base under towers on a slope | Borrowed: the coast's | Borrowed: the coast's | Borrowed: the dam's | Borrowed: the dam's | Borrowed: Redwater's |
| Card, small map, overview picture, texts | ✓ | ✓ | ✓ | ✓ | ✓ |
| Hats for the water tank (three per old map) | Missing | Missing | Missing | Missing | Missing |
| Small surprises of its own (two per old map) | Missing | Missing | Missing | Missing | Missing |
| Animals | Missing | Missing | Missing | Missing | Missing |
| A driver who opens there (three per old map) | Missing | Missing | Missing | Missing | Missing |
| Newer enemies dressed for the map | Wear the coast's things | Wear the coast's things | Wear the coast's things | Wear the coast's things | Wear the coast's things |

## The races

| | Down the Drain | Abandon Ship | Short Cut | Final Boarding Call | Black Run |
|---|---|---|---|---|---|
| Leads from, to | Dam, ship | Ship, corn field | Corn field, airport | Airport, ski valley | Ski valley, moon |
| Opens the next map | ✓ | ✓ | ✓ | ✓ | ✓ |
| Item boxes, shortcuts, texts after the race | ✓ | ✓ | ✓ | ✓ | ✓ |
| Its own trick | ✓ the flood | New: the sinking ship leans | ✓ corn | ✓ belts and a plane | ✓ fading gravity |
| Places to jump to in F1 | ✓ | ✓ | ✓ | ✓ | ✓ |
| Background sound | New: the dam's | The sea | New: corn field | New: airport | New: mountains |

**After the moon** comes no race, and the last map opens nothing new.

**Abandon Ship leans now,** as the plan for the five maps wanted. The ship tips 5 degrees to one side and then the other, every 24 seconds, from the first door to the bow door. Every car feels the same. The numbers are in [`data/race_rules.csv`](../data/race_rules.csv), and the F1 page **Abandon Ship** changes them while you drive.

## Found on the first three maps

- **Redwater and the dam played the coast's music and its beach.** Both have finished music and a background of their own since 23 December. The game now plays them, and the second piece of each map in every second wave.
- **The coast has a second piece too,** and it was never in the game either.

## Where the shrines are

The places come from the walking grids: flat enough, reachable, and away from roads, tower squares, chests, belts, the runway, the combine's way, avalanches, the snowball's way and every ramp. All numbers are in [`data/find_spots.csv`](../data/find_spots.csv).

| | Ship | Corn field | Airport | Ski valley | Moon |
|---|---|---|---|---|---|
| Golden Duck | Between sun chairs near the bow | Behind the crop circle in the southwest | Beside the runway | In front of the igloos | Between the eyebrows |
| Her pond | Near the stern | In the dry river, east | On the terminal's roof | Snow in the southwest | Next to the right eye |
| Wheel of Misfortune | Where nobody may iron | In the dry river, west | East of the parked plane | Between the tank and the igloos | On the tongue |
| Sandcastle | Next to the paddling pool | In the dry river, south of the tank | At the eastern gate | Below the southeastern lift | On the chin |
| Leap of Shame | The ramp that says NO JUMPING | The big ramp in the north | Hill in the southwest | Edge of the western slope | The ski jump on the chin |

**On the moon the five hoops hang higher,** because a car flies much farther there. They follow "Gravity in the air" from the F1 page **Moon**.

## What to import

`Import-Weapons.ps1 -Step import -Stages sounds` brings in the music of Redwater and the dam, the second pieces and six backgrounds: 31 files, about 380 MB before Unreal packs them. Until then every map keeps the coast's music and the beach. Everything else on this page works right after compiling.

## What needs the owner

**Decided on 26 December:** 3, 4 and 5 get built, see [decisions.md](decisions.md). 1 and 2 have been built since. 6 is still open.

These need an idea first, and only then work.

1. **Drivers for the new maps.** The first three maps open three each, the new ones none, so winning there gives stars and the next race.
2. **Two small surprises for each map,** like the ones in [small-surprises-code.md](small-surprises-code.md).
3. **Three hats for the water tank** on each map.
4. **Animals:** gulls on the ship, a cow in the corn, a marmot in the snow, or none at all on the moon.
5. **Music of their own** instead of borrowed pieces. Done on 26 December, two pieces each.
6. **What you get after the moon.**
