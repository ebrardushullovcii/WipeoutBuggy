# The cruise ship's map

The level `Ship` in plain gray, imported from pull request 153 (`map-ship.blend` at 66751c86).

- **Built from:** `next` at 4dfb11a4 with pull requests 175, 153 and 178. The import scripts are the same on `after` at 96faec33.
- **In the tar:** `Maps/Ship.umap` and everything in `Art/Maps/Ship`, 121 files, 16 MB.

## Before you use it

1. Put `map-ship.blend` and the tables of pull request 153 into the game. `python art/map-ship/source/hook_in.py write` adds the rows.
2. Copy `repo-files` into the repo. `Game/Tools/maps/Ship.json` holds the import's settings, and `Game/Tools/make_drives_ship.py` makes the 150 test drives in `Game/Tests/drives-Ship.json`.
3. **Leave out `art/map-ship/game/ShipLean.h` and `.cpp`.** `ShipTrick.cpp` on `after` already does the same. With both, the ship would lean twice.
4. Unpack: `tar -xf cruise-ship.tar -C Game`.

The `.blend` has no sun, and the import stops without one. This level has the coast's sun, added by hand to `ArtCache/map-Ship/layout.json`. **A new import on the PC needs that too,** until `build.py` of the ship makes a sun: copy `suns` from `ArtCache/map/layout.json`.
