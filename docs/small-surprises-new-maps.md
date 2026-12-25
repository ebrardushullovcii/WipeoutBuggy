# Small surprises on the five new maps

Ten jokes of 10 to 18 seconds for the ship, the corn field, the airport, the ski valley and the moon, two per map. The sketches and model guides are in [art/small-surprises/new-maps](../art/small-surprises/new-maps/README.md). The rules are those of [the first six](more-surprises.md#six-small-surprises): won by reacting, a miss costs nothing, the fight goes on.

**Three of the ten are in the game's code: Crater Mice, Return to Sender and Soup to Go.** The other seven follow in the same way.

## What was tried, and what wasn't

- **Built** with Unreal 5.9 on Linux (Clang), without errors or warnings in these files. **Never compiled with Visual Studio.** The check for names that stop it (`hidden_names.py`) found nothing in them.
- **Played by the robot** without pictures, on the moon, the corn field and in the ski valley: each one started from the menu, once left alone and once with the car put where the arrow points, and each one coming by itself in its wave. A miss paid nothing and took nothing. A catch paid 10 XP per mouse, 40 XP for the cow and a quarter of the car's health for the soup. Each ended on time, and when its wave ended under it.
- **Nobody has seen any of it.** The cloud machine has no graphics card. All three ran as plain shapes there, because the models weren't imported on that machine. **The code that shows the models has never run.** Sizes, headings, heights and clip times come from the model guides and need a look on the PC.
- **No frame times were measured.**
- **The harness** compiles these files. It couldn't be linked or run, because `SharedSettings.cpp` and `SettingsTest.cpp` of `next` didn't compile there on 25 December.

## The three so far

| | Map | What happens | You win by | You get |
|---|---|---|---|---|
| **Crater Mice** | Moon | Three mice in space suits open holes near the car and look out of them in turns | Tapping a helmet with the car while the mouse is up | 10 XP per mouse |
| **Return to Sender** | Corn field | The UFO comes with its cow and lets her sink into a lit circle ahead of the car | Being in the circle when she is down at roof height. She bounces off the roof back into the saucer | 40 XP |
| **Soup to Go** | Ski valley | The rescue dog skis down the road ahead of the car with a mug of soup and drinks it | Pulling up beside him before the mug is empty | 25% of the car's full health |

Missed mice duck for good after 18 seconds. A missed cow lands, sits whoever stood in the circle down without hurting them, and is beamed back up. The dog keeps the leftovers.

None of them has a fixed place. Each one looks for free, level ground near the car when it starts, or for the open road closest to it. So a changed map can't break one, and no coordinates are in the code.

### Where the code differs from the model guides

The guides call their timings "proposed starting values". The code keeps what the owner was shown in the sketches and leaves the rest to the F1 menu:

- **Crater Mice:** the mice come up and duck in turns (2.6 s up, 1.4 s down) instead of all three staying up for 17 seconds, so "before it ducks" is true. `Mouse_Bonk` plays where the guide says.
- **Return to Sender:** the cow sinks once, over 5 seconds, instead of dipping three times. The saucer comes from the side and not from the first crop circle, and **the map's own UFO with its fixed cow stays where it is**: nothing hides it. On screen there are two saucers for 12 seconds. Hiding the map's one needs a way to hide one piece of the map, which this code doesn't have.
- **Soup to Go:** he skis at 11 m/s instead of 8, and turns round at the end of the road.

## Numbers

All in `data/surprises.csv`, at the end, and every one is a line in the F1 menu.

| Name | Value | |
|---|---:|---|
| `MiceSeconds`, `MiceCount`, `MiceXp` | 18, 3, 10 | How long, how many, XP each |
| `MiceUpSeconds`, `MiceDownSeconds` | 2.6, 1.4 | A mouse's turn up and down |
| `MiceTapMetres`, `MiceApartMetres` | 2.6, 14 | How close the car has to come, and from hole to hole |
| `CowSeconds`, `CowFallSeconds` | 12, 5 | All of it, and her way down |
| `CowHighMetres`, `CowCircleMetres`, `CowAwayMetres` | 12, 5, 35 | The saucer's height, the circle from middle to rim, how far ahead it appears |
| `CowXp` | 40 | |
| `SoupSeconds`, `SoupHeal` | 15, 0.25 | How long the soup lasts, and the share of full health |
| `SoupDogSpeed`, `SoupReachMetres`, `SoupLeadMetres` | 11, 3.5, 25 | His speed, how close you have to come, how far ahead he starts |

**The balance:** 30 XP, 40 XP or a quarter of the car's health, once in a round of 30 waves, and a second time when a map's second surprise is in. The soup is the only one that isn't XP. It heals a car that is still alive, and never above full.

## When they come

The clock of the first six runs them: the first of a map in wave 9, the second in wave 25, 15 seconds into the wave, shuffled per round (`SmallFirstWave`, `SmallSecondWave`, `SmallStartSeconds`). A map with only one so far gets it in wave 9.

**A wave with a boss or with the map's big event is left out**, and so is the time while that event runs. This is new in `ASurprises::IsQuietWave`, and it also holds for the runaway chest on the new maps. The big events are in waves 17 to 21 (`data/map_events.csv`), so with today's waves nothing meets.

## Models and plain shapes

Each of the three shows its models when they are imported, and plain shapes when they aren't: cubes, balls, cones and cylinders in the colours of the thing, enough to play and test it. The F1 menu says which it is, and can ask for shapes anyway.

**To import the models on the PC:**

1. Copy `crater-mice.glb`, `return-to-sender.glb` and `soup-to-go.glb` from their folders under `art/small-surprises/new-maps` into `Game\ArtCache\weapons\glb`.
2. `Game\Tools\Import-Weapons.ps1 -Step bake`, then `-Step import`. Their `PIECES` are in `bake_props.py`, as the guides give them. `verify.py` passed for all three.

| Piece | Clips the code plays |
|---|---|
| `CraterMouse`, `MouseBurrow` | `Mouse_Idle` while up, `Mouse_Bonk` once when tapped |
| `ReturnCow`, `ReturnSaucer`, `CowTarget` | `Cow_Float`, and `Cow_Bounce` on the roof and on the ground |
| `SoupSkier` | `Soup_Idle`, and `Soup_Serve` when the mug changes hands or is empty |

## What it costs

- **While none runs: nothing per picture.** The clock asks once per round which models exist. The four meshes for plain shapes are only made on a map whose surprise needs them, at the start of the round, with the material every map trick uses (`M_Puff`), and they are hidden and asleep while nothing is drawn.
- **While one runs:** a few instanced pieces. With models, at most six pieces of the prop art, which loads them early in the round like every other prop. With shapes, a few dozen instances in four draws.
- **Nothing is loaded when one starts.** No new material, no new shader, no new sound file: the 12 cues in `SurprisesCues.inl` use sounds the game has.

## F1 menu

Page **Small surprises: new maps**:

- Start each one now, on any map and in any wave. The line says when one is plain shapes.
- End the one that runs, and go to it.
- Plain shapes instead of the models, from the next start on.
- An arrow to the one that runs, and each one in the game or not.
- Every number from the table above.

The waves and the switch for all small surprises are on the page "Small surprises".

## Files

| File | What's in it |
|---|---|
| `SmallNewMaps.h`, `SmallNewMaps.cpp` | What the ten share: free ground near the car, whether the car is at a place, XP as stars around the car |
| `SmallShapes.h`, `SmallShapes.cpp` | The plain shapes |
| `SmallMoon.cpp`, `SmallCorn.cpp`, `SmallSki.cpp` | Crater Mice, Return to Sender, Soup to Go |
| `SmallNewMapsPage.cpp` | The F1 page |
| `SmallSurprises.h`, `SmallSurprises.cpp` | The clock now takes any number of surprises per map, asks for the models once per round, and runs the shapes |
| `Surprises.cpp` | Waves with a big event are left out. The arrow's text comes from the surprise |
| `SurprisesCues.inl`, `data/surprises.csv`, `Game/Tools/bake_props.py` | 12 cues, 18 numbers, 6 pieces |

## Adding the next one

1. A class in its map's file that derives from `FSmallNewSurprise`: `Map`, `Title`, `HasArt`, `Need`, `Start`, `Step`, `Draw`, `Stop`, `Points`.
2. `Start` looks for its place with `SmallNew::OpenGround` and ends with `Runs(Game, Place)`. `Draw` shows models when `bPlain` is false, and shapes from `Toys` otherwise.
3. A name in `ESmall`, a maker in the list in `SmallSurprises.cpp`, one more `true` in `On`.
4. Its numbers at the end of `data/surprises.csv`, its lines and its start line on the F1 page, its cues.
5. Its `PIECES` in `bake_props.py`.
