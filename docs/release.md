# Releasing on Steam and the App Store

**Written by agents, 2 January 2027.** What the repo has for a release, how a copy for Steam is made, and the texts for both stores. Accounts, payments, contracts and everything private are the owner's and stay out of this repo.

| Draft | What it is |
|---|---|
| [release/steam-page.md](release/steam-page.md) | Texts, tags and the answers about AI and content for Steam |
| [release/app-store-page.md](release/app-store-page.md) | Texts for the App Store, its age questions and notes for Apple's review |
| [release/pictures-and-trailers.md](release/pictures-and-trailers.md) | Every picture and film both stores want, with what to show |
| [release/privacy-policy.md](release/privacy-policy.md) | The privacy policy both stores ask for |
| [License agreement](<../Game/Store/License agreement.txt>) | What a player agrees to. Steam shows it, and it goes along with the game |

**The name on the stores isn't decided.** The texts say {NAME}. Suggestions don't go in this public repo, or somebody else could take them first.

## The copy for Steam

In `Game\Tools`, after the Shipping build has passed its check:

```
.\Build.ps1 -Package -Shipping -NoSwap
python make_store.py --build ..\PackagedNew
```

That makes `Game\ForStore`: the folder `content` and two files for Steam's upload tool, `app_build.vdf` and `depot_build.vdf`. It uploads nothing and signs in nowhere. `python test_make_store.py` tests it with a pretend build.

**It makes nothing while Flow Music is still inside,** not even with `--anyway`. `Game/Tools/check_songs.py` looks for the songs' names in the lists of the packed files and in the program, for the F1 switch between both sets of songs, and for the credit. `python check_songs.py` without a folder looks through the project instead, before anybody builds. An upload from `build-ios.sh` is for TestFlight only. Whoever takes that limit out gets the same check.

- **Saves of its own.** A file `WipeoutBuggy.store` beside the inner program and `for_store` in the version stamp tell the game that it came from the store. It then saves in `%LOCALAPPDATA%\WipeoutBuggyStore\Saved`, apart from the desktop's and the friends' saves. Steam's cloud looks in that folder, so **change `FSafeFile::ProfileName()` only together with the cloud's path on Steamworks.**
- **F1 and F2 are off** like in the friends' copy, and `-F1` brings them back. F3 works and puts a zip on the desktop.
- **The number of the game on Steam** is `SteamAppId` under `[Stores]` in `Game/Config/DefaultGame.ini`. The depot gets the number after it. Without one the folder is still made, to try it here.
- **`steam_appid.txt` never goes along.** `steam_api64.dll` does, as soon as the build has it.
- **Nothing goes live by itself.** The upload only makes a build. Which build players get is chosen on Steamworks by hand.
- **Keep the `.pdb` files** of every version that goes out.
- It refuses the same builds as [make_zip.py](for-friends.md), and builds from before the store copy existed.

The upload itself is `steamcmd +login <name> +run_app_build <full path>\app_build.vdf +quit` from Steamworks' tools. It needs the owner's Steam account.

## Flashing lights

The title asks once per computer whether the game may flash: "Play it calm" switches on Calm, and "Show everything" leaves it off. Tests don't get the question. F1 → PC comfort → **Ask about flashing lights again** brings it back, and `-MenuTest=flashes` tests it.

## Rights

| Part | State |
|---|---|
| Code, models, pictures, sounds | Our own, made with AI tools |
| Drivers' voices | Computed in `art/sound/source/voice.py`. No recordings, no real voices |
| Songs named `music_*_new_*` | Generated with Google Flow Music, and never in a build that is sold. They stay only until the owner has compared them with our own songs, see [music-rights.md](music-rights.md#before-the-game-is-sold) |
| Songs named `music_*_own_*` | Written as code for this game and played by recorded instruments under the MIT License |
| Fonts in the game | SIL Open Font License, licenses go along |
| Lettering painted on models | Painted with fonts from Windows and macOS. Only pictures of words ship, never a font. [Microsoft allows exactly that in games](https://learn.microsoft.com/typography/fonts/font-faq). Apple's terms allow showing text with its fonts and say nothing about such pictures. Use the open fonts in `art/screens/fonts` for new lettering |
| Unreal Engine | Credits have Epic's two sentences, and the license agreement says that Epic gives no warranty. Renew the year every January. Epic wants a release form before the first sale |
| Names | The weapon Sharknado is called Shark-go-round for players, because the other name is a film. Inside the code it's still `Sharknado` |

## Before every release

1. The year in Epic's sentence: `MenuScreens.cpp`, `Game/Friends/Credits.txt`, `Game/Store/Credits.txt`.
2. Build, check, `make_store.py`, then start `Game\ForStore\content\WipeoutBuggy.exe` once on an account without saves.
3. Upload, install it from Steam on a second computer, play one round and one race, quit, start again.
4. Only then make the build live.
