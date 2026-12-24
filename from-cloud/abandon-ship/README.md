# The race Abandon Ship

The race `AbandonShip` in plain gray, imported from pull request 178 (`race-ship.blend` at fedcee3c).

- **Built from:** `next` at 4dfb11a4 with pull requests 175, 153 and 178. The import scripts are the same on `after` at 96faec33.
- **In the tar:** `Maps/AbandonShip.umap`, `Art/Race/Tracks/AbandonShip` and `Art/Race/Materials/AbandonShip`, 137 files, 22 MB.

## Before you use it

1. Merge pull request 178, for its tables.
2. Copy `repo-files` into the repo. `Game/Tools/races/AbandonShip.json` gives the race its own folder for paints. Without it, a new import would put them into `Art/Race/Materials` and overwrite Salt Rush's.
3. Unpack: `tar -xf abandon-ship.tar -C Game`.

Winning opens the map `Corn`. Until its row is in `data/maps.csv` (pull request 150), the game logs "no row named Corn" and shows an empty name.
