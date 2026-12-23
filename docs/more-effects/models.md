# Five more effects: what to draw and model

What they do is in [more-effects.md](../more-effects.md). Only the number 20 comes from the owner, the rest is our suggestion.

**Two jobs that don't depend on each other.** The icons come first, because the loot screen can't show an effect without one.

## Job 1 · Five icons

**The example is [`art/icons`](../../art/icons/README.md):** 512 × 512 PNG, transparent, same light, camera and navy and white edge. Add five functions to `art/icons/source/effects.py`, render, then run `finish.py`, `look.py`, `to_screens.py` and `overview.py`.

**The rule of the icons: weapons have eyes. Effects are things with a gag and never do.** So no faces, not even on the hot dog.

| File | What you see | What it must not look like |
|---|---|---|
| `wet-socks.png` | Two striped socks on a clothesline with one peg. They drip so much that a small puddle has formed, with a tiny rubber ring floating in it | The flip-flop of bounce |
| `grudge.png` | A spiral notepad with tally marks in red pencil, pressed so hard that the paper has torn. The pencil has been chewed through and mended with a plaster | A shopping list |
| `show-off.png` | A judge's card on a stick: 6.5. The stick is held up by a chrome trophy cup that is much too big for it | The jury bench at the Leap of Shame, which has gulls |
| `snacks.png` | A hot dog in a bun, with a tiny wrench stuck in it instead of a cocktail stick. The mustard is a zigzag | The sausages of chain reaction. So: one, in a bun, no fuse |
| `cactus-hug.png` | A round cactus in a pot, arms wide open. HUGS on the pot. One plaster on the only spine that's bent | The cactus plants on Redwater, so make it round and with a pot |

**Check:** each has to be clear at 58 px on navy and on grass, and in gray. `look.py` makes that picture. Put all 20 effects side by side once.

**Deliver:** the five pictures, the code and an updated `overview.jpg` and table in `art/icons/README.md`.

## Job 2 · The aerial and its charms

**New folder `art/effect-charms`**, one `.blend`, built from scripts.

**The aerial:** a thin, bent car aerial, **1.6 m** long and 4 cm thick at the bottom, with a tennis ball on the tip. Six small hooks from 0.5 m up, taking turns left and right, at least 0.18 m apart. It has **5 bones in a chain**, so it can whip.

| Object | Size | Notes |
|---|---|---|
| `Aerial` | 1.6 m | Origin at the foot. Six empties `Hook_1` to `Hook_6`, the lowest first. They follow the bone they sit on |
| `Charm_WetSocks` | 0.32 m | Two socks, each on its own bone, so they flap |
| `Charm_Grudge` | 0.26 m | The notepad opens and closes with the wind. One bone for the cover |
| `Charm_ShowOff` | 0.28 m | The card, 6.5 on both sides |
| `Charm_Snacks` | 0.30 m | The hot dog, tied like a parcel |
| `Charm_CactusHug` | 0.28 m | Arms open, pot below |
| `Pickup_HotDog` | 0.9 m | What lies on the ground after a surfer. Bigger, with a white edge to its paper tray so you see it on sand and on grass |
| `Sock` | Fits the foot of the crowd's surfer | For wet enemies, a left and a right one |
| `Note_KickMe` | 0.35 m | A yellow note, KICK ME, slightly bent. Pivot at the top edge |

- **Charms:** origin at the string's upper end, hanging down along −Z. At most 700 triangles each, 250 in the second version. Level 1 is drawn at 0.8, level 2 at 1.0 and level 3 at 1.3 times the size, so leave room for that between the hooks.
- **Clips:** `Aerial_Idle` as a loop, `Aerial_Drive` as a loop bent backwards, `Aerial_Land` once. 30 fps, frame 1 is the first, loops end on a copy of their first frame.
- **One material and one 1024 picture** for everything together.
- **One place for each of the six cars,** in `places.json` like the lists in `art/car-places`: position, turn and size. **Test it with `art/car-places/source`** against all 41 weapon parts on all their places and against all ten drivers, and against the Golden Duck's pole in `art/finds/duck-places.json`. Try the back corner on the driver's far side first. If no spot is free on a car, say so and make the aerial shorter there instead of moving weapons.
- **The motorcycle** draws parts at 0.62 times the size, so the aerial as well.
- **Keep the view free:** it stands behind the driver, not in front of the windshield, and must not cover the middle of the picture in the chase camera.

**Deliver:** the `.blend`, scripts, `places.json`, a README with sizes, hooks and clips, a picture of all charms close up, and a picture of each car with six weapons and six charms.
