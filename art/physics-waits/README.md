# Waits for the physics

A patch for `perf-all`. It takes away the long waits for the physics that `docs/speed-map.md` calls a killer of the slowest 1%, and two causes behind them.

```
git -c core.autocrlf=false apply --3way --ignore-whitespace art/physics-waits/physics-waits.patch
```

The patch leaves out `docs/how-to-run.md`, because its long line about "What costs speed" changes all the time. Please add there, after "parallel crowd,": "loose things lying still, pictures not waiting for the physics,". And after "garbage collection interval / between-wave cleanup": "and how long it waits before cleaning up again".

## What was wrong

1. **The whole game stood still for the physics.** The car is calculated 120 times a second on its own thread. Unreal doesn't go on with a picture before every step from the picture before is done. When other programs or the drawing keep all cores busy, the physics doesn't get its turn, and the game waits.
2. **Dozens of things rolled about for nothing.** Buckets, buoys and beach huts on Redwater (46) and lost umbrellas, clocks and chests on the dam (143) stand a few centimetres in the ground. At the start of a round, all of them got pushed out, jumped at up to 8 m/s and rolled for 10 to 20 seconds. A barrel on a slope on the coast never stopped. The speed tests measure right in that time.
3. **The game cleared its memory after every wave**, in one picture. It isn't physics, but it's by far the slowest picture in a whole robot round.

## What it does now

| Change | Line in F1, "What costs speed" | For tests |
|---|---|---|
| A picture no longer waits for the physics (`p.AsyncPhysicsBlockMode 2`) | OPT: Pictures don't wait for the physics | `-PhysicsNoWait=0/1` |
| Loose things lie still until something hits them. After a hit they fly and roll as before, and come to rest after about 6 seconds | OPT: Loose things lie still until something hits them | `-LooseRest=0/1` |
| Memory is cleared at the end of a wave only when the last time is 2 minutes ago | On the page "Engine & picture": "But only if the last time is this long ago" | |

All three are on at first. Tests with a fixed step (`-UseFixedTimeStep`) still wait for the physics unless they say `-PhysicsNoWait=1`, so they come out the same every time.

## Measured in the cloud, without a graphics card

700 surfers on Redwater, `-SpeedTest=crowd_700 -SpeedCsv`, average per picture and longest moment:

| | Before | Now |
|---|---|---|
| Physics on its own thread | 0.39 ms, longest 3.8 ms | 0.09 ms, longest 0.7 ms |
| Taking over its results (`SyncBodies`) | 0.26 ms, longest 1.4 ms | 0.08 ms, longest 0.3 ms |
| Whole picture | 2.9 ms, slowest 1% 5.5 ms | 2.5 ms, slowest 1% 4.1 ms |

With 4 other programs keeping all 4 cores busy, loose things at rest both times:

| | Waits | Doesn't wait |
|---|---|---|
| Longest wait for the physics | 5.2 ms | none |
| How far the car is off an even path, worst 1% of the pictures | 4.9 cm | 0.1 cm |

With 6 programs, before the loose things lay still, the longest wait was 10.7 ms.

Clearing the memory: 28 to 44 ms at the end of nearly every wave in a 7 minute round. That's with the editor, which holds more objects than a packaged game, so expect less on the PC.

## Does the game still play the same?

**Loose things at rest:** 48 robot rounds of 10 minutes, 24 with and 24 without, on the same maps and seeds:

| | Without | With |
|---|---|---|
| Wave reached | 14.7 | 14.9 |
| Kills | 2,107 | 2,182 |
| Water lost by the tank | 139 | 131 |
| XP | 5,403 | 5,477 |
| Speed of the car | 16.1 | 16.1 |

None of these differences is bigger than chance. No round was lost, and nothing crashed.

**Not waiting:** in real time, a round and a race at 144 fps give the car every one of its 120 steps per second, just like with the wait. That also holds with 6 other programs on all 4 cores, where the game ran at about 105 fps. Only while a level loads do both ways lose some.

In tests with a fixed step, which run faster than real time, steps do get lost and the cars get slower (139 instead of 119 seconds for a race). So never judge the game with `-UseFixedTimeStep -PhysicsNoWait=1`.

Only the dam was checked for things that hang in the air now. Redwater and the coast weren't.

## Please check on the PC

1. `-SpeedTest=crowd_700+merged_crowd -SpeedCsv` with `-PhysicsNoWait=1 -LooseRest=1` and with both at 0, each twice in turns. Compare the slowest 1%, `EventWait/EndPhysics` and `SyncBodies`. A video in the browser at the same time shows the difference best.
2. Drive into things on the dam and on Redwater. They should fly as before, and the car should feel the same.
3. Look at the play log's slowest moments with the reason "GC", to see how long clearing the memory takes in a packaged game.

## Good to know

- If the physics falls so far behind that more than 10 steps are waiting, Unreal leaves steps out, and the car is slower for that moment. That needs a picture of more than 50 ms.
- The speed test's crowd scene used to include the rolling things. Compare numbers from before and after this patch with `-LooseRest=0`.
