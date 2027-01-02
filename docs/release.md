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
| Songs named `music_*_new_*` | Generated with Google Flow Music. Whether the sold version keeps them is open. Our own earlier pieces are still in the game, and F1 → Sound → Battle music plays each one |
| Fonts in the game | SIL Open Font License, licenses go along. On an iPhone every license text is under Credits, **All licenses**. `Game/Tools/phone_licenses.py` packs them, and `build-ios.sh` stops when they are not in the finished app |
| Lettering painted on models | Painted with fonts from Windows and macOS. Only pictures of words ship, never a font. [Microsoft allows exactly that in games](https://learn.microsoft.com/typography/fonts/font-faq). Apple's terms allow showing text with its fonts and say nothing about such pictures. Use the open fonts in `art/screens/fonts` for new lettering |
| Unreal Engine | Credits have Epic's two sentences, and the license agreement says that Epic gives no warranty. Renew the year every January. Epic wants a release form before the first sale. See [What Epic asks for](#what-epic-asks-for) |
| Names | The weapon Sharknado is called Shark-go-round for players, because the other name is a film. Inside the code it's still `Sharknado` |

### What Epic asks for

Read on 2 January 2027 in [a copy of Epic's agreement on Steam](https://store.steampowered.com/eula/3855380_eula_0). Its rules on royalties name 1 January 2025, so it isn't an old one, but it has no date, and [Epic's own page](https://www.unrealengine.com/eula/unreal) doesn't open for agents. Compare once in a browser.

| What | Where it says so | State |
|---|---|---|
| If the game has credits: "[Product name] uses Unreal® Engine. Unreal® is a trademark …" and the copyright line with the current year | 7a | In the credits, and in both `Credits.txt` |
| Players get the game under an agreement that "explicitly disclaims any representations, warranties, conditions, and liabilities" for the engine | 4c | Part 7 of our license agreement. **In the App Store it has to be entered as a custom agreement.** Otherwise [Apple's standard one applies](https://developer.apple.com/help/app-store-connect/manage-app-information/provide-a-custom-license-agreement/), which doesn't name the engine. Apple has [minimum terms](https://www.apple.com/legal/internet-services/itunes/appstore/dev/minterms/) for a custom one: compared in [app-store-page.md](release/app-store-page.md#license-agreement), with the part to add |
| The terms of the parts by others | 7b | The license texts go along, on the PC in the folder `Licenses`, on the iPhone under Credits |
| The release form, before the game is sold | Royalty addendum, 2 | Open, at [unrealengine.com/release](https://www.unrealengine.com/release) |
| Unreal's logo or name anywhere else, such as in a trailer or on a store page | 7a | Not needed, and not allowed without asking Epic at [unrealengine.com/branding](https://www.unrealengine.com/branding) |

The agreement asks for nothing on the store pages.

### Licenses that only exist as PDF

Eight of Unreal's licenses are PDFs, and **none of these parts is in the game**: Google Mobile Ads SDK, ArcGIS, Autodesk FBX SDK, Datasmith Importer, Datasmith CAD Importer, Epic Online Services, Logitech G SDK and the Visual C++ 2010 runtime. So the iPhone's page leaves them out.

- **Steam, 13.10** (7a1629b3b): none of them is in the list of libraries the program was linked from, in the files of the package, or as a name in the program. The C++ runtime in it is a newer one.
- **iPhone, 13.9** (0aef771a1): none of them is in the link list, and the app has no other library in it than Apple's `MarketplaceKitWrapper`.

The other way round, five parts of the Steam version have no file in Unreal's folder of licenses: AMD AGS, Intel's Extensions Framework, libpas, OpenJPH and the Speex resampler. `make_zip.py` takes their text from the engine's source (`IN_SOURCE`). Look through the link list again after every new Unreal version or plug-in.

## Before every release

1. The year in Epic's sentence: `MenuScreens.cpp`, `Game/Friends/Credits.txt`, `Game/Store/Credits.txt`.
2. Build, check, `make_store.py`, then start `Game\ForStore\content\WipeoutBuggy.exe` once on an account without saves.
3. Upload, install it from Steam on a second computer, play one round and one race, quit, start again.
4. Only then make the build live.
