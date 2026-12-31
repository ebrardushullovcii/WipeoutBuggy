# Loading and memory

A suggestion by an agent, 24 December. What a round loads, what it no longer loads, and a short test for the PC.

## How a round loads

`Game/Source/WipeoutBuggy/RoundArt.cpp` asks for what the round can show, as soon as the round knows its map, car and towers, in this order:

1. The picked towers with all their upgrades, and this map's tower base.
2. The things of the weapons, surfers, bosses and road items that this map and this car can show.
3. The pictures of the screens, without those of the menus, other maps and towers nobody picked. The big cards at the end come when the round is over.
4. Merged towers, only once endless mode starts or merging is allowed in every round, and only those the picked towers can become. A merge in a saved game or a test brings its own files, all at once.

The surfers come before the first picture, all at once, without the looks that belong to other maps. What stands around on the map from the start, such as the finds and the gulls, comes with them, and so do the fonts and the few pictures that every sign is made of. The sounds are asked for at the same time, with music, loops and important ones first.

**All of it is here before the round's first picture.** A file that arrives in the background still takes its last step on the game's own thread, so files that arrive while somebody drives make long pictures. The Mac saw 76 to 351 ms on Redwater, 3.5 to 5.7 seconds after it opened. So 1 to 3 and the sounds are waited for while the level still opens, and so are the animals and the small surprises of the map. Only the first map after the game starts takes noticeably longer for it, because the next ones find most of it in memory. The log says how long: `Round art: waited 1207 ms for 3668 files before the round`. The switch `LoadBeforeStart` is in F1, on **Loading & memory** and on **What costs speed**: all of them, while you already drive (as before), or all but the screens' pictures. `-LoadFirst=0`, `2` and `1` do the same on the command line. The merged towers and the cards at the end still come in the background.

**The loading screen hides the first long pictures.** Everything that was loaded goes to the graphics card with the first picture. On the Mac that one took 540 to 594 ms on Redwater, and another of 99 to 117 ms followed at 1.0 seconds. So the water with "Next stop" stays up until no picture took over 33 ms for half a second, and never longer than 2 seconds. It looks at the time once per picture, so one long picture can carry it a little past that. Half a second, because there were quick pictures between the two long ones. Meanwhile the round's clock, the first wave and the car wait. It comes again when a level shows its world for the first time, such as for the first round on the map the game started on. On the title, the logo waits the same way. Races have their own start and only use the wait for shaders below.

**Behind it, shadows are drawn afresh once.** A level's first pictures keep shadows of pieces that the lighter paints swap right after, at 0.1 and at 1 second, so the lights are set up again in the picture of that last swap (`FreshShadows.cpp`). That picture is long anyway, and the half second without a long picture keeps the loading screen in front of it. F1, page "Loading & memory", turns it off. On a computer so slow that the level's first second takes longer than the 2 seconds the screen stays at most, this one picture is seen.

**Before that, it waits for the graphics card.** A computer that never ran the game has to build its shaders first, and so does every computer after a new graphics driver. Unreal starts that when a thing is put into the level, and by its own settings leaves the thing out of the picture until they're ready. So on a new PC towers, items and people would show up late. `ShaderPrep.cpp` asks for the shaders of every model that `RoundArt.cpp` loaded, and the loading screen stays until all are done, but never longer than 45 seconds. After a moment it says "Getting your graphics card ready. It only takes this long the first time", with a bar. A race waits the same way before its flight over the grid. The title doesn't wait. F1, **Loading & memory**, has the switch, the longest wait, and how long it took. The log says `Shaders: the loading screen of Dam waited 3.20 s for them`. How long a new PC really waits hasn't been measured yet. The editor's game builds shaders when it first draws them, so gray people in its first seconds say nothing about the packaged game. [other-computers.md](other-computers.md#what-the-pc-measures) has the command that names what still comes late.

Tests start as they always did: with a `Test=` on the command line, `-unattended`, `-benchmark` or without pictures it does nothing. `-Settle` turns it on for them, `-SettleMost=8` lets it stay longer on a slow computer, and `-MenuTest=travel -Settle` shows it. A `-SpeedTest=` with `-Settle` waits for the shaders too, before it builds its scene. The log says `Settle: the loading screen of Redwater stayed up for 1.52 s more`, how many slow pictures were behind it, and the longest. F1, **Loading & memory**, has the switch and both times. The code is in `Settle.cpp`.

**A new car isn't grey.** Unreal keeps the pictures on things small until something wears them in view, and it looks at only a thirtieth of them per picture. So a car and its weapons were pale grey for a moment after the loading screen had gone, and a weapon from a chest was too. `FirstLook.cpp` asks for a car's pictures at full size when the car is put together, and for the weapons' when a round starts and after every chest. Behind the loading screen, right after the level's first picture, it also lets Unreal bring everything the camera sees to its size, for at most 1.5 seconds, and that wait doesn't count as a slow picture. The log says `First look:` with what it asked for and how long it took. In F1, **Loading & memory** has the switch, the longest wait and what the last one took. A race has no such screen, so there only the car's and the weapons' own pictures are asked for.

**A few at a time.** Unreal can't take back a file it has been asked for, and a level that opens finishes all of them first. So what still comes in the background, and everything with the switch on `While you already drive`, stays with `RoundArt.cpp`, which has 64 files on their way at a time, and a round that ends leaves the rest unasked. What is needed within seconds still goes at once. With a warm disk in the cloud the coast's last sounds are there after 2.6 seconds instead of 1.9. `-SpeedOff=LoadFewAtOnce` asks for everything at once, as before, and the switch is on the F1 page **What costs speed**.

**A race has no round, so it brings its own.** [race-speed.md](race-speed.md) says what a race loads before its start and what it leaves out.

**Nothing can be missing.** A model that isn't here when it's needed is loaded on the spot, as before. A sound or a picture on a screen comes in the background instead, so the game doesn't stop for it. A sound then starts a moment later, or not at all if its moment is over after 0.4 seconds. The four layers of the battle music start together, once all four are here. When the next round has everything of its own, the last round's is let go.

In F1, **Loading & memory** shows how long the level took, what's still on its way, how many files the game stopped and waited for, and what lies in memory. It also switches between the three ways to load: only this round's, everything there is, or each thing when it first shows. `-LoadHow=2`, `1` and `0` do the same on the command line.

**For whoever adds something:** a set of props that a round sets up later joins by itself (`FRoundArt::Join`), and `FPropArt::Need` fetches a piece in the background. A copy of a screen's picture needs `Sign::PictureToKeep`, because `Sign::Picture` may still be empty. In the log, `the game waited for` names every file that held up the game.

## Test on the PC

About three minutes, with nothing else running. It opens the maps one after the other, waits on each until everything is here, writes a file and quits:

```
WipeoutBuggy.exe -LoadTest=Coast+Redwater+Dam+Ship+Coast -LoadHow=1 -LoadTag=all
WipeoutBuggy.exe -LoadTest=Coast+Redwater+Dam+Ship+Coast -LoadHow=2 -LoadTag=round
```

The files are `all.json` and `round.json` in `Saved/LoadTests`. For each map they say how long it took to open (`open_ms`), which part of that took how long (`steps_ms`), the longest picture afterwards, the files the game stopped and waited for (`waited_for`), the memory, the parts in the world, and the biggest pictures and models. The coast comes twice, so the second time shows what stays behind. The log names each picture over 60 ms. In a test with the editor, the longest one right after opening is Unreal listing its own files (`Asset Registry Tick` in a trace, 217 to 274 ms on later maps in the cloud). A packaged game has that list ready.

Then play one round with `-LoadHow=2`, build each of the four towers, open a chest and look for a hitch at each first time.

## One of each picture

The towers' folder, the merged towers, the weapons and the surfers each bring their own copy of the same paint. `Tools/Share-Pictures.ps1` keeps one and lets all materials use it. `-OnlyLook` only lists them. Run it after an import, with the editor closed, and run it again after the next import.

Tried on a full copy of the art on 24 December: it took half a minute, 135 pictures became small pointers to the one that stays, and the art went from 3.9 to 3.3 GB. Pictures with other settings, such as the race's item boxes, are left alone. Importing a model again brings its own copy back.

## A first tower merge and the end of a round

Measured by an agent on 31 December 2026 in the Apple Silicon harness. With normal loading, a round seeded to allow tower merges reads the shared animation data at round setup. This moves a one-time parse of 35,281 transforms out of the first offer. It does not preload every model. The first eligible pair still asks for its own meshes. With on-demand loading, or when entering Endless from an ordinary round that did not allow a merge, the first request can still pay that cost.

A local counter around the first successful `MergedTowers::Merge` on a 35-tower board measured 502–505 million instructions cold and 2.1–2.7 million with the data ready on Coast, Dam and Ship. These isolated Slushie Machine tests used the [late fight](../harness/scenarios/late-crowd.txt) with MergeChance at 100 and merged before driving. The result and every step hash matched. Live play can already incur the read when a merge is offered, before buying it. This shifts CPU work to loading and keeps about 3.2 MiB of transforms earlier, even if the player passes. Actual model and shader waits require a packaged game.

On those boards a separate probe of the checkpoint picture plus its text took 4.5–6 million instructions before disk I/O. The harness doesn't measure the Windows file writer or storage delays. The real game logs the time to capture, serialize and write each save separately.

The round loader now requests the Dam's postcard pictures only there. See [the small PC notes](other-computers.md#a-friend-with-8-gb-of-ram-and-4-gb-on-the-card) for what stays resident and what to check in a package.
