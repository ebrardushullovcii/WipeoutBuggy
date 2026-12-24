# Comparison videos: what a speed change costs in looks

One command films the same short drive with two or three looks and joins them into one video. Every look has its name and its frame rate on its part of the picture. So you can see what a faster setting takes away, and decide if the frames are worth it.

```powershell
cd Game\Tools
.\Compare-Looks.ps1                                           # the coast, Ultra against Fast, 8 seconds
.\Compare-Looks.ps1 -Scenes fights                            # merged_crowd and crowd_700, the camera flies around the fight
.\Compare-Looks.ps1 -Scenes maps                              # all 8 maps. races: all 7 races. everything: maps, races and fights
.\Compare-Looks.ps1 -Looks 'Fast; Fast 75%: Fast, FastMode=3'
.\Compare-Looks.ps1 -Scenes towers_35 -Looks 'Before: wb.TowerSkins=0; After: wb.TowerSkins=1'
.\Compare-Looks.ps1 -Exe D:\Builds\Windows\WipeoutBuggy.exe   # a packaged game, for frame rates as players get them
```

It runs without a window and without sound, and starts one game at a time. The results are in `Game\Saved\Looks\<Name>`.

## What a look is made of

`-Looks` holds the looks, divided by `;`. A look is `Label: setting, setting`. Without a label, the text itself is the label.

| Setting | Example | What it does |
|---|---|---|
| Picture quality | `Ultra`, `High`, `Medium`, `Low`, `Fast` | As in Settings > Picture. `Fast` is High with Fast mode on top, as the settings screen does it |
| A speed switch | `FastMode=3`, `LightShapes` | The names of `-SpeedCompare=` and `-SpeedOn=`, with the number of the choice. Without a number it's choice 1, the first one that isn't "as the game comes" |
| A console setting | `r.BloomQuality=0`, `wb.TowerSkins=1` | Any name with a dot in it |
| A rule | `rules.MostEnemiesAlive=450`, `race_rules.LevelPace=1.02` | A value from `data/rules.csv` or `data/race_rules.csv`. The game reads a changed copy, the file stays as it is |
| A line of the F1 menu | `f1.BossShadows=0` | By the line's key in the code, like `-TuneFile=` |

A look that names no picture quality gets `-Base`, which is `Ultra`. `-Base asis` takes this computer's own settings instead.

`-SpeedOn=FastMode=100` does not give Fast at 100%: the number is the choice (`1` = Balanced 100%, `2` = 85%, `3` = 75%, `4` = Bolder 75% + close shadows + steeper LOD). Fast at 100% is `FastMode=1`.

## Scenes and cameras

The scenes are the speed test's own, so a film and a speed test show the same moment. [speed-test.md](speed-test.md) lists them all.

| Scenes | What you see | Camera |
|---|---|---|
| `map_coast` and the other 7 maps (`maps`) | The robot drives a loop on the main road, through 400 surfers and 16 towers | The player's driving camera |
| `race_saltrush` and the other 6 races (`races`) | The robot races 7 rivals, from 180 m after the start | The race's own camera |
| `merged_crowd`, `crowd_700` (`fights`) | The thickest fights, with merged weapons or 45 towers | Flies a circle around the fight, 18 to 42 m away and 7 to 19 m up |
| `towers_35` | Every finished tower | Flies from far over the towers down between them, and out again |

`-Camera drive` or `-Camera fly` sets one camera for every scene. In the game, that is `-SpeedCam=drive`, `fly` or `auto`, and `-SpeedCamCircle=14` sets the seconds for one circle. Without `-SpeedCam` a speed test keeps the camera it always had.

## What comes out

For every scene:

- **`<scene>.mp4`**, the comparison. First the split picture: every look shows its own strip of the same picture at full size, so details stay as sharp as in the game. Then every look by itself, one after the other, at full size.
- **`<scene>-<look>.mp4`**, each look alone at full size, as it was filmed.
- **`<scene>.jpg`**, one picture from the middle of the split part.
- **`report.json`**, the frame rates. They are also printed.

`-Layout split,side,turns` chooses the parts and their order. `side` shows whole pictures next to each other, scaled down. That gives the overall impression but hides details.

## Why the comparison is fair

- **The same drive:** the film runs with a fixed time step (`-benchmark -UseFixedTimeStep -FPS=60`) and the scene's fixed seed. Every look sees the same car, the same surfers and the same camera in every picture. Two runs of the same look differ in about 1% of the points (measured for PR 241).
- **The frame rate comes from a second start** of the same scene, with the same camera, at real speed and without filming. Filming slows the game down, so its own speed says nothing.
- **Every look starts from the same picture quality,** not from what the computer happens to be set to.
- A look that changes a rule plays differently. Then the drive isn't exactly the same, and the script says so.

## Light on the PC

- One game at a time. Each look takes two starts, one after the other.
- It doesn't start while Unreal or the game already runs, or with less than 5 GB of memory free. `-Force` starts anyway.
- The game is stopped whatever happens: when it's done, on an error, after `-Timeout` seconds (900), and on Ctrl+C. Its ffmpeg ends with it.
- `-Seconds 6`, `-Size 1280x720` or `-NoFps` make a run shorter. `-DryRun` only prints how the game would be started.

## On the Mac and in the cloud

`python Game/Tools/compare_looks.py --engine <Unreal's folder> --scenes map_coast --looks "Ultra; Fast"` does the same without PowerShell. `FilmTape.cpp` films on the Mac and Linux too, since this change.

A cloud machine has no graphics card. `looks.sh` in the cloud's `unreal-cloud` folder films there without light and without smoothing, a frame every few seconds. That shows the drive, the camera and the layout. It says nothing about shadows, light or frame rates. Those films come from the PC.

## In the F1 menu

The page "Speed test" has two new lines:

- **Test camera:** as usual, the driving camera, flies around the fight or over the towers, or drives on maps and flies elsewhere.
- **Flying camera: one circle takes** 4 to 60 seconds, 14 at first.

Start a scene from the same page to see the camera's path while it measures.

## What was tried, and what wasn't

- **Tried in the cloud, on Linux:** the game compiles with the new code and plays the scenes with each camera. The script ran from start to end with a stand-in for the game: looks, labels, the three layouts, stopping on a timeout and on Ctrl+C, and the PowerShell script under PowerShell 7.
- **Not tried:** Windows, a real graphics card, a packaged game, and the frame rate pass with real numbers. The first run on the PC is the real test.

## The code

New files: `SpeedCam.h`, `SpeedCam.cpp`, `Game/Tools/compare_looks.py`, `Game/Tools/Compare-Looks.ps1`.

Changed files, also as [compare-looks/hooks.patch](compare-looks/hooks.patch) in case they have moved on:

- `SpeedTest.cpp`: two lines, the include and the call of `FSpeedCam::Frame` after the car's loop.
- `FilmTape.cpp`: films on the Mac and Linux as well, and `-FilmCrf=15` keeps more of the picture than the usual 20.

`Film-Look.ps1` and `LookFilm.cpp` of PR 241 do a part of this for towers. Their flight is in `SpeedCam.cpp` now, so they can go once that pull request is merged.

## How sharp the films are

**The films are close to lossless on purpose.** The first comparison films looked like 720p to the owner, for three reasons: a shrunken side by side, two rounds of ordinary compression, and a chat that scales videos down. So the raw film is recorded at CRF 4 and the finished one is encoded once more at CRF 12 with the slow preset, at the full 1920×1080 and 60 pictures a second, without a ceiling on the bitrate. `-Crf` and `-FinalCrf` change that. **Never shrink a film to show it,** and open the file full screen on the monitor to judge it. A picture cut from the film and a real screenshot of the same moment should be hard to tell apart; coloured edges stay a little softer, because every common video format stores colour at half the size.
