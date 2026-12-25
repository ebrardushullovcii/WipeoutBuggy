# Before friends play: what could crash, freeze, lose a save or leave somebody stuck

A read of the game's own C++ on `next` for a Shipping build on a Windows PC nobody here knows, before version 7 goes to friends. It leaves out what the earlier audits already cover ([threading](threading.md), [object lifetime](object-lifetime.md), [sanitizers](sanitizers.md), [endless-long](endless-long.md), [uneven frames](uneven-frames.md), [save and continue](save-and-continue.md)) and what [decisions.md](../decisions.md) settles. Old graphics cards and the first start belong to the Windows files work.

## Certain, and repaired

| Finding | Proof | Where |
|---|---|---|
| Whoever looks at another program while a map or race loads comes back to a round that ran without them. Windows only reports that the window *goes* away, and the controller starts listening after the load. With "Next wave: by itself" the first wave comes with nobody there. | Risk test `window_away_before_the_level` fails without the repair | PR 511 |

## Checked with a test, and fine

- **A Windows user name with a space and other letters** (like `Åsa Müller`). All 109 save tests now run in such a folder: profile, round, settings, F1 file, hats, the background writer, going on with a round. The problem zip test takes such a name and its folders out of the log, the crash files and the game data. The stand-in engine runs on Linux, so this proves the game's own code and not Windows. No place in the game narrows a path to plain letters; everything goes to Unreal as wide text.

## Not certain: decisions and guesses

None of these is changed. The first two are the owner's to decide, the rest are guesses with a low chance.

1. **The F1 test menu opens in a friends' copy.** A friend who presses F1 and changes a line keeps that for good, because it's saved, and their rounds then say `counts: false`. Only the problem zip asks whether a copy is for friends. A switch that keeps F1 closed in friends' copies unless somebody asks for it would be small.
2. **Friends play the table's values, not the owner's.** His own F1 values lie only in his save folder. Whatever he tuned there and didn't make the default is a different game for friends. The round log's `start` line lists his differences.
3. **AZERTY keyboards (France, Belgium).** W, A, S, D are found by their letter, so they lie scattered there. The arrow keys drive on every keyboard and the keys can be changed in the settings. "How to start" now says so (PR 514). On QWERTZ only Z (undo in endless) moves.
4. **Power loss seconds after a save on the first day.** A crash is covered by the copies. A power cut isn't quite: nothing asks Windows to really write the file, and the daily older copies only exist from the second day.
5. ~~A file held by a virus scanner.~~ **Struck out after a closer look.** The wait is Unreal's own: when a move fails, it tries again every half second, ten times, so about five seconds at the very most and usually one half second. During a round the saves are written beside the game and nobody waits. Only the saves that wait on purpose (end of a round, garage) can stand still, on a menu page. And the tries are what gets the save through: without them a scanner that holds the new file for a moment would cost the save. Nothing to change.
6. **Starting the game twice.** Certain, and repaired in PR 515: a second start says that the game already runs and closes before it opens a save.
7. **The crash writer in Shipping** builds its text with ordinary memory. After a crash that broke the memory itself it could hang instead of closing.
8. **A second screen.** Clicking on it takes the window away and the game pauses, which is right. Whether the mouse stays in the game during free look with two screens can only be tried on a PC with two.

## Read and found sound

- Saves: `SafeFile`, `SaveWriter`, `Profile`, `RoundSave`, `GameSettings`, the hats and the F1 file. Closing in the middle, two writes in a row, a full disk and a broken file are each covered by a test in `harness/Saves.cpp`.
- Leaving: a round that ends with the game is saved before the profile closes, and the game waits for the writer.
- The problem zip and F3 (`ProblemZip.cpp`, `Problems.cpp`): every loop moves forward, an unreadable file stays out, half a zip is never left under its final name.
- Background work (`Sea`, `CornTrick`, `FrameBlackBox`): each owner waits for its task before it goes.
- Console settings are all asked for with a check, loops over lists that can be empty don't divide or pick from nothing, and nothing the game needs sits in code that only the editor has.

## The second, slower pass

**Read line by line, and clean:** the races' belts (`RaceBelts.cpp`) and the plane (`RacePlane.cpp`). Every list is as long as the racers before it's asked, a restart empties the seats before anybody is looked up in them, and both give way when the track or the race isn't there yet.

**Searched, not read line by line:** bosses (`Bosses.cpp`, `BossMoves.cpp`, `FreshBosses.cpp`), surprises (`Surprises.cpp`, `SmallSurprises.cpp`), all fourteen `*Act.cpp`, the crowd (`Crowd.cpp`, `CrowdFast.cpp`) and the ship (`ShipTrick.cpp`, `ShipRest.cpp`, `SmallShip.cpp`), about 14,400 lines. Searched for: dividing by a list's size, picking from a list that can be empty, the first or last of a list without a check, and loops without an end. Every hit has its check on the same line or just above it. This finds the usual crashes, not a wrong rule, and it's no replacement for reading them.

**Not read closely at all:** the race director and rivals (`RaceDirector.cpp`, `RaceRival.cpp`, `RaceBrain`), the menus and signs, the towers and weapons, the map tricks, and everything that only draws or measures (`Speed*`, `Look*`, `Shadow*`, films). The earlier audits cover parts of these by tool, not by reading.

**Lists that live as long as the game:** 89 of them. The dozen that are keyed by things that come and go (actors, parts of them, texts on the screen) were opened: each is emptied on a new level or round, pruned of what's gone, or capped (the text measuring keeps 2048 entries, the fonts 512). The others are keyed by names from the game's data, like kinds, maps and towers, and were judged by that alone, not opened one by one. None that was opened grows with the hours.

**Many rounds in one process:** thirty in a row on five maps, five minutes of game time each, in one harness process. No crash, and the thirtieth took as long as the first (4 to 10 seconds each, by map). The harness never gives memory back, so its memory says nothing about the real game; only a long evening on the PC with the memory line of the problem zip's `computer.txt` can.
