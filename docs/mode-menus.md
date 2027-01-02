# The menus of every way to play

*Built by agents on 2 January 2027, after the owner asked for it: the menus of Tower Defense and Road Trip were far behind the main game's. He hasn't played with them yet.*

## The way in

**The title shows all four ways to play below each other:** Wipeout, Survival, Tower Defense and Races. Wipeout, the usual game, has the big sign. Each of the others has a small picture and says how far you are there, or what waits to be continued. The chosen one drops its postcard in at the right.

**A red "!" hangs on a sign** while the game, race or trip of the day there is still to be won, and a ribbon on the postcard names it. Only for somebody who has played that mode before (`Today` of its door).

**Going there,** the postcard grows over the whole screen and stays while the level loads, with the mode's name and one tip on it. Every trip there shows the next tip (`Hints` of its door in `MenuWayModes.cpp`). Whoever comes back finds the same mode chosen.

**The names stand only in `data/modes.csv`.** Code, files, saves and older docs keep their own words: `Maps` is Wipeout and `RoadTrip` is Survival. To call a mode something else, change its `Title` there.

**Another way to play** registers a door with `FMenuWay::FMake` in its own file: a name, an order, a picture, its progress and what opens it. Its title and line go into `data/modes.csv`.

## How a page is laid out

Every page of both modes follows the same plan, so nobody has to learn it twice:

1. **The place itself behind everything:** the live island, or a photo of the land. Soft on pages behind the first one.
2. **What one chooses at the left,** in cards. They start at 34 and end 624 before the right edge. More columns on wider screens, never larger gaps.
3. **What is chosen at the right,** on a plate with rivets, 560 wide, with its picture, what it does and what it takes.
4. **One mustard button at the lower right** that does the next thing. Only one on every page.
5. **Back at the upper left** with its key, and what one owns at the upper right.

| Color | What it says |
|---|---|
| Mustard | Chosen, or press here |
| Teal | Done, picked, or good for you |
| Cream | Open, you can have it |
| Navy | A sign to read, or still locked |
| Red | Danger, a loss, or something new |

Locked things always show how to get them and how far along one is. The words are short and funny where there's room for it, and a number always stands beside its picture.

## The code

| File | What's in it |
|---|---|
| `MenuKit.h/.cpp` | What all of these pages are made of: pictures that fill a box, soft backgrounds, postcards, tags, stars, springs, arriving. It knows nothing but SignKit, so the browser version uses it too |
| `MenuWay.h/.cpp`, `MenuWayModes.cpp` | The signs and the postcard on the title, the doors, and the way into a mode |
| `TideIslesPage.cpp`, `TidePages.cpp`, `TideBook.cpp` | Tower Defense: the islands, what stands behind their signs, how a game ends, the book |
| `TripGarageLook.h/.cpp`, `TripTiles.cpp`, `TripRoutePage.cpp` | Road Trip's garage: the frame, tabs and plate, the shelves, the routes |
| `TripScreens.cpp`, `TripStop.cpp` | Its keys, and how a trip ends |

**A new page in Road Trip's garage** is one line in `EPage`, one in `TripGarage::Pages`, and a shelf drawn with `PaintShelf` and `PaintSide`. Eight tabs fit side by side.

**Things arrive from their own side** and take about a third of a second. Buttons can be pressed right away, before they stand still. "Flashing and motion: Calm" in the settings turns all of it off, and F1 has the speed on the page Ways to play.

## Looking at it without Unreal

```
make -C harness -j4
python3 harness/menu_shots.py /tmp/menus          # the title and Tower Defense
python3 harness/trip_screens.py /tmp/trip garage  # Road Trip's garage
```

The game itself paints these, and Chrome draws them again. A third word draws only the pages with that in their name. The first one also walks every page with the four arrows and says which button can't be reached. It should end with "0 of 400 buttons out of reach".

## Pictures

The postcards are in `art/screens/ways`, the islands in `art/screens/islands` and the lands in `art/road-trip/lands`. `art/screens/ways/source/tide-poster.py` draws Tower Defense's postcard in Blender. New pictures reach the game with `Import-Art.ps1`, once on every computer.
