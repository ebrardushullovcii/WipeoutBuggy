# The zip for friends

**Built by agents, 25 December 2026, for the seventh version. That a version goes to friends is the owner's decision, and only the owner sends it to anybody.** Nothing here has run on Windows yet, see [what the PC checks](#what-the-pc-checks).

## Making it

In `Game\Tools`, after the Shipping build has passed its check:

```
.\Build.ps1 -Package -Shipping
python make_zip.py                        Game\Packaged becomes Game\ForFriends\Wipeout Buggy <date>.zip
python make_zip.py --build ..\PackagedNew   the version that still waits
```

The same build always gives the same zip, byte for byte. It changes nothing in the build and sends nothing. `python test_make_zip.py` tests it with a pretend build.

**It stops** when the build isn't Shipping, failed or skipped its check, has changes that aren't committed, misses a license or the Visual C++ files, or has the Windows user's or the computer's name in a file. `--anyway` skips the check, the changes and the names, never the rest. The packed content (`.pak`, `.ucas`) can't be searched for names.

**What's in it:** one folder with the game, all of `Engine`, [How to start.txt](../Game/Friends/How%20to%20start.txt), [Credits.txt](../Game/Friends/Credits.txt), `Licenses` and a `version.json` that says `for_friends`. A paragraph that starts with `[needs <file>]` in these texts only goes along once that file is in the repo. Debug symbols, packaging lists, logs and anything somebody played stay out. **Keep the `.pdb` of every version that goes out,** because a friend's crash can only be read with it.

## F1 and F2 are off

In a copy for friends the F1 menu doesn't open and F2 doesn't change the setup, so nobody ends up in it by accident. Agents chose that on 25 December, and the owner said on 26 December that it stays. **Start `WipeoutBuggy.exe` with `-F1` to bring both back.** F3 always works, and so do the values the game was built with. Every other build keeps F1 and F2.

## The report a friend sends

F3 works as always. In a copy for friends it also puts one zip on the desktop, with a list of what's in it. [play-log.md](play-log.md#the-zip-to-send) has the details.

## Licenses

| Part | State |
|---|---|
| Bowlby One and Barlow | SIL Open Font License. Named in the credits, license texts in the zip |
| Icons, models, sounds, music | Our own work. The last borrowed icons are gone from the game's files too, compared on 25 December |
| Unreal Engine | Epic's two sentences are on the credits page and in `Credits.txt`, with the warranty part. `make_zip.py` copies the licenses of all parts from the engine on the PC, so also of parts the game doesn't use |
| ACL, which packs the animations | MIT License, in the zip |
| Words painted into pictures with fonts from Windows (Impact, Arial, Arial Black, Bahnschrift, Comic Sans, Segoe Print) | Microsoft allows pictures of words. The number strip of the ice cream truck has the digits 0 to 9 in Impact one by one, which is closer to a font than a word is |
| **Unclear: words painted with fonts from the Mac** | Apple's license doesn't say whether pictures made with them may be in a game. DIN Condensed: Astra's buggy, decoy tower, freezer, water cannon, water tank, whirlpool tower. Brush Script: Astra's buggy, decoy tower. Chalkboard: decoy tower. Snell Roundhand: whirlpool tower. Bradley Hand: boss signs. Found in the scripts that paint them. See [before anything public](#before-anything-public) |
| **Not read: Epic's license for 5.9 itself** | Its page didn't load for the agents. The sentences come from an earlier version, see [before anything public](#before-anything-public) |

This is what agents found, not legal advice.

## Before anything public

None of this has to be done before friends play (the lead agent's choice, 25 December). It has to be done before the game goes anywhere public, like Steam.

- **Paint the words that use Mac fonts again** with fonts under the Open Font License: Astra's buggy, decoy tower, freezer, water cannon, water tank, whirlpool tower and the boss signs.
- **The digits on the ice cream truck** the same way. They're Impact, and lie in one picture as a strip from 0 to 9.
- **The owner compares Epic's text once, in a browser.** The [license](https://www.unrealengine.com/eula) isn't installed on the PC and its page refuses agents. Look for "trademark" in it, and compare its two sentences with the ones on the credits page and in [Credits.txt](../Game/Friends/Credits.txt).

## What the PC checks

**A test with a Shipping build needs its own folder twice:** `-UserDir=<test folder>` and `-ProfileDir=<another one>`. A Shipping build keeps settings, logs, reports and crashes in the same place as the save, `%LOCALAPPDATA%\WipeoutBuggy\Saved`, and `-ProfileDir=` only moves the save. Without `-UserDir=` the test writes into the player's real folder. Zips go where `-ReportTo=` says, instead of the desktop.

1. Compile it with Visual Studio. `ProblemZip.cpp` includes `ShlObj.h` for the desktop's real place.
2. Make the real zip, unpack it somewhere else and start the game from there.
3. F3 in that copy: is the zip on the desktop, also when OneDrive keeps the desktop? Search it for the user name.
4. **On the plain Shipping build, not on the copy for friends:** that one ignores `-CrashAfter=` on purpose, so nobody sets it off by accident. Crash it once with `-CrashAfter=20 -ProfileDir=<test folder>`, start it again, press F3: is `crash-1.txt` in the zip? By hand, that build only makes a zip once F1 > Problems > "F3 also puts a zip on the desktop, to send" is on, and with a test's `-ProfileDir=` only into `-ReportTo=<empty folder>`.
5. F1 and F2 do nothing in that copy, and both work with `-F1`.
6. Look at the credits page.
7. Best on a second PC that never had Unreal: the warning from Windows, a missing `VCRUNTIME140.dll`, and whether the steps in "How to start" match what's on the screen.
