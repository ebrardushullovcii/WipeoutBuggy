# The cruise ship's tank stands on the deck again

On the plain ship the water tank, its garage and the posts that guide a car through it hung 12.6 m above the deck. The map had the dam's height for the tank, 26 m, and the deck lies at 13.4 m.

## What changes

| File | | SHA-256 |
| --- | --- | --- |
| `Content/Maps/Ship.umap` | **replaces the one from `cruise-ship.tar`** | `f2f01e185019ba5e587a6426726fe508f7ace9c3f20c02484c29ad4dcb377fda` |
| the one it replaces | from `cruise-ship.tar`, PR 198 | `84e56beeeebfbc9da998ffe6aa3fe3da04290b62735a9729aef7566822b2046f` |

No other Unreal file changes. All 118 models of the ship export exactly as before, so they stay.

In the level itself only the tank, its trim, the four guide posts and the tank's marker moved, each straight down by 12.6 m. The empty "Loose leaves" are gone too, because the game's import script no longer makes them for maps without plants.

Copy the file over `Game/Content/Maps/Ship.umap`. It was imported with Unreal 5.9.0, changelist 61469031, and the import scripts of `next` at 1592c95d.
