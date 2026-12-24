# The animals on the maps

Vultures and tumbleweeds live in the desert, herons and beavers at the dam. The coast keeps its seagulls. What each animal does comes from [the models' own page](../art/wildlife/README.md). This page says how it works in the game.

**State:** the code is written but has never been compiled or played. Its movement ran for ten simulated minutes on two made-up landscapes, outside of Unreal.

## What they do

All of them notice the car, and all of them get away. Nobody gets hurt, they can't be shot, and they give no XP.

| Animal | What it does | When the car comes |
|---|---|---|
| Vulture | Sits on high rocks and looks around | Is sure it's the first wave. Puts on his mask and snorkel and takes off |
| Heron | Stands beside the reeds | Gets a fright and pretends to be a reed. Holds out until the car is really close. If it stays away, he goes on as if nothing had happened |
| Beaver | Gnaws at a log near the water and looks over to the dam | Slaps his tail, runs and dives in, then swims away with the log as a kickboard |
| Tumbleweed | Rolls with the wind and rests | One in four has a gopher inside, who peeks out and runs off with it. Hit any of them and it flies off |

- **Without the car,** birds move to another place now and then, and the wind turns slowly.
- **The fight** startles them as well: surfers who come close, and loud weapons once the line below is hooked in.
- **Quick cars** make them hurry, so the joke still fits in. If there's no time left, they skip it. Whoever would still be in the way steps aside.
- **When the lake sinks,** the beavers move down to the new shore while nobody is looking.

## Choices agents made

- **Only a few at a time:** 9 vultures, 16 tumbleweeds, 9 herons and 6 beavers. Whoever is left far behind turns up again near the car, out of sight. That feels like many and costs little.
- **No new sounds,** because there are none for them yet. Only the beaver's dive splashes.
- **A tumbleweed doesn't slow the car.** It's a joke, not an obstacle.
- **They have no collision,** so weapons, towers and surfers don't notice them.

## Numbers

One row per animal in [`data/wildlife.csv`](../data/wildlife.csv). "New animals" in the F1 menu reads the file again.

| Columns | Meaning |
|---|---|
| `Map`, `Count` | Where it lives, and how many are alive at once |
| `NoticeMetres`, `NoticeSeconds` | It notices a car this close, or one that would be there that soon |
| `FleeMetres`, `FleeSeconds` | The same for leaving at once. Surfers count from `FleeMetres` on |
| `CalmSeconds` | How long the car must stay away before it calms down |
| `ClearMetres` | It steps aside when the car is this close. A tumbleweed gets hit |
| `Speed`, `FastSpeed` | Metres a second: flying, running or rolling, and the gopher's dash. For a beaver, `FastSpeed` is swimming |
| `LoopMetres` | How far one round of the run or roll goes, so nothing slides |
| `HeightLeast`, `HeightMost` | How high birds fly above the ground |
| `AwaySeconds…`, `RestSeconds…` | How long it stays away, and how long it rests |
| `SizeLeast`, `SizeMost` | Smallest and biggest |
| `GopherShare` | How many tumbleweeds have a gopher, from 0 to 1 |
| `LookX`, `LookY` | What it looks at, in the metres of the map notes. 0, 0 means nothing |
| `DetailMetres1` to `3`, `SeenMetres` | Where the simpler models begin, and how far away it lives at most |

## Putting it into the game

1. Run `.\Build.ps1`, and `.\Import-Wildlife.ps1` in `Game\Tools` once. It needs an art import from before.
2. Nothing has to place the animals. They come into every level by themselves, and without their models they stay away and say so in the log.
3. One hook is left, for loud weapons. In `RoundGame.cpp`, add `#include "Wildlife.h"`, and this as the last line of `ARoundGame::Noise`, after the one for the seagulls:

```cpp
	if (const float* Reach = Loud.Find(Sound)) for (TActorIterator<AWildlife> A(GetWorld()); A; ++A) A->Scare(At, *Reach * 100.f);
```

## What to test

- **The import:** the log says `WB: OK wildlife`, and "Show every move" on the Animals page goes through every move of all four without a twisted body.
- **Feet on the ground:** vultures on rocks, herons beside reeds, beavers at the shore. Nobody on a road, a tower square or inside a rock.
- **Driving at each of them,** slowly and at full speed. The car must never go through one.
- **Tumbleweeds** roll without sliding, bounce off rocks and fly off when they're hit.
- **The dive** ends in the water with a splash, also after the lake has sunk.
- **Nobody appears or vanishes in plain sight.**
- **The cost:** compare the frame time with the animals on and off, with hundreds of surfers around.

## The code

`Wildlife.h/.cpp` is the behavior, `WildArt.h/.cpp` draws the models, `WildlifePage.cpp` is the F1 page. One actor moves all animals. The models are instances bent by a small picture of bone movements, like the surfers, with four levels of detail.
