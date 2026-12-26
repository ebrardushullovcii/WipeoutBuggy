# Three hats for the water tank

Won on the corn field and worn on every map. They sit exactly where the other nine sit, see [art/tank-hats](../../tank-hats/README.md), and play the same bounce.

![Tin foil, hen's nest and hay bale](renders/hats.jpg)

| Hat | How you win it | Triangles |
|---|---|---:|
| `Hat_TinFoil` | Get 8 out of 10 or more for a crop circle | 1,700 |
| `Hat_HensNest` | Beat Big Brenda | 4,900 |
| `Hat_HayBale` | Let the combine bale 25 surfers in one round | 3,600 |

All three share one small picture. `python hats/source/hats.py build` makes the `.blend`, `python hats/source/icon.py` the icons in `art/tank-hats/icons`. Both run from `art/map-corn`.

**Not checked:** whether a hat touches the duck or the goggles on the tank. The fit test in `art/tank-hats` only knows its own nine. They are 13 to 14 m wide like those, and the tin foil hat is 15 m tall.
