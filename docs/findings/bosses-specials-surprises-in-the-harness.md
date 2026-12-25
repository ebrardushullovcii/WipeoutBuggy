# Bosses, special enemies and surprises, once in the harness

25 December, on `next` 447b264e, Medium, with all eight maps exported fresh. Until pull request 434 parts of the game weren't loaded in the harness, so nobody had seen these there. What looked wrong was first checked against the harness itself: five things turned out to be the test, and they are named below.

One real mistake was found and repaired: the lullaby singer. Everything else is how it's meant, or a question of balance for the lead agent.

## How it was checked

| What | How |
|---|---|
| Bosses | Each boss alone on its map with an idle and a driving robot, each in its own wave, and 48 full rounds (8 maps, expert and average robot, 3 seeds). A new block `bosses` in every round's results says how long each boss lived, how he ended, how close he came to the tank, what the tank, the car and the towers lost meanwhile, and how long he spent in each move |
| Special enemies | Each of the ten in a wave of its own, with normal and with thirty times the health, against the texts in `data/enemy_moves.csv`. A block `specials` says how many came and what was true each time one of them took the next step of its job |
| Surprises | `python3 harness/harness.py surprises`: each of the 16 small ones on its own map through four endings (left alone, wave skipped, round lost, round started again), plus the runaway chest, Dustin and the tank's hats. And 16 full rounds, with a block `surprises` that says which came by themselves |

## What a player would notice, most first

1. **Airport, wave 16: the Board Giant ends most rounds.** 4 of 6 robot rounds ended there with him alive at 10 to 34% health. He walks 272 m, only one tower stops him on the way (four on the Dam), and at the tank he empties it in about 30 seconds. Balance, not changed.
2. **Big Brenda is beaten 10 to 13 seconds after she appears** in both expert rounds that reached her. She lays once and moves 6 m. Balance, not changed.
3. **The lullaby singer sang for a tower the car stood beside.** It woke in the same moment, so the song was for nothing and the sleep and wake sounds played together. Repaired: he doesn't pick such a tower, and a song that ends with the car there puts nobody to sleep. `python3 harness/harness.py specials` tests both.
4. **The kite captain's swoop only comes with the car close in front of him.** Robots that don't drive at him never see it. His tip promises no swoop ("Flies from road to road. A fan or a jump brings him down"), so he stays as he is. On the Ship he is in the air 30 of 81 seconds.
5. **Lord Thermidor can be kept sliding by a car alone** until the time runs out (400 seconds, tank at 35 to 72%). It only matters in a round without towers.

## What works

- **No boss gets stuck.** The longest anybody stood in one place was 23 seconds, each time explained by his moves. Alone and with nothing in the way, all ten reach the tank.
- **Every move in the code was seen**, Excess Baggage's Bite and Hang only in a test: the robot never comes within 2.6 m of the small suitcase. With the car placed beside it the bite costs 5, and it hangs on the bumper for 8 seconds, as the table says.
- **Every boss a robot reached was beaten** in some round, except the Airport's wave 16 giant for the average robot.
- **All ten special enemies do what their text says.** Two things to know when reading the numbers: the melon dad's 52 m are a straight line to the tank (40 to 45 m of road), and the sneak is also uncovered by the car's weapons, not only by the car within 4 m.
- **All surprises end cleanly** in all four endings, and in normal rounds each map showed its two small ones in waves 9 and 25.

## Full rounds

Won of 6 (3 with the expert robot, 3 with the average one): Coast 6, Redwater 3, Dam 1, Ship 2, Corn 2, Airport 2, Ski 3, Moon 2.

| Boss | Lives (s) | Costs |
|---|---|---|
| Surf Van | 77 to 116 | little |
| Kite Captain | 27 to 121 | little |
| Board Giant, Dam wave 16 | 116 to 172 | 3 to 4 towers knocked out |
| Board Giant, Coast wave 30 | 116 to 248 | 6 to 18 towers knocked out |
| Shark Rider | 33 to 127 | little |
| Surfer King, Moon wave 16 | 64 to 119 | ends 2 of 3 average rounds |
| Lord Thermidor | 186 to 206 | 2 to 11 towers knocked out |
| Excess Baggage | 84 to 162 | little |
| Cuckoo Klaus | 87 to 146 | little |
| Planet Gouda | 96 to 135 | 2 to 6 towers knocked out |

## It was the test, not the game

- **The beachcomber's sack never filled** in a thin test wave. In full rounds it fills in every round and 1 to 9 of them run home.
- **A Gull Heist that ran 112 seconds.** When nobody rams the nest it counts as running until the wave ends, because that's when it pays back the share the player keeps. Nothing a player sees lasts that long.
- **Surfers who stood still after a surprise** were roaming surfers, or the round had been lost because the test had put the car in the middle of them.
- **"Reserved" didn't start** because it needs surfers near the car, and the idle car was far away.
- **Dustin left after 28 seconds** because the round ended first. Left alone he waits his 60.
