# Surfers and towers take turns

A patch for the `perf-all` branch, on top of the 60 steps a second (PR 202). An eighth of the surfers and towers thinks at a time, so no picture has to carry everybody. Each of them still thinks 60 times a second.

It's **off at first**. Turn it on in F1 under "Speed test" with "Surfers and towers take turns", or start the game with `-FightSpread=1`.

Apply it with:

```
git -c core.autocrlf=false apply --3way --ignore-whitespace art/take-turns/take-turns.patch
```

## What works

- It compiles on Linux, on `perf-all` 77ebd63, and the speed test with 700 surfers runs through.
- Measured in the cloud without a graphics card, 700 surfers, at 144 pictures a second (`-benchmark -UseFixedTimeStep -FPS=144`): surfers walking and towers aiming take 0.62 ms in each picture. Without turns it's 0.42 ms on average, but that comes in lumps of about 1.0 ms in every second or third picture. So the slowest pictures should get about 0.4 ms faster, and the average 0.2 ms slower.
- At 110 pictures a second it's 0.72 ms in each picture, against lumps of about 1.2 ms.

The size of the lumps is calculated from the average and not measured directly.

- 32 robot rounds of up to 15 minutes, 16 with it and 16 without on the same seeds, on Coast, Dam and Redwater at a fixed 144 pictures a second. No crash, failed check or error in any log. No difference beyond chance (paired t-test):

| Average per round | Without | With | t |
|---|---|---|---|
| Last wave | 17.9 | 18.9 | 1.71 |
| Rounds lost | 5 | 6 | |
| Kills | 4,396 | 4,800 | 1.47 |
| XP | 8,553 | 9,397 | 1.72 |
| Water lost | 399 | 440 | 0.36 |
| Car health lost | 133 | 157 | 1.05 |
| Damage by towers | 257,000 | 281,000 | 1.08 |

A real difference would need a t of about 2.1. Waves, kills and XP all lean the same way though, about 5 to 10% more with it, so a small effect can't be ruled out.

## What's next

1. **Measure it on the PC**, with and without: `-SpeedTest=crowd_700 -FightSpread=1` and `-FightSpread=0`. Compare the slowest 1%. If that doesn't get better, leave it off.
2. **Look at it on a real screen**, above all at beams and water jets, which now glide in eight groups.
3. The extra 0.2 ms comes from looking at the whole crowd in every picture instead of every second or third one. Refilling the crowd's squares less often didn't help.
