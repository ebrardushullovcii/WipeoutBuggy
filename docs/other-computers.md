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

## To test on the PC

The game must be a packaged one. **Keep both paths outside the real save folder**, or the test changes the owner's own picture. `-GameUserSettingsINI=` doesn't exist in Shipping, so use a Development build for the first two. **A test with a Shipping build needs `-UserDir=<test folder>` besides `-ProfileDir=`**, because its settings, logs and crashes otherwise go into the real folder ([more](for-friends.md#what-the-pc-checks)).

1. **What the PC gets.** `WipeoutBuggy.exe -FirstStart -ProfileDir=<empty folder> -GameUserSettingsINI=<new file>.ini`. The log has a line that starts with `FirstStart:`, and an RTX 4060 has to get Ultra at 1080p. At 1440p it has to get Ultra drawn at 80%, and at 4K Fast drawn smaller. If its marks are far from 372 and 206 more than once, put the real ones into the table as `Gpu` and `Cpu`. The rows are shares of them and stay.
   `-dpcvars=sg.Test.GPUPerfIndexOverride=60,sg.Test.CPUPerfIndexOverride=120` pretends to be another computer. The cloud tried the table like this: a strong one, a weak one, an interrupted start, a second start, and a save folder that already had settings.
2. **The game with DirectX 11.** The same line with `-d3d11`. If the picture is broken, the message should stop offering it.
3. **The message.** `-OldCard` shows it on any computer, and so does F1 > First start.
4. **The real test needs a Windows that never had Unreal or Visual Studio,** such as a friend's computer or Windows Sandbox. Sandbox shows whether the files are enough. Its graphics card isn't a real one, so it says little about the picture.
