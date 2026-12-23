# The dam's finale: how to put it into the game

King Kelvin drinks the lake in four gulps while his wave grows behind him, comes down that wave in wave 15, and then either you ride his golden board or he wins. The story is in [art/map-dam/finale.md](../art/map-dam/finale.md), the postcards are in [art/map-dam/postcards/README.md](../art/map-dam/postcards/README.md), and the last ride is in [art/map-dam/pieces/last-ride/README.md](../art/map-dam/pieces/last-ride/README.md).

**This code has never been compiled.** It was written without Unreal at hand. A normal compiler read every new file together with the game's real headers, but the engine was only a hand-written stand-in for that, so expect a few things to fix in the first build. The models were exported and baked for real in the cloud. The step that brings them into Unreal, `build_finale.py`, has never run.

## What's new

| File | What's in it |
|---|---|
| `DamFinale.h`, `DamFinale.cpp` | The falling lake, the growing wave, King Kelvin's entrance, the two floods, the old bosses |
| `FinaleEnd.cpp` | Both endings, the last ride, the bursting dam, the photo |
| `FinaleWave.cpp` | The big wave and its foam |
| `FinaleScreen.h`, `FinaleScreen.cpp` | The arrow to the king, white foam, postcards, your results |
| `FinalePlan.h`, `FinalePlan.cpp` | Reads the tables |
| `FinalePage.cpp` | The F1 page "Dam finale" |
| `WaterSkin.h`, `WaterSkin.cpp` | Cars that surf on water, on every map, and the F1 page "Surfing" |
| `Import-Finale.ps1`, `export_finale.py`, `bake_finale.py`, `build_finale.py` | Import of the art and sounds |
| `data/finale*.csv` | Every number, place and second |

Three files that nobody else was working on got small additions. Nothing changes for whoever used them before:

- `Sea` can rise and fall with `SetLevel`, and its shoreline follows.
- `SoundBoard` plays any sound from `sounds.csv` by its name, and `king_burp#2` is its second version. It can hush the round's music.
- `PropArt` can read another list than `props.json`.

## Hook it in

Nothing has to be placed in a level. The finale appears by itself on the giant dam, and the surfing water on every map. Four lines go into files that others are editing, so they're in a patch, made on top of `2e9cc28`:

```
git apply --3way docs/finale/hooks.patch
```

By hand, in `Game/Source/WipeoutBuggy`:

| File | Where | Line | Without it |
|---|---|---|---|
| `BuggyPawn.cpp`, with `#include "WaterSkin.h"` | `Tick`, right after `State = Sim.State;`, still inside the lock | `if (Map) Sim.WaterLevel = AWaterSkin::LevelFor(*Map);` | The car thinks the lake is always full |
| `MenuScreens.cpp`, with `#include "DamFinale.h"` | `Watch`, in the condition that opens `EMenu::Result` | `&& !ADamFinale::HoldsResults(World)` | The results come after 1.6 seconds and end the ending |
| `RoundGame.cpp`, with `#include "DamFinale.h"` | `CanBuild`, end of the last line | `&& ADamFinale::IsDry(*this, SiteIndex)` | You can build under water |
| `Crowd.cpp`, with `#include "DamFinale.h"` | `Draw`, right after `FVector At = S.Pos;` and before the comment about clips that turn around the middle | `if (!S.Info->bBoss) At.Z = FMath::Max(At.Z, ADamFinale::FloodZ);` | Surfers walk under the flood |

**The first two are needed.** If the first one has to wait, set `AWaterSkin::Mode` to 0 in `WaterSkin.h`, or cars on water behave strangely.

Once towers can go nearly anywhere, `Map->WaterLevel` is always the height of the lake right now, so "not in water" only has to compare with that.

### The art

The PC needs no Blender. Everything is exported and baked in one file, `finale-baked.zip` (69 MB). It's in the Library of the project on claude.ai, folder `finale`.

```
.\Build.ps1
.\Import-Art.ps1                                # only if it never ran before
.\Import-Finale.ps1 -Baked C:\path\to\finale-baked.zip
```

It has to end with `WB: OK finale`. Without the art the game still starts, but you see nothing of the finale except the lake.

If the models change, make the file again on the Mac or in the cloud, and zip the folder `baked`:

```
blender -b --factory-startup -P Game/Tools/export_finale.py -- art out/glb
python Game/Tools/bake_finale.py out/glb out/baked
```

### By hand, not in the patch

- **A hole in the water for the Plughole.** Its whirl hangs in the lake, but the lake's own surface still covers its middle. The water's material needs a hole of about 30 m around map point 188, 238 while it turns.
- **`build_content.py`** gives some materials the height of the sea as a fixed number, for wet sand and the light under water. On the dam that should follow `Map->WaterLevel`.
- **XP and chests** that lie on the ground should float at the height of the lake during a flood.

## How it goes

| When | What happens |
|---|---|
| After waves 3, 6, 10 | He takes a sip. Within 14 seconds the lake falls 5 m, his wave at the horizon grows, and the next road opens with its tower squares |
| Before wave 15 | He stands on his wave, tiny, and waves at you |
| Wave 15 | He rides down, dives into the last pool, shoots out and drinks it dry. After about 15 seconds he's on his road and is the same boss as before |
| Below 66% and 33% of his health | The lake comes back for 12 seconds. Every car surfs then, however slow |
| 40, 60, 80 and 100 seconds in | One old boss after the other comes back with 30% health |
| He's beaten | You win, whoever is left. Slow motion, foam, the last ride with 6 rings and 6 passengers, the bursting dam, a photo of right now as a postcard, and your results on its back |
| The tank bursts in wave 15 | He drinks it, his wave swallows everything, and you get his postcard. After that come the usual results |

During the ride your keys move the board sideways, and in the air they flip it. You can't fail it. The first time, skipping takes a held key. After your first win on the dam one press is enough.

## Test it

F1 on the giant dam, page **Dam finale**. Each line in the first half jumps to one step, and the line on top says where the finale is.

1. **Start the coast first.** A normal round has to feel like before, except that a fast car now surfs. Page **Surfing** switches that off.
2. **Drive into water fast, slowly, and brake while you surf.** The board unfolds at 9 m/s, and below 7 the car sinks. It must not bounce, spin or hang in the air.
3. **"The lake falls", all three.** The shoreline follows, the car drives where water was, and squares open. Watch the frame time: the shoreline is found on another thread, five times a second at most.
4. **"Start the last wave".** The king's way down should end in the pool, and he should walk on from the same spot where the crowd takes over.
5. **"The king on his road with 60%", then hit him.** The flood lifts the car gently and sets it down again.
6. **"You win, from the last hit"** once from start to end, with every car. Then from each single moment.
7. **"He wins"**, also all three.
8. **After each ending:** endless, garage and main menu work, the camera is yours again, the sounds are back, and the points have gone up once and not twice.
9. **Windows other than 16 to 9**, and a gamepad, on the postcard and its three buttons.

**Look here first if something is wrong:**

- The photo comes from `UGameViewportClient::OnScreenshotCaptured`. With HDR turned on, some engine versions never call it (Epic's UE-354875). Then the frame shows the running game instead of a photo.
- The visible parts of the car are hung on the golden board for the ride and put back afterwards, in `TakeSeat` and `LeaveSeat`.
- The win is made by taking everybody else out of the crowd for one check and putting them back, in `WinRound`.

## Decided while writing

None of these are ebrar's own choices. All are in `data/finale.csv` or F1.

- **Rounds with fewer waves** drain the lake at the same share of the round.
- **Losing in an earlier wave** has no long ending. Far away somebody cheers, his wave grows a little, and the usual results come. A wrecked car also gets no long ending.
- **Each ring and each passenger is worth 5 garage points.**
- **Cars surf from 9 m/s on, on all water.** They slide there like on any water, because the driving model still sees water.
- **The old bosses have a table of their own,** `finale_bosses.csv`, because `waves.csv` can't say "with 30% health".
- **In endless** the lake is empty and Kelvin sits in his puddle and waves.

## Known gaps

- A sixth passenger counts but isn't drawn on the monster truck and the ice cream truck, because the first seat has no room there.
- The golden board seems to float a little above the water in its first two seconds.
- Wet ground doesn't dry slowly, and the sign at the drain doesn't hide.
- `dam_bursts` isn't cut off at the click of the camera, it plays on.
- The dam's own music layers and background sound aren't used yet.
