# Moments: photograph any point of a round in the real game

For a race captured with F3, use [the Problems page in F1](play-log.md#reopening-a-race). The instructions below cover defense rounds.

**Built by agents, 23 December 2026. Checked with a stand-in compiler, but not compiled in Unreal yet, and nobody has seen it run.**

A moment is a saved round that also knows where the car and every surfer are. A simulation, a robot round or the game itself writes it as a small `.json` file. The game can open that file, play a few seconds and take a picture.

## Take the pictures

```
UnrealEditor-Cmd.exe WipeoutBuggy.uproject -game -windowed -ResX=1920 -ResY=1080 -RenderOffscreen -nosound -unattended -benchmark -UseFixedTimeStep -FPS=30 -RoundTest=mixed -RoundTag=look -RoundFrom=C:\moments
```

| Switch | What it does |
|---|---|
| `-RoundFrom=file or folder` | The moment to open, or a folder full of them. The game opens each one's map by itself |
| `-RoundTest=mixed`, `car`, `tower` or `idle` | Who plays on from there. `idle` leaves the car alone |
| `-MomentAfter=1.5+10` | A picture after 1.5 and after 10 seconds. Without it, the moment's own `after` counts |
| `-MomentView=car` or `above` | Only one of the two pictures. Without it, there's one from behind the car and one from above |
| `-RoundMoments` | Plays on to the end of the round and takes its usual pictures on the way |

Pictures land in `Saved/RoundTests/shots`, and `Saved/RoundTests/look.json` lists them with everything about that moment. Beside each picture is a `.json` with the exact moment, so you can open that one again. A file that can't be opened gets a row in the report that says why.

A player's own `Round.json` works too. Their waiting round and their profile stay as they are.

## What's in a file

```json
{ "version": 1, "round": { "map": "Coast", "difficulty": "Medium", "...": "as in Round.json",
  "wave": 6, "xp": 420, "tank": 510,
  "moment": {
    "what": "leak in wave 7", "after": 1.5, "fights": true, "seconds": 38,
    "car": { "x": 1200, "y": -3400, "yaw": 90, "speed": 14, "boost": 0.4 },
    "surfers": [ { "kind": "Surfer", "road": 0, "along": 212, "off": 80, "health": 14 } ],
    "queue": [ { "in": 4, "kind": "SurfVan", "count": 2, "road": 1 } ] } } }
```

The part around `moment` is the same as in [a saved round](round-save.md). `wave` is the last wave that was cleared, so 6 means wave 7 is on.

Everything inside `moment` is optional:

| Field | Meaning |
|---|---|
| `what` | A word or two about why it's worth a look |
| `after` | Seconds until the picture. Without it: 1.5 with surfers in the file, otherwise 25 |
| `fights`, `seconds` | Whether the wave is on, and for how long already |
| `rush` | Seconds until the wave's last big push. 0 once it has begun |
| `car` | `x`, `y`, `z` in Unreal centimeters, `yaw` in degrees, `speed` in m/s, `boost` from 0 to 1. Without `z` it stands on the ground |
| `surfers` | Up to 1,600. Either `road` (the first is 0), `along` in meters and `off` in centimeters to the side, or `x`, `y`, `z`. Then `kind` as in `enemies.csv`, `health`, `most` |
| `queue` | Who still comes: `in` seconds, `kind`, `count`, `road`. Without it, the wave's own groups come, minus those that are already due |

**Easiest for a simulation:** give `wave`, towers and weapons, set `fights` to true, leave out `seconds`, `surfers` and `queue`, and say in `after` how many seconds into the wave the picture should be. Then the game plays that wave from its start and fills it by itself.

**`sim/moments.mjs` writes such files** from simulated rounds, each with a drawing from above beside it: the biggest crowds, the first time a normal crowd reaches the tank, the bosses, and the end of a lost round. `node sim/moments.mjs <folder> 3 average`.

## What a report can repeat

The game also writes the car's pose and speed in the air, surf and boss actions, chain membership, special enemy jobs, map events and the progress of tower shots such as cannonballs and snowballs. The game restores its random streams after building the actors. Older reports still work with the information they have.

A report is a place to try a fight again. It does not record later controls, sound, every special effect or the renderer's last few frames. The [harness](harness.md) can compare the next minute with the same inputs. Playing a report still earns no rewards and never replaces the player's own round.

## In the code

`Moments.h` reads, writes, takes and starts them. `FRoundSave::Snap` and `LoadOther` do the work, and `RoundTest.cpp` has the switches.
