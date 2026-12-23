# Wipeout Buggy · Reaction stickers

![All fifteen, large and at 58 px](overview.jpg)

![A mock-up on the driving screen](in-the-game.jpg)

One sticker for each of the fifteen reactions in [endless mode](../../docs/endless.md#fifteen-reactions). 512 × 512 PNG, transparent, in `icons`. They have the same light, camera and navy and white edge as the [other stickers](../icons).

**How to tell them apart from the rest:** weapons have eyes, effects are things with a gag, super weapons have the spiky seal. A reaction is always **a surfer in trouble on a round, two-coloured disc**.

**The disc is the recipe.** Each half has the colour and the pattern of one of the two states, so players can learn the mixes from the stickers. The patterns do the job without colour.

| State | Ground | Pattern |
|---|---|---|
| Wet | `#2B86DC` | Drops |
| Cold | `#CFEFFF` | Snowflakes |
| Hot | `#F24A22` | Flames |
| Zappy | `#FFC21C` | Flashes |
| Floaty | `#5FD8B4` | Bubbles |
| Bonked | `#FF7FA8` | Stars |

| File in `icons` | Mix | What you see |
|---|---|---|
| `popsicle` | Wet + cold | The game's own [ice pop](../endless/ice-pop), Tropical flavour, with a bigger face and a shorter stick. Someone has already taken a bite |
| `geyser` | Wet + hot | Sitting on top of the steam, legs in the air |
| `conga-shock` | Wet + zappy | Three in a line, and the shock hops from head to head |
| `bubble-trouble` | Wet + floaty | A nice big bubble, and a sea urchin |
| `belly-flop` | Wet + bonked | Flat as a board, with a splash like a crown |
| `ice-crack` | Cold + hot | Bursting out of the block, cubes everywhere |
| `brain-freeze` | Cold + zappy | His top knot in a block of ice, stars around it |
| `hail-yes` | Cold + floaty | He is the cloud now, and he loves it |
| `curling` | Cold + bonked | He lies on the stone, the handle sticks out of him |
| `popcorn` | Hot + zappy | Popping out of the bucket |
| `hot-air-balloon` | Hot + floaty | His shorts have become the balloon |
| `hot-potato` | Hot + bonked | In foil, with butter, between two oven mitts |
| `thundercloud` | Zappy + floaty | The angry cloud and what it thinks of her |
| `magnetic-personality` | Zappy + bonked | All six surfers in one ball |
| `home-run` | Floaty + bonked | A crack of the bat |

## For the game

- **Beside the big name.** Only the biggest reaction nearby gets its name on screen. The sticker belongs left of it, about 190 px high at 1080p, in the place of the trick calls, and pops in with the name. The picture above is a mock-up, not the game.
- **On the swap screen.** "Which reactions does the new piece open?" can show these at 58 px or more.
- **In the album.** Not decided yet. The album has 24 places for super weapons and merged towers. Suggestion: a page of its own that fills up the first time each reaction happens.
- **F1 menu, Endless page:** "Set off a reaction on the surfers ahead" should show the sticker too, so all fifteen can be checked without playing for them.
- File names are the reactions' names in small letters with dashes.
- `../icons/source/to_screens.py` doesn't know this folder yet. Add `'reaction-stickers/icons'` to its list when the screens need them.

## Weak spots

- At 58 px the disc and the big shape carry it. The faces don't, and Conga Shock and Magnetic Personality are the busiest.
- The surfers are the six from the coast, on every map.
- Popsicle always shows the Tropical flavour, also when the pop in the game is Melon or Lagoon.

## Make them again

Needs Python with `bpy` 5.3.1, Pillow and NumPy. The surfers, the ice pop, the building kit and the light come from the sibling folders, which are only read.

```sh
cd source
SPP=48 python stickers.py                  # ../work/raw. ONLY="popcorn curling" for some, PX=360 SPP=8 for a quick look, THREADS=2
python finish.py                           # disc, grade and edge -> ../icons
python overview.py
```

`people.py` poses the crowd surfers for a still and gives them faces the game's models don't have: five mouths, wide, shut, happy and dizzy eyes, and worried brows. It can be used for other pictures too. `stickers.py` has one function per sticker. `finish.py` has the six states and which two belong to which sticker.
