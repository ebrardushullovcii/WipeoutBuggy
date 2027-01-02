# Your own islands in tower defense

Players draw an island, choose who comes and by which rules, play it right away, and share it as a code that a friend pastes in. There is no server.

## How it goes

**A sign on the islands page** ("Your islands", there once somebody has played a first game) opens the workbench with an island that already works. From the second visit on it opens the page with all of them. Everything happens on the real island: a line drawn with the mouse becomes a road, and the ground is built again around it. **Play** is always there.

- **Somebody walks along the new road** as soon as it is there: a few of everybody who may come, up to the tank at its end.
- **Draw:** a new road, bend one, a pond, a special square, and a rubber. Up to three roads. A road that runs into another one joins it. The line may begin and end anywhere, it gets its landing place and the tank by itself.
- **Looks:** whose ground and plants, how much land, how high the hills, and what the island does by itself.
- **Surfers:** ready-made crowds, or everybody one by one, and which bosses. Any wave can be made by hand, with up to four groups.
- **Towers:** which ones may be built, how many, and how far they may be upgraded.
- **Rules:** how hard, how many waves and from which one on, lives, XP, surfers' health, size and pace, no breaks, and no crates. An island may also have **its own rule**, as some of the game's islands do: a stretch of gold road, a tower at half price every wave, or hills with a good view.
- **Start with** one of eight ready-made islands, one of the game's own to change as you like, or a surprise.
- **When a road can't work,** a line says what is wrong, and a ring shows where. Nothing else is in the way: an unfinished island can be kept, only not played or shared.
- **Robots try it out** while you draw, a few games at a time, and say how hard it is. They play about as well as somebody who knows the game a little.
- **Undo** goes back 60 steps.

An island counts for nothing outside itself: no stars, shells, jobs or medals. It remembers only whether its maker has won it, and the code tells friends.

## The code

It starts with the number of its version, so that old ones still load after updates. New surfers, bosses and choices only ever go to the **end** of their lists in `TideMaker.h`, and looks are found by name. If something has to move, the version goes up and `ReadCode` keeps the old way of reading.

**A code from a stranger can't break anything.** It has a checksum and a longest length. Every value is checked against its own list, and the island goes through the same rules as a drawn one before anybody can play it. Names keep only letters, digits and a few signs. `harness/tide/maker.cpp` breaks thousands of codes in every way it can think of and plays what still loads, and `fuzz drawn 500` plays any island a code can describe, with random and forbidden moves. `run-tests.sh` has a monkey on the workbench too (`board_maker.inc`): thousands of random clicks, lines, keys and codes, and games left and continued.

## How tough its surfers are

A drawn island gets a fair start by itself (`FairHealth`). What counts is how much road a tower sees from the twenty best places, far more than how long the roads are, and then how short the shortest way in is. This was fitted to 81 islands in which a robot played hundreds of games each, so that it wins about 60 to 90 of 100 on Medium. `harness/tide/fair.cpp` says for any island what would be fair, and with `LAW=1` to `3` what its own rule changes: gold makes it harder for the robots, the other two easier, and the surfers' health makes up for it.

## Where it is

| File | What is in it |
| --- | --- |
| `TideMaker` | The island as data, drawing, what can be wrong with it, ready-made ones and surprises |
| `TideMakerCode` | The code |
| `TideMakerPlay` | Turns it into a real island: ground, waves and rules |
| `TideRobot` | The robots that try it out |
| `TideMakerShow` | The pages |

The drawn island stands one past the last one in every table (`Homemade`). Only one is there at a time, and `Drawings` changes whenever it does.

**Pictures and tests:** start `/Game/Maps/Tide` with `-MenuTest=tidemaker`. Alone it uses everything with mouse, keys and a gamepad, and `-TideLater` leaves the drawing with the mouse out. `-TidePages` takes one picture of every page, `-TideShapes` one of every ready-made island, and `-TideShapes -TideSeed=5` one of a surprise. `-TideWhole=1`, `2` and `3` with the same empty `-ProfileDir=` play one whole game with a robot at the towers, and the game is closed and started again in between.
