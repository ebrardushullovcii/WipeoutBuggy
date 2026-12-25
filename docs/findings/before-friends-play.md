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
3. **AZERTY keyboards (France, Belgium).** W, A, S, D are found by their letter, so they lie scattered there. The arrow keys drive on every keyboard and the keys can be changed in the settings, but the first minute is confusing. On QWERTZ only Z (undo in endless) moves.
4. **Power loss seconds after a save on the first day.** A crash is covered by the copies. A power cut isn't quite: nothing asks Windows to really write the file, and the daily older copies only exist from the second day.
5. **A file held by a virus scanner.** A move is tried again for up to about ten seconds. At the saves that wait (end of a round, garage) the game stands still that long.
6. **Starting the game twice.** An impatient double double-click during the slow first start lets two games write the same save files. The last one wins.
7. **The crash writer in Shipping** builds its text with ordinary memory. After a crash that broke the memory itself it could hang instead of closing.
8. **A second screen.** Clicking on it takes the window away and the game pauses, which is right. Whether the mouse stays in the game during free look with two screens can only be tried on a PC with two.

## Read and found sound

- Saves: `SafeFile`, `SaveWriter`, `Profile`, `RoundSave`, `GameSettings`, the hats and the F1 file. Closing in the middle, two writes in a row, a full disk and a broken file are each covered by a test in `harness/Saves.cpp`.
- Leaving: a round that ends with the game is saved before the profile closes, and the game waits for the writer.
- The problem zip and F3 (`ProblemZip.cpp`, `Problems.cpp`): every loop moves forward, an unreadable file stays out, half a zip is never left under its final name.
- Background work (`Sea`, `CornTrick`, `FrameBlackBox`): each owner waits for its task before it goes.
- Console settings are all asked for with a check, loops over lists that can be empty don't divide or pick from nothing, and nothing the game needs sits in code that only the editor has.
