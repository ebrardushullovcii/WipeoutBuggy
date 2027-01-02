# The journey

**Built by agents on 2 January 2027, on the owner's wish for full modes.** Seven islands in one go in [Tower Defense](tower-defense.md), on a map with forks. Towers stay behind on every island. The tank's lives, the driver with their level and talents, the prizes and the dollars travel along. When the tank is empty, the journey is over.

- **The map** has seven columns with three islands each, and the Surfer king's at the end. Before choosing one sees everything about an island: how many waves (8 to 12), who comes with the last one, its special rule, what holding it brings, and what lies on the way there. No two of the three side by side are the same.
- **On the way** lies a shop (two prizes and something useful), a garage (mend the tank or train the driver), or something that happens. There are twenty of those, each with two answers. The page says how often each goes well and what it brings then, so it's a bet and never a guess. Nobody loses the last life on the road.
- **Winning opens a harder journey,** ten steps in all. Each keeps the rules of those before it: tougher bosses, a smaller tank, dearer shops, more health, weaker repairs, stronger curses, one more wave everywhere, more bad luck, less XP, and two bosses who come along with the king.
- **It's fair:** nothing from the workshop, the souvenirs or the beach bag helps, and every tower can be built. A usual game that waits stays as it is meanwhile, because an island of the journey is saved in a file of its own. It can be left between two waves and goes on right there.
- **Every island you hold leaves a shell for the workshop,** on a lost journey too. F1 help doesn't count.
- **The first journey leaves time to build:** "No breaks" only comes from the fourth island on.
- **Extension Cord isn't on the map.** With so few waves there's no time to lay cables: four of five average robots lost the journey there.

## How hard it is

200 journeys for each robot and step, counted by `journeys robots 200 -1`. The careless one builds anywhere, the average one looks for good places, and the good one also plans, merges and reads the map.

| Journey | New rule | Careless | Average | Good |
|---|---|---|---|---|
| 1. First trip | Twenty lives, seven islands and one king. | 0% | 53% | 81% |
| 2. Big bosses | Every boss has 30% more health. | 0% | 49% | 80% |
| 3. Small tank | The tank sets out with four lives less. | 0% | 44% | 80% |
| 4. High season | Shops charge a quarter more. | 0% | 41% | 78% |
| 5. Well fed | All surfers have 12% more health. | 0% | 30% | 73% |
| 6. Cheap tape | Repairs mend a third less. | 0% | 29% | 72% |
| 7. Strict rules | Curses on islands are one step stronger. | 0% | 25% | 67% |
| 8. Long days | Every island has one more wave. | 0% | 11% | 55% |
| 9. Bad luck | On the way, things go wrong more often. | 0% | 11% | 54% |
| 10. Empty purse | You land on every island with 15% less XP. | 0% | 2% | 39% |
| 11. The king's guest | The king brings Brenda and Klaus. | 0% | 2% | 38% |

An average journey takes about 35 minutes of fighting at normal speed. `journeys places 300` says how many lives each island takes, so an unfair one shows up at once.

## For whoever works on it

- **Rules:** `TideJourney.h` and `.cpp`, without Unreal. The seed decides everything, so a journey is one line of text. The tables at the top say which islands come when, how much XP one lands with and how tough each column is.
- **Pages:** `TideJourneyShow.cpp`. F1 has a page **Tower Defense: journey** with lives, dollars, the step, each of the twenty events, a new map, and holding the island right away. A journey that was helped that way opens no harder one.
- **Checks:** `harness/tide/journeys.cpp` (`check` is the map, saving, shops, events and the whole way to the king; `events` says what each answer is worth; `show 7` prints a map). `board_stay` plays the real pages from the first island to the last and leaves and comes back on each.
- **Pictures:** `-MenuTest=tidejourney` in Unreal, and `harness/menu_shots.py` with `tour-` for the pages alone.
