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

## The third pass: everything else, line by line

In the order of how long a friend spends in it. Each part is added here when it's through.

### 1. Towers and weapons: read, nothing certain

**Read:** the towers (`TowerActor`, `TowerAct`, `MergedTowers`, `TowerArt`, `TowerBase`, `TowerMoves`, `TowerSkin`, `TowerCount`, `TowTower`), the arsenal and what it carries (`Arsenal`, `WeaponAct`, `Loadout`, `LootField`), all 50 weapon files with their headers, and the finds (`Finds`, `FindsGnorman`, `FindsWheel`). Left out: the tests, the F1 pages, `TowerSkinTools` and the calm tools, which friends don't reach.

**Why it holds.** The same few habits run through all of it:

- A hit can end the round, and the end empties every weapon's lists. So a weapon copies the shot and the place first, and afterwards asks whether its entry is still there (`IsValidIndex`, the round's serial number or `IsOver`) before it goes on.
- A surfer is remembered by its number and looked up again (`Who`), never kept as an address over a frame.
- Within one frame an address of a surfer stays good over several hits. The crowd's list grows only in `Spawn`, which a hit never calls (births wait in a queue for the crowd's own tick), shrinks only in that tick and is emptied only by a restart, which a hit doesn't do by itself either. The three places that spawn while they hold surfers look them up again afterwards.
- A hold on a surfer ends after 6 seconds at the latest, and every list that grows while a weapon works has a cap or is emptied with the round.
- The tower list holds only towers that exist. One that goes is taken out of the list in the same step.
- Tables read from the game's own files (`tower_moves.json`, `tower_skins.json`, the weapon tables) are trusted without a check on every cell. That's right for files that ship inside the game, and a missing file is covered: towers are then drawn part by part and stand still.

**Noticed, harmless in a friends' copy** (guesses, none of them changed):

1. Slip and Slide looks at its list while a boss stepping in can end the round and empty that list. The memory stays, and the stale numbers find nobody, so nothing happens in Shipping. A development build would stop at a check.
2. A belly flop whale that ends the round with its dive can stay in the emptied list until the next round empties it again.
3. The finds listen to the car's landing once more each time the car object comes back, so one landing could count twice. It's only a sound and a puff.
4. A tower skin keeps its row of meshes for a level that's gone. A handful of entries per level change, never the meshes themselves.
5. The reach and meter lists of the weapon show grow only while the measuring tools in F1 are on.
6. A dizzy board without its clip would hover for good. Only if art is missing.

### 2. The crowd and its background work: read, nothing certain

**Read:** `Crowd.cpp` and its header, `CrowdFast`, `CrowdWalk`, `CrowdTricks`, `CrowdArrow`, `CrowdLookups.h`, the walking grid (`WalkGrid`), the shared heights (`HeightCache`), the pools everybody is drawn from (`InstancePool`), the beat (`FightBeat`), `NewerEnemies` and `EnemyDress`. The special kinds, their jobs and the chains follow with the bosses in part 3.

**The work on other threads, which is where a crash would hide:**

- **Moving the crowd** (`StepCrowd`). Each helper writes only its own surfer and its own line in three lists that are sized before the helpers start. Everything else they touch is read only: a copy of everybody's place made beforehand, the cells, the towers' list (rebuilt before the helpers start, never by them), the walking grid and the heights, whose lookup for helpers never measures and never writes. Whoever needs more than that is left to the game's own thread afterwards. The game waits for the helpers before it goes on, so nothing is removed or added under them.
- **Preparing the drawing** (`DrawCrowd`). The same rule: own surfer, own line. Everything that fills a pool happens afterwards on the game's thread.
- **Ways to the gates** (`WalkGrid`). The search works on its own copies and hands back one finished result. Leaving the level in the middle is safe, because the grid waits for the search before it goes.
- **Warming the heights** while a round waits for its wave. Helpers only measure, the game's thread writes down what they found.

**The rest:** a surfer's kind, look and road are set once when they appear, from lists that are filled before the first one appears and don't grow afterwards. That matters twice: the pools are remembered by their address, and the lists they sit in are all filled during setup and then left alone. A look that this map never shows has no mesh and is skipped when drawn. Every lookup by cell checks the number it gets against the list as it is now, so a list that was emptied in between finds nobody instead of reading old memory. The answer from part 1 holds: the list of surfers grows only in `Spawn`, shrinks only at the end of the crowd's own step and is emptied only by a restart.

**Noticed, harmless** (guesses, none of them changed):

1. When the water level of a map changes with the wave, the grid waits for a search that's still running before it starts the next. Right after loading a saved round in a later wave that can be a short stop, as long as that one search takes. It's a hitch during loading, not a freeze.
2. A map without any road would crash at the first surfer. Every map has roads, and a round without them has nothing to play.
3. Measuring the ground from helper threads leans on Unreal's own lock around its collision scene. That's how Unreal means it to be used, and it has run on the PC for weeks, but it can't be tried in the cloud.
4. The checks that the heights aren't written while helpers read are only in development builds. That's by design: they found nothing there, and a friends' copy doesn't pay for them.

### 3. Bosses and surprises: read, nothing certain

**Read:** the bosses' moves and fights (`BossMoves`, `FreshBosses`, `FreshFights`), the special kinds with their jobs, stunts and chains (`SpecialEnemies`, `SpecialJobs`, `SpecialStunts`, `ChainRings`), the big surprises (`Surprises`, `Moments`, `RunawayChest`, `Dustin`, `TankHats`), the dam's ending (all `Finale*` files, `DamFinale`, `RoundClock.h`), every tower character (`ClamAct`, `GlareAct`, `GurgleAct`, `KickerAct`, `MaxAct`, `NorbertAct`, `OuchAct`, `PhonyAct`, `SubletAct`, `ToppsAct`, `WhistlerAct`, `WeaponJugglingAct`) and the small surprises of every map (`SmallSurprises`, `SmallCoast`, `SmallRedwater`, `SmallDam`, `SmallCorn`, `SmallMoon`, `SmallSki`, `SmallAirport`, `SmallNewMaps`, `SmallShapes`). All of it is read, not run, apart from what the play suites already drive.

**A suspicion that a test cleared.** While reading `RoundSave.cpp` it looked as if towers built beside the squares could go missing after continuing several times on one map without leaving the game: such a tower gets a place of its own in a list that holds 128, and the loader takes a new place for each one instead of an emptied one, as building does. A test that continues six times with 30 such towers kept all of them on the code as it is. The reason is one line that the first reading missed: every start of a round, a loaded one too, first forgets all added places (`Roads.ForgetAdded()` in `RoundGame.cpp`). So the list can't run full this way, and nothing was changed. The test isn't kept, because it guards nothing that the line doesn't.

**Why nothing here can crash, freeze or leave a friend stuck:**

- **Every surprise can be left.** Each one ends by its own clock, whatever the player does, and each one's `Stop` gives back what it took: held surfers go back to their road, a paid-for chest still drops, hidden map pieces are shown again. A surfer who dies or leaves in the middle is found by number each frame, never by a remembered address, so nobody is waited for.
- **Every character's `End` runs** when its tower goes, from the tower's own `EndPlay`. What characters share between towers (the phonies, Whistler's posts, Norbert's trips, Max's stage, Topps's teams) is either cleaned there or keyed to the round and thrown away with it.
- **Lists that are walked while they shrink** are walked backwards or with an iterator made for it. Lists that are collected first and acted on afterwards hold surfers only for that one call, and the crowd's list doesn't grow in between (part 2).
- **Divisions** are by lengths and times that are held above zero where they're set.
- **Missing art** switches a surprise off before it starts (`HasArt`), and the plain shapes the new maps' surprises fall back on are in the cook list (`/Engine/BasicShapes`), with a pool that ignores a shape that didn't load.
- **The dam's ending can always be left**, at every step, and a wave can always end: Topps's teams dissolve when nobody is left to join.

**Noticed, harmless** (guesses, none of them changed):

1. Opening a picture taken in the middle of a wave doubles twins that were already paired. Friends never open such a picture, it's a tool for looking at moments.
2. A few loops over the towers' list don't check for an empty entry. The list never holds one.
3. Some numbers from the tuning table are used as they are (a speed of zero would leave the gulls circling forever). The table that ships has sound values, and friends can't change them without F1.
4. `Data/hitch_places.json` is trusted as it's read. It's the game's own file.

### 4. Race director and rivals, then the ship: read, nothing certain

**Read:** the whole race (`RaceDirector`, `RaceRival`, `RaceBrain`, `RaceHunt`, `RaceTrack`, `RaceController`, `RaceData`, `RacePlane`, `RaceFlight`, `RaceBelts`, `RaceLean`, `RaceRunUp`, `RaceCorn`, `RaceMemory`, `RaceSound`, `RaceArt`, `RaceScreens`, `RaceSettings`) and the ship (`ShipTrick`, `ShipRest`, `SmallShip`). Left out as agreed: `RaceSpeed`, `RacePage` and `RaceTest`, which are tools.

**Why a race can't crash, freeze or leave a friend stuck:**

- **Every race ends.** It ends when the player crosses the line, when the plane has left, or when the longest time is over, whichever comes first. A racer who falls, gets stuck or is wiped out is always put back on the road after a fixed time, and the place they're put back to is held inside the track or the shortcut it belongs to.
- **Every screen can be left.** Pausing always offers Keep racing, Race again and Back to the menu. The result takes keys after 2.3 seconds and Esc leaves it. A question that waits for a key (binding a button, "Can you see this?") answers itself after 5 or 10 seconds, so a picture nobody can see comes back by itself.
- **The fly-over before the start** switches the race off while it flies and on again when it ends, and it ends after its seconds, on any skip key, or when the car is gone. A restart from the pause screen in the middle of it is fine, the flight just finishes.
- **Racers are found by their number** in a list that's filled once when the level starts and never grows or shrinks. Thrown things are only added outside the loop that moves them and only removed after it. The gull's target and owner are always racers of this race.
- **The rivals' physics runs on another thread** behind one lock per rival. When a rival goes, it clears what that thread reads under the same lock first.
- **A lost window or an unplugged gamepad** pauses the race, and both hooks are taken off when the controller goes.
- **The best time** is written beside the old one, read back, and only then moved over it. A broken file is skipped for its copy, and a time that isn't a sound number counts as none.
- **The ship's lean** only pushes: the cube, the loungers and the car are moved by numbers that are held in range, the search for a place to throw a surfer back to gives up after 150 steps, and the cube's fight ends by the event's own clock.

**Noticed, harmless** (guesses, none of them changed):

1. While a race is driven, clearing memory is held back until the finish, for at most 15 minutes. That's on purpose, so that it doesn't stutter. For the memory run below it means: look at the number after the result screen, not during the race.
2. If art is still arriving at the start signal, the game waits for it there. That's a short stop at "GO!", not a freeze, and the log says how long it was.
3. A rival whose kind isn't in `race_types.csv` would crash the start of a race. The table is the game's own and every rival in it has its kind.
4. A track without a start grid or with a length of zero would crash. Every imported track has both.

### 5. Menus and signs: read, nothing certain

**Read:** the menus (`MenuScreens`, `MenuContinue`, `MenuRaces`, `MenuSettings`, `MenuPrep`, `MenuResults`, `MenuHats`, `MenuDrivers`, `MenuBook`, `CalmScreen`), the signs while playing (`SignKit`, `RoundScreens`, `RoundController`'s keys, `LootScreen` with `LootField`'s chest, `EndlessScreen`, `DriveHud`) and `BoardingLook`. Left out as agreed: `MenuTest`, `MenuFriends`, `MenuTune`, `MenuTricks` and every F1 page, which are tools.

**Why a menu can't crash, freeze or leave a friend stuck:**

- **Every screen can be left with Esc or B**, and every question has an answer that changes nothing. "Can you see this?" after a picture change puts the old picture back after 10 seconds, and waiting for a key to bind ends after 5.
- **A button that changes the screen is safe to press.** The list of buttons is built anew on every picture, and a button's action is copied before it runs, so an action that closes its own screen doesn't pull the ground from under itself.
- **Lists that are counted into are never empty.** A setting without choices is a slider. A PC that names no screen sizes gets 1280×720 and 1920×1080. The five setting tabs are counted into four pages by a fixed rule.
- **A chest never opens empty.** If there's nothing to deal, the chest gives its full reward and doesn't open. After a merge with nothing more to offer, the screen leaves by itself. "Keep both for now" is always there.
- **Starting over clears what the signs hold.** Build mode, the pause and the chest are switched off before the round is rebuilt, and a chest step that's left over is thrown away the next frame. A chosen tower is held so that it reads as "none" once the tower is gone.
- **Upgrades are counted into fixed tables** of two paths and six tiers, and the tier asked for is checked against the tower before it's paid.
- **The swap screen of endless mode** closes by itself when swapping ends, checks a move or a sale again in the game before it happens, and looks the tower up again afterwards.
- **A missing font or picture doesn't crash.** The fonts are shipped as loose files and a missing one falls back to the engine's. A missing picture is drawn as a grey box.
- **The shipped tables fit the code** (checked with a script, not by eye): every super weapon names a weapon and effects that exist, every map has its 35 or 43 squares and 4 roads, and no wave names a fifth road.

**Noticed, harmless** (guesses, none of them changed):

1. A few menu actions use the running round without asking whether there is one. They're only offered while a round runs.
2. The driving sign with the speed and the boost bar uses the engine's own font, not the game's. It works, it only looks different from the rest.

### 6. Map tricks: read, nothing certain

**Read:** the shared part (`MapTrick`, `MapTables`, `MapEventClock`, `MapForces`), each map's trick (`AirportTrick`, `CornTrick` with `CornField` and `CornLanes`, `MoonTrick`, `SkiTrick` with `FlyAways`; `ShipTrick` was part 4), the water (`MovingWater`, `DrainFlood`, `DrainRules`, `DrainSky`), `CrowdTricks`, `InTheWay` and `SoftSpots`.

**Why a map's trick can't crash, freeze or leave a friend stuck:**

- **Every hook into the crowd runs on the game thread.** The crowd's two parallel loops only work out pushes and draw data. A map's say on pace, way, lift and what happens after a move is asked in the serial part, so a trick may hurt, hold or throw a surfer right there.
- **Every big event ends.** It ends after its seconds from `map_events.csv`, when the fight of its wave ends, or when the trick itself says so, whichever comes first. Ending always runs the trick's clean-up: the combine lets the car out of its bale, the snowman's head bursts and lets everybody go, the moon lets everybody fall, the plane stands.
- **Starting over in the middle of an event is fine.** The round puts the car back to the start, which also lets go of a car that's held, and the trick forgets its bales, floaters, bags and queue for the new round.
- **A missing or broken file switches a trick off instead of crashing.** Without `corn-cells.bin.gz` the field isn't planted and every corn step returns early. Without the plane's ground file the plane lands and people walk through it, with a line in the log. Without a zone in `map_zones.csv` the event that needs it doesn't start. A number missing from `map_tricks.csv` counts as 0 and is logged.
- **The background work of the corn lanes** runs on a copy and hands back only its result. The heights it needs are read once at the start, on the game thread, and the trick waits for the work before it goes.
- **The walk grid is swapped safely** when the plane has landed: the grid first waits for its own background work, and only the game thread reads it.
- **Lists have caps:** 250 belts, 250 wheel tracks in the corn, 320 marks behind the snowman's head, 12 flying fences at once. Bags, bales and held surfers leave their lists when they land, die or are let go.
- **Things that fly away on the ski slope** are looked up weakly, so a fence that's gone is skipped. They stand again after their time.
- **The flood in the drain race** hands its push to the rivals' physics thread behind one lock, and forgets every car when the race is gone.

**Noticed, harmless** (guesses, none of them changed):

1. The chairlift, the snowman's own head (`SkiTrick`) and the lever's arm (`MoonTrick`) are remembered by a plain address. They belong to the level's art and live as long as the level. They could only go stale if someone flips "The graphics card picks what to draw" in F1 in the middle of a round, and only if those meshes have several levels of detail, which can't be seen from the code. Friends have no F1. Whoever works in these two files next could make the three weak, like the plane in `AirportTrick` already is.
2. If the plane's ground file were there but broken, the airport would lose its walk grid and everybody would stay on the roads for the rest of the round. The shipped file is read by the same check as every map's own.
3. `DrainFlood` takes it that a track's jump lips and gaps come in pairs, as `RaceTrack` does (part 4).
4. A moon edge with no width in `map_zones.csv` would make the edge push meaningless, not crash. The shipped zone has a size.

### 7. Map dressing: read, nothing certain

`Birds`, `Leaves`, `PlantDraw`, `WildArt`, `Wildlife`, `PuffField` and the F1 pages for animals and plants, about 2,400 lines.

- **Seagulls** only ever look at a place to sit while they hold one: landing and sitting keep their place's number, leaving gives it back first, and the drawing asks for it only while the gull still sits. With no place to sit on a map there are no flocks and no gulls, and the tick stops at once.
- **More or fewer gulls from F1** takes the last ones away together with their instances, and frees their places.
- **Leaves** remember each car's last speed by a weak pointer, and only cars are in that list, so it stays a handful per level.
- **Animals** are spread over frames: five tries and twenty traces a frame at most, and a beaver's look for the lake takes one direction a frame. Nothing waits for a place to be found.
- **"New animals" in F1** empties the list before it reads the numbers again, so nobody points at a row that is gone. The one that shows every move is checked against the new list.
- **The animals' models** are made when their loading is done, or right away where nothing loads in the background. A missing model is skipped with a warning and the coarser one is drawn.
- **Puffs** (leaves, dust, splashes) replace the oldest when the limit is reached, also after the limit was lowered in F1.

**Noticed, harmless** (guesses, none of them changed):

1. `wildlife.json` and `wildlife.csv` are read without checking every field. They ship with the game, and a broken one would be seen at the first start of any map with animals.
2. An animal size of 0 in `wildlife.csv` would give meaningless numbers for a tumbleweed, not a crash. The shipped sizes are above 0.

**All seven parts are through: nothing certain turned up in any of them.**

## The shortest run that shows memory growth

Only the PC can show it, because the harness never gives memory back. The game already has the tool (`-LoadTest`, see [loading](../loading.md)): it opens a list of levels one after the other, waits on each until everything has arrived, collects garbage, notes the memory and quits. The list just has to go round more than once. Three maps and one race, ten laps, about fifteen minutes:

```
WipeoutBuggy.exe -LoadHow=2 -LoadTag=growth -ProfileDir=<empty folder> -LoadTest=Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain+Coast+Redwater+Dam+DownTheDrain
```

It writes `growth.json` into `Saved/LoadTests`, with one entry per visit.

**The numbers to look at:** for the same map, `objects`, `components` and `used_mb` of the second visit against the tenth. The first visit doesn't count, because much is loaded once and kept on purpose.

- `objects` and `components` are the steady ones. If they're the same on lap 2 and lap 10, nothing is left behind by a level change. If they climb by the same amount each lap, something is, and the amount per lap says how much.
- `used_mb` wobbles by itself with what Windows and the picture memory do. A climb that keeps going over all nine laps counts, a step up and down doesn't. As a first yardstick: more than 20 MB per lap on the same map is worth a look, which would be about 1 GB over a long evening.
- `folders` in the same file says where it went (pictures, models and sounds by folder), if `used_mb` climbs and the two counts don't.

**What this run doesn't cover:** it opens levels and doesn't play. What a played round leaves behind shows in `-LevelChangeTest` (a round of 20 seconds before each race, see [how to run](../how-to-run.md)), which notes no memory so far. One log line with the same three numbers at each of its stops would close that. Until then the memory line in the problem zip's `computer.txt` ("the game uses X GB") after a real evening is the only measure of played rounds.

Neither the command nor the yardstick has been run on a PC from here. The command is put together from the tool's code, and the 20 MB is a guess to start from.
