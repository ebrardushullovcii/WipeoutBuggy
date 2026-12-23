# Boss moves

What the bosses do besides walking and hitting, and how to give a new boss the same moves. The code is in `BossMoves.h` and `BossMoves.cpp`, the surf van and the board giant are in `Bosses.cpp`.

**Nobody has played with these moves yet.** They were written without Unreal and only checked by a stand-in compiler. Every number is a first guess in [boss_moves.csv](../data/boss_moves.csv), and all of them are live lines in the F1 menu, on a page for each boss.

## What each boss does

| Boss | Moves | How you see it coming | What you can do |
|---|---|---|---|
| Surf van | Stops and lets surfers out. Rams the car | It turns to you, revs and pulls back the ram | Get out of the way once it stops turning |
| Kite captain | Flies to another road, 50 m closer to the tank. Swoops at the car | He turns to the other road first. Before a swoop he does his hair, and his shadow gets darker where he'll land | In the air he takes half the damage. A fan, a merged tower or a jump into him brings him down for 7 s |
| Board giant | Holds up his board. Smashes the ground in front of him | He lifts the board | Hit him from behind, or while he smashes |
| Shark rider | Dives, swims under the ground to the next tower and bursts out. Bites the car | A fin with a snorkel shows where she is, and the sand swells where she comes up | Get your hits in before she dives. For 3 s nothing reaches her |
| Surfer king | A big wave down his road, surfers who jump off, a hit with a long reach. Loses his robe in two steps and gets faster | He plunges three times, and the wave leaves on the third | Jump over the wave. Hit the pink plug behind him for double damage |

**The rules all of them follow**

- They wind up before every big hit, and stop turning about a third of a second before it lands.
- They never go back. The captain only picks roads ahead of him, and the shark only towers ahead of her.
- The water tank stays their goal. The king's wave breaks before it gets there.
- When something stops them in the middle of a move, the move is over and they have to wait for the next one.

**Special places**

- **Bridges:** the shark doesn't dive there, and the van keeps its doors shut because they're wider than the bridge.
- **Storm tide and Redwater's flood:** they swim like everybody else. The shark splashes instead of throwing sand.
- **The giant dam:** the king has already shown his entrance in the pool, so he doesn't do it again on his road.

**What towers do to the captain:** any fan, however often it blows, starts one fall. He lies there for 7 s, takes off, and can't be brought down for 8 s. Without that pause a pull fan would keep him on the ground forever. A real freeze lets him drop too, so Absolute Zero works on him.

## Using the moves for another boss

Everything is a function of `ACrowd`. Include `BossMoves.h`.

| You want | Call |
|---|---|
| A number that F1 can change | `FBossMoves::Of(S, TEXT("SlamEvery"), 8.f)` reads the row `<Boss>_SlamEvery` of `boss_moves.csv`. The last number counts if there's no row |
| A hit on a strip in front of the boss | Fill in an `FBossStrike` and call `StrikeAhead(S, Hit)` in the frame it lands. It hits the car if it's on the ground, and towers if `TowerDamage` is above 0. True when it got the car |
| A wave that rolls | Fill in an `FBossWave` and call `SendWave(Wave)` once. With a `Road` it follows the road, without one it rolls along `Way`. It moves, hits, sounds and draws itself, even after the boss is beaten |
| Surfers who jump off | `DropCrew(S, Seats, Many, "Surfer")`. Seats are in meters: to the side, forward, up |
| Hurt a tower | `HitTower(Index, Damage)`. No single hit takes more than `TowerHitMost` in `rules.csv`, once that rule is there |
| Move on during a long move | `Coast(S, Dt)` every frame. Only on the road, and it stops before the tank |
| Nobody can see, find or hurt the boss | `S.bUnder = true`. Set it back yourself, on every way out of the move |
| Where the car is | `SeeCar(S)` gives the direction, the distance and whether it's on the ground |
| Turn slowly | `TurnBoss(S, Direction, DegreesPerSecond, Dt)` |
| A sound loop | `Hum("king_ride_loop", S.Pos, 0.8f)` every frame. It fades out by itself |
| Something to draw | Add it to `DrawMoves` |

`StrikeAhead`, `SendWave`, `DropCrew`, `Coast`, `HitTower`, `StartMove` and `BossNamed` are public. The others only work in functions of `ACrowd`.

`StrikeAhead` and `DropCrew` already count in how strong the boss is in this wave. For `FBossWave::CarDamage` and `HitTower`, multiply by `Force(S)` yourself.

**A whole new move,** in the style of the others:

1. Add a value to `EBossAct`, and one to `ESurferClip` with its name from the art in `ClipNames` (`Crowd.cpp`), in the same order.
2. Add its rows to `boss_moves.csv`.
3. Write one `case` for it. `Was <= 0.f` is its first frame, `Was < T && B.Time >= T` is the moment T, and `EndAct(S)` ends it.
4. Say in `EndAct` how long to wait for the next one. It's also called when somebody cuts the move short.
5. Add the button and the numbers to the boss's page. `BossPages.cpp` has short helpers for both, and `StartMove(S, Act)` is what the button calls.

## Models it needs

Four small models belong to the moves: the king's wave, the shark's fin, the bursting sand and the sand around her. The import takes them from `art/bosses` with everything else. Until that has run, the king's wave is the game's plain wave, and the fin and the sand are missing.

## Still open

- The captain has no sound of his own for the swoop. It uses the one for changing roads, a little higher.
- The sand has Redwater's color on every map.
