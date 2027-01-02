# Puzzles

**Built by agents on 2 January 2027, on the owner's wish for full modes.** Sixty small puzzles in [Tower Defense](tower-defense.md): a few places to build, a few kinds of towers, some XP, and one to three waves. Everything is built before the first surfer comes, and then it runs by itself. Nobody may reach the tank.

- **Three stars** are for XP that's left over: one for solving it, two and three for doing it with less. The page says how much has to be left.
- **Order:** from easy to hard. First one idea each, then where a tower stands, towers that help others, one boss each, a curse, several waves, merged towers, and the king at the end. Five unsolved ones are open at any time, so nobody gets stuck on one.
- **Hints** are free and say what to look at.
- **The same towers always play the same way,** whatever was tried before, so an answer stays an answer.

## Every one has been proven

`puzzles prove` plays every crew the XP can buy on every place. "Obvious tries" are what somebody in a hurry builds: the same tower everywhere, one of each, or a single big one on any place. None of them may work.

The table comes with the puzzles themselves, which follow right after the journey.

## When the balance of the game moves

1. `puzzles check` says in seconds which answers don't hold any more, and which obvious tries do now. It's part of `harness/tide/run-tests.sh`.
2. `puzzles mend all` keeps the places and finds the health and the XP again. `puzzles design <number>` looks for new places when that isn't enough.
3. `puzzles write Game/Source/WipeoutBuggy/TidePuzzleList.cpp` puts them into the game, and `puzzles prove` writes the table above.

What each puzzle is about, with its name and hint, stands in `harness/tide/puzzle_specs.h`. The rules are in `TidePuzzles.h` and `.cpp`, the pages in `TidePuzzleShow.cpp`. F1 has a page **Tower Defense: puzzles** with a crew that solves the open puzzle, the health of its surfers, and forgetting all stars. Pictures: `-MenuTest=tidepuzzles` in Unreal, and `harness/menu_shots.py` with `puzzle-` for the pages alone.
