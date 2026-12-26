# Water that rises and falls: how to put it into the game

The storm tide covers the coast's beach in wave 21, and the flood fills Redwater in wave 17. Surfers swim, cars surf, ships and buckets float, and afterwards everything is as it was. The stories are in [the storm tide's README](../art/map-coast/pieces/storm-tide/README.md) and in [the drop's README](../art/map-redwater/pieces/the-drop/README.md).

**This code has never been compiled.** It was written without Unreal at hand. See [what was checked](#what-was-checked) for what that means.

It needs [the dam's finale](finale-code.md) (PR 117) first. That one brought the sea that can change its height and the cars that surf on all water. This uses both and builds nothing twice. On the dam, the finale alone still moves the lake.

## What's new

| File | What's in it |
|---|---|
| `WaterClock.h` | When the water comes and goes. Only arithmetic, no engine |
| `MovingWater.h`, `MovingWater.cpp` | Moves the water, holds the surfers back, lets things float, keeps the car's reset points dry, the hole for the Plughole, and the F1 page "Moving water" |
| `data/map_events.csv` | Wave, height, seconds and sounds of the storm tide and the flood. Rows with `Show` as their `Kind` belong to [the newer maps](map-tricks.md) |
| `data/floating_things.csv` | Which pieces of the map float, and how deep they lie in the water |

Nothing has to be placed in a level. Redwater has no sea of its own, so it gets one by itself when the map starts. It lies 7 m below the ground and is hidden until the flood.

## Hook it in

The code and materials are in `next`. These files control how the game responds to rising water.

| File | What it does | Without it |
|---|---|---|
| `Crowd` | Surfers and geese swim | They walk along the bottom, under water |
| `BuggyPawn` | The car forgets safe spots that are under water, or soon will be | A reset can put you into the sea |
| `Arsenal` | Things that fall or get thrown land on the water | They land on the bottom |
| `LootField`, `RoundGame` | Chests and XP float, and sink back afterwards | They lie on the bottom |
| `Birds` | Gulls leave places that drown, and ships that rock | They sit under water or in the air |
| `FinaleEnd` | Opens the hole in the lake for the Plughole | The lake covers the middle of the whirl, as before |
| `Sea` | A river stops flowing once it has drowned | Its current stays visible in the storm tide |
| `DefaultGame.ini` | Packs the water for every map | Redwater's flood can be missing in a finished build |

To rebuild the water material and the wet edge on rocks, run the following command.

```
.\Import-Art.ps1 -Only look
```

That also builds the map's level again. Until then the game runs, but the water has no hole, and the wet edge stays at its old height.

## How it goes

| | Storm tide | Redwater's flood |
|---|---|---|
| Wave | 21, in endless also 31, 36, 41 and so on | 17, in endless also 31, 36, 41 and so on |
| Height | 6 m | 4.7 m |
| Starts after the last wave ended | 2 s | 3 s |
| Is up after | 14 s | 17 s |
| New surfers leave their start from | 14 s | 18 s |
| Falls after its wave is beaten | 3 s later, for 10 s | 1 s later, for 10 s |

- **Rounds with 5 waves** have neither.
- **A pause stops the water**, because it follows the round's clock. If the wave starts before the water is up, the water doesn't hurry, and the surfers wait for it. With [nonstop waves](nonstop-waves.md) that's what always happens.
- **Losing or starting over** puts everything back at once.
- **Resets:** while the water is high, only reset points above it count. They're all back afterwards.

## The flood's edge

Where the sea meets a beach, a thin line of solid foam closes it off. On Redwater's slopes that line was as straight and hard as chalk, so the flood ends differently: the foam reaches farther out, turns into lace and thins away before the dry ground, with a ragged outline.

- **Only seas with `bFlood` do this**, which is Redwater's. The coast, its storm tide, the dam and the races look as before.
- **F1, "Soft foam at the edge of Redwater's flood"** makes it wider or narrower. 0 brings the old line back.
- **It's in the water material** (`Soft` in `sea_look.hlsl`), so `M_Sea` has to be built again with `-Only look`. Until then the old line stays, and nothing else breaks.

## What the new ground says

Measured on the walking grids that are on `main` since 23 December. "Can be walked" means at most 0.9 m of water and a way to the tank.

| | Coast at 6 m | Redwater at 4.7 m |
|---|---|---|
| Ground that can be walked before | 47.2% | 98.6% |
| Ground that can be walked in the flood | 23.5% | 42.1% |
| Tower squares under water | none of 35, the lowest is 1.5 m above it | 7 and 8 of 35, by 0.5 m, as planned |
| Tower squares you can still get to | all | all |
| Where surfers swim | the first 112, 38, 29 and 26 m of roads 1 to 4 | nowhere on the roads, they wade up to 0.9 m |
| Chest spots under water, where chests float | 1, 2, 3, 4 and 6 | 4, 6 and 12 |

In Redwater, 1.3 hectares of shallow or dry ground turn into islands. None of it has a road or a tower square.

## Test it

F1, page **Moving water**.

1. **On the coast, "Storm tide or flood now", then "Let it fall now".** The shoreline follows, the ships rise, and all is as before at the end. Watch the frame time.
2. **Surfers in the water:** drop some in with the Round page. They swim at the surface and don't jump when it comes and goes.
3. **Drive in, fast and slowly,** and press reset while the water is up. You should land on dry ground.
4. **A real round:** page Round, skip to wave 10, win it and wait. Then once with an early start, and once with a pause in the middle.
5. **The same in Redwater, wave 8.** Before the flood, no water may be visible anywhere. Look into the deepest hollows too.
6. **"A hole in the water ahead of you"** on the coast, then the Plughole on the dam's page.
7. **The dam's falling lake** has to be the same as before.

**Look here first if something is wrong:**

- **Things don't float:** the log has a line "Water: … things float here". The names in `floating_things.csv` come from the Blender files, and nobody has compared them with Unreal's names. They're compared from the start of the name.
- **Redwater has no water:** its sea uses `/Game/Art/Water/Sea`, the same as the coast.
- **The ground reaches below the sheet in Redwater:** the lowest ground is 6.9 m deep, the water rests at 7 m.

## For the shows

The cheese moon, the waves with surfers, the race boats, the drop on its tap, and the popcorn are in [water-shows.md](water-shows.md). They hang on to the water:

| `AMovingWater::Get(World)->` | What it says |
|---|---|
| `IsUp()` | The water is coming or there. False once its wave is beaten |
| `Seconds()` | Since it began to come, or since its wave was beaten. A pause stops it |
| `Passes(4.5f)` | True in the one frame that passes this second. For sounds and starts |
| `Metres()` | How high it is right now |

## Decided while writing

None of these are ebrar's own choices. All can be changed in the two tables or in F1.

- Surfers wade up to 0.9 m and swim in deeper water. Geese always swim on top.
- Surfers who start before the water is up wait at their start.
- In endless the water comes back every fifth wave.
- Bosses swim like everybody else.
- The hole for the Plughole is 42 m wide and 14 m deep, with a ring of foam around the whirl.

## What was checked

- **Whole rounds, without Unreal.** The real `MovingWater` and `Sea` files ran against a hand-written stand-in for the engine: both floods, early start, pause, defeat, a new round in the middle, endless, 5 waves, and every F1 line. That found two mistakes, which are fixed.
- **The shoreline** at 6 m agreed with the ground at every one of 12,663 places. Finding it takes 23 to 29 ms on a cloud machine, on another thread.
- **The patched files** show no new errors in a normal compiler with the same stand-in. It can't see mistakes that only Unreal's own headers would show.
- **The water's shader** compiles in a normal shader compiler. Unreal's own hasn't seen it.

**Not checked:** the build in Unreal, `build_content.py` with the changes, how anything looks, sounds or feels, and the frame time.

## Known gaps

- The ground doesn't stay wet after the water has gone.
- Towers on squares 7 and 8 in Redwater keep working while they stand in the water.
