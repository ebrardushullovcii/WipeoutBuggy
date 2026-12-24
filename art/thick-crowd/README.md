# Weapons in a thick crowd

A patch for `perf-all`, on top of [physics-waits](../physics-waits/README.md). It's about the case from the PC: a late wave on the coast with 614 surfers, up to 193 of them around the car.

```
git -c core.autocrlf=false apply --3way --ignore-whitespace art/physics-waits/physics-waits.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace art/thick-crowd/thick-crowd.patch
```

The patch leaves out the long line in `docs/how-to-run.md`. Please add there, after "parallel crowd,": "hits that hop on only looking for as many as they need, how many of their little balls fly at once, tornadoes hitting one after the other,". And in the row about the speed test: "a late wave with 0 to 400 surfers around the car".

## What was wrong

In `perf-all`, the crowd itself is no longer the problem. Walking and making room cost 0.07 ms with nobody at the car and 0.09 ms with 400. The hits are:

1. **Every hit made a list of everybody within 7 m.** With the effect Bounce, a hit hops on to 1 to 3 others. To find those, the game first collected everybody close. A tornado in a thick crowd hits 200 surfers in one picture, so that's 200 lists of 200. This grows with the square.
2. **Several tornadoes hit in the very same picture.** Up to 4,000 hits in one picture came from the Sharknado alone.
3. **Every second hop threw a ball with two more behind it.** That made up to 18,500 balls at once, and the graphics card has to draw them all.

## What it does now

| Change | Line in F1, "What costs speed" | Can you see it? |
|---|---|---|
| A hit that hops on stops looking once it has enough. It finds the same ones as before | OPT: A hit that hops on only looks for as many as it needs | No |
| Several tornadoes hit one after the other within their half second. Each hits as often as before, give or take one | OPT: Tornadoes hit one after the other | Hardly |
| No new ball flies while 250 thrown things are in the air. The hits all still happen | OPT: Balls that fly from one hit surfer to the next, at most at once | In a thick crowd: fewer balls |

For tests: `-SpeedOff=QuickHops=1+StormTurns=1+HopBalls=1` brings back how it was.

## Measured in the cloud, without a graphics card

614 surfers, 30 towers, six super weapons, average of two runs each:

| Within 15 m of the car | | Before | Now |
|---|---|---|---|
| 200 | Pictures a second | 334 | 403 |
| | Slowest 1% | 188 | 222 |
| 400 | Pictures a second | 296 | 392 |
| | Slowest 1% | 135 | 203 |
| | Weapons, slowest 1% | 3.3 ms | 1.0 ms |
| | Drawing thrown things | 0.76 ms | 0.08 ms |

With 100 around the car, the runs differ too much from each other to say. The card's gain isn't in here, and with thousands of balls less it may be the bigger one.

18 robot rounds of 10 minutes, 9 seeds both ways: no crash, and no difference beyond chance (wave 14.4 and 14.4, kills 2,075 and 2,062, water lost 201 and 169, car health lost 69 and 49).

## The new test

`-SpeedTest=packed`, or F1, "Speed test", "Run the late wave with 0 to 400 surfers around the car". Few surfers die in it, so the weapons hit more of them than in a real wave. More in [docs/speed-test.md](../../docs/speed-test.md) once the patch is in.

## Please check on the PC

1. `-SpeedTest=packed` once as it is and once with the `-SpeedOff` line above.
2. The same coast wave that ran at 44 pictures a second in `after`, now in `perf-all`.
3. A picture pair of the balls: `-SpeedTest=packed_200 -SpeedCompare=HopBalls -SpeedShots=<folder>`. The cloud has no graphics card and couldn't take it. If 250 look too few, F1 has the old way back.

## Not solved

With the effect Chain reaction, a thick crowd blows itself up: up to 126 surfers beaten in one picture, 0.5 to 1 ms here. After that, hundreds of beaten surfers lie around for some seconds and cost time to move and draw.
