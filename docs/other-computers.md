# The game on other computers

What makes the game start and run on a computer that isn't the owner's, and how to test it. Built by agents on 25 December 2026 for the version that goes to friends. **Not tried yet on a Windows without Unreal.** The marks the picture quality is compared with come from the owner's PC. The percentages are still cautious guesses.

## What comes with the package

Every Unreal game needs Microsoft's Visual C++ runtime. Computers with Unreal or Visual Studio have it, others may not. `Build.ps1 -Package` now adds it twice:

- **As files beside the game** (`vcruntime140.dll` and the others in `Windows\WipeoutBuggy\Binaries\Win64`). With them the game starts without installing anything.
- **As Microsoft's installer** (`Windows\Engine\Extras\Redist\en-us\vc_redist.x64.exe`), which `WipeoutBuggy.exe` is meant to offer when the files are missing or too old.

`Build.ps1` stops when they didn't get into the package. If this Unreal lacks one of the two, it warns before cooking and goes on with the other. Unreal's own settings for this (`IncludePrerequisites` and `IncludeAppLocalPrerequisites`) only count when somebody packages from the editor, so they aren't used here.

## The first start picks the quality

With nothing in the save folder, the game measures the graphics card and the processor for about a second on the title and picks a quality. **Which computer gets what is a small table in `DefaultGame.ini`** under `[WipeoutBuggy.FirstStart]`, so it can change without touching code. The first row that fits counts. As it comes:

| This computer | Gets |
|---|---|
| At least 70% of an RTX 4060 for its screen, 70% of a Ryzen 5 5500, and 5.5 GB on the card | Ultra |
| The same, but only 50% to 70% of an RTX 4060 for its screen, such as an RTX 4060 itself at 1440p (56%) | Ultra, drawn at 80% |
| At least 50% of an RTX 4060, but less memory or a weaker processor | Fast |
| Weaker | Fast, drawn smaller inside, down to 50% |
| Couldn't be measured, or the game stopped while measuring | Fast, drawn at 75% |

- **In doubt, the lower quality.** What Windows doesn't say counts as too little, and the limits stay high until every quality has been measured. On the RTX 4060 the heaviest scenes take the card 6 to 7 ms on Ultra with look 1, so 70% of it would be about 10 ms.
- **Only the quality and the render size change.** Window, resolution, V-Sync and frame limit stay as Unreal sets them, until the player changes something on Settings > Picture.
- **What the comparison PC measured:** card 367 and 377, processor 204 and 209, at two first starts of the seventh version. The table has the middle of them, 372 and 206. Two runs differ by about 3%. An RTX 4060 at 1440p has 56%, so it stays above the limit of 50%, below which it gets Fast.
- **More dots need a stronger card:** the same card counts for less on a bigger screen. A 1440p screen has 1.8 times as many as a 1080p one, a 4K screen four times as many.
- **Why only Ultra and Fast for now:** on the RTX 4060, look 1 took Ultra from 120 to 144 FPS, and High doesn't have it. Once the PC has measured all five, High can get a row too, such as `+Step=(Quality=2,Card=60)`. Whether Ultra at 80% or Fast looks better in the middle also has to be judged from pictures of the same scene. Low and Medium still draw the expensive shadows ([rules-and-traps.md](rules-and-traps.md)). Fast is the one built for speed.
- **Whoever has played before keeps everything.** One `.json` file in the save folder is enough, even a damaged one. So the owner's picture never changes.
- **It only happens once.** "Reset" on Settings > Picture goes back to the picked quality.
- `Settings.json` in the save folder keeps the marks under `firstQuality`. That's what to ask a friend for when the choice was wrong.

## A graphics card that is too old

Without all of DirectX 12, Unreal quietly starts with DirectX 11. There the ground and houses are drawn another way, and nobody has looked at the game like that. So a message names the card and its driver, says that a new driver often helps, and asks whether to try it anyway. A yes is remembered until the card or the driver changes.

Unreal itself already covers two other cases: a driver with known problems gets a message with a link to the new one, and a card without DirectX 11 gets a message before the game closes.

## What the PC measures

Two commands from the repo root play the packaged game by themselves, without a window, and end with a short table. They need a **Development** build and Python. They take a turn in the shared queue like every heavy job. Save folder and settings are their own, so the owner's stay as they are. Everything lands in `Game/Saved/NewPc`.

| Command | Says | Takes (a guess) |
|---|---|---|
| `python Game/Tools/new_pc.py shaders` | Every shader that was still missing or not ready after the loading screen: on which map, race, tower or weapon, for which material, and how many seconds in. Also what held up pictures, and how long each loading screen waited | Half an hour |
| `python Game/Tools/new_pc.py memory` | The most graphics memory at Low, Medium, High, Ultra and Fast, at 1080p and 1440p, and whether 4, 6 and 8 GB are enough. Then Fast once more with only 500 MB for textures, to see what that saves | Half an hour |

- **`shaders` fails when one of the game's own came late.** Unreal's own steps, such as blurring a picture, are listed apart. Each map and race is a start of its own, because what one map made ready would hide that the next one never asks for it. `--scenes map_dam,race_blackrun` takes only these.
- **The list is right on a PC that knows the game, the waiting time isn't.** The driver keeps finished shaders, so the owner's PC hardly waits. `--clear-driver-cache` shows the real first time, but **it empties the driver's shader cache of every game on that computer**, and each of them stutters again for a while. Only with the owner's yes, or on another computer.
- **`memory` can't pretend to be a small card**, because Unreal asks Windows how much there is. It compares what the game used with the size of the card, minus what Windows and other programs keep. Whether a card that is a little short only blurs or really stutters, only such a card can tell. `--scenes maps` measures all eight maps.
- **Tried in the cloud** from start to finish with the editor's game. Real numbers only come from the PC.

## To test on the PC

The game must be a packaged one. **Keep both paths outside the real save folder**, or the test changes the owner's own picture. `-GameUserSettingsINI=` doesn't exist in Shipping, so use a Development build for the first two. **A test with a Shipping build needs `-UserDir=<test folder>` besides `-ProfileDir=`**, because its settings, logs and crashes otherwise go into the real folder ([more](for-friends.md#what-the-pc-checks)).

1. **What the PC gets.** `WipeoutBuggy.exe -FirstStart -ProfileDir=<empty folder> -GameUserSettingsINI=<new file>.ini`. The log has a line that starts with `FirstStart:`, and an RTX 4060 has to get Ultra at 1080p. At 1440p it has to get Ultra drawn at 80%, and at 4K Fast drawn smaller. If its marks are far from 372 and 206 more than once, put the real ones into the table as `Gpu` and `Cpu`. The rows are shares of them and stay.
   `-dpcvars=sg.Test.GPUPerfIndexOverride=60,sg.Test.CPUPerfIndexOverride=120` pretends to be another computer. The cloud tried the table like this: a strong one, a weak one, an interrupted start, a second start, and a save folder that already had settings.
2. **The game with DirectX 11.** The same line with `-d3d11`. If the picture is broken, the message should stop offering it.
3. **The message.** `-OldCard` shows it on any computer, and so does F1 > First start.
4. **The real test needs a Windows that never had Unreal or Visual Studio,** such as a friend's computer or Windows Sandbox. Sandbox shows whether the files are enough. Its graphics card isn't a real one, so it says little about the picture.

## A friend with 8 GB of RAM and 4 GB on the card

Code and source asset audit, 31 December 2026. These are starting points until a packaged build runs on that hardware.

Try **Settings > Picture > Fast, Render size 75%, Frame limit 60** at 1080p. That draws the world at 1440 × 810 and keeps the signs sharp. On a high resolution laptop, choose Full screen and 1920 × 1080 first. If busy waves still jump, try 30. Smaller render sizes help a busy graphics card but do little for the processor. The first start measures CPU and GPU speed and dedicated video memory, not installed RAM. A reported 4 GB misses both Ultra rows and normally gets Fast.

**Fast has a gameplay tradeoff.** It already limits landings at 600 live enemies instead of 950. Groups can overshoot and others wait. To keep the usual crowd, try Low at the same render size instead. Low requests a 500 MB streaming pool, less detail, no bloom, no water reflections and simpler smoothing. Fast starts from High with a 1,400 MB pool and overrides including cheaper shadows. Low's request to disable virtual shadows loses to the project setting unless a stronger code override applies. F1 > Light & shadows can try Low and Medium with cascades. No preset or default changed here.

**The texture pool is only part of video memory.** UI pictures, crowd textures and strips are marked never-stream in the importer. Meshes, render targets and shadows also need space. The default round loader holds shared art through the transition, releases old handles when the new set is ready, and waits for most assets before driving to avoid hitches. It intentionally keeps all available weapons and the chosen tower upgrades ready. Loading everything pins art for the process lifetime. Keep the default round loading.

Only the Dam has the postcard screen. Previously every map asked for its 15 pictures at round end. The other seven now skip that request. The source dimensions give about 31.2 MiB at the top BC7 level or 41.6 MiB with a full mip chain, before platform cooking. These estimates count 16 bytes per 4 × 4 block in the files selected by `make_cards` in the importer. The picture cache also drops unclaimed asynchronous requests when leaving a level. Actual residency, eviction and page faults need a PC.

### Checks on a small PC

Run one at a time with a Development package. Use the first two commands from the repository root and the third from the package's Windows folder.

| What to check | Command |
|---|---|
| Card budget, spill into shared memory and the 500 MB Fast experiment | `python Game/Tools/new_pc.py memory --sizes 1920x1080 --qualities Low,Fast --scenes endgame+map_ship+map_airport+race_finalboardingcall` |
| Late shaders and first use stalls, especially merges | `python Game/Tools/new_pc.py shaders --quality Fast --scenes map_dam,merged_towers,weapons,endgame` |
| Process RAM and retained assets across travel, including the second Coast | `WipeoutBuggy.exe -LoadTest=Coast+Dam+Ship+Airport+Coast -LoadHow=2 -LoadTag=small-pc -nosound -RenderOffscreen` |

For the last run compare the first and last Coast in Saved/LoadTests/small-pc.json. Watch available RAM and hard faults in Resource Monitor alongside the process working set. A map tour alone never reaches a results screen. For that check, finish Coast and the Dam and use F1 > Loading & memory > Count what lies in memory on each. Check for the postcard textures on the Dam only, and verify the postcard itself. The Mac harness has no texture streamer or Windows memory budget.
