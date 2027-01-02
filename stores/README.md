# For Steam and the App Store

Everything both stores want to have for achievements, leaderboards and cloud saves. An agent made it on 2 January 2027. How it works inside the game is in [docs/store-features.md](../docs/store-features.md).

`python3 stores/make.py` writes all lists and icons from `data/trophies.csv` and `data/boards.csv`. Nothing in `steam/` and `apple/` is edited by hand.

**Never in this repo, because everybody can read it:** the bundle name, the team number, the Apple number, passwords and keys. Steam's app number is no secret, it's in the address of the shop page.

## Steam

Needs the app number from Steamworks.

1. **The number:** write it in [DefaultGame.ini](../Game/Config/DefaultGame.ini) under `[Stores]`, `SteamAppId=`. With 0 the game is built without Steam.
2. **Stats:** Technical Tools > Edit Steamworks Settings > Stats & Achievements > Stats. One for each line of [stats.csv](steam/stats.csv). They come first, because achievements point to them.
3. **Achievements:** the same page, one for each line of [achievements.csv](steam/achievements.csv). Names, texts and hidden or not are in the line. Upload all files from `steam/icons` at once, Steam finds the right achievement by the file's name.
4. **Translations,** when there are some: upload [localization.csv](steam/localization.csv) with one more column for each language.
5. **Leaderboards:** one for each line of [leaderboards.csv](steam/leaderboards.csv). The game makes missing ones by itself, but players only see them on Steam with a "Community Name".
6. **Cloud:** Application > Steam Cloud.

   | Field | Value |
   |---|---|
   | Byte quota per user | 10000000 |
   | Number of files per user | 100 |
   | Enable cloud support for developers only | On until it has been tried |
   | Auto-Cloud root | `WinAppDataLocal` |
   | Subdirectory | `WipeoutBuggyStore/Saved/Cloud/{64BitSteamID}` |
   | Pattern | `*.json` |
   | OS | Windows |
   | Recursive | No |

   Only this folder. **The saves beside it must never go in,** or Steam would put an older one over a newer one. The name of the first folder is the one the store version saves in, so both change together.
7. **Publish** the changes, or nobody gets them.
8. **Beside the program:** Unreal packs `Engine/Binaries/ThirdParty/Steamworks/.../steam_api64.dll` by itself. A file `steam_appid.txt` must not go to Steam.

**Trying it out:** start Steam with `-console`. `achievement_clear <number> FirstFlip` takes one back, `reset_all_stats <number>` takes all. The F1 page "Achievements" shows who is signed in and when something was last handed over.

- [ ] Earn one: Steam's own sign comes up
- [ ] Earn one without the internet, go online later, and it's there
- [ ] Drive a race: the time is on the leaderboard
- [ ] Play on two computers, one after the other: both have everything
- [ ] Play on two computers without the internet, then start both again twice: both have everything

## App Store

Needs the app in App Store Connect. Game Center and iCloud aren't set up there yet.

1. **In the Apple developer account,** under the app's identifier: switch on "Game Center" and "iCloud" with "Key-value storage". Then make the provisioning profile again.
2. **In the iPhone build,** these entitlements. Xcode fills in the two words in brackets, so neither name is ever written down here:

   ```xml
   <key>com.apple.developer.game-center</key>
   <true/>
   <key>com.apple.developer.ubiquity-kvstore-identifier</key>
   <string>$(TeamIdentifierPrefix)$(CFBundleIdentifier)</string>
   ```
3. **Switch it on in the game:** `GameCenter=1` under `[Stores]` in [DefaultGame.ini](../Game/Config/DefaultGame.ini).
4. **Achievements:** App Store Connect > the app > Services > Game Center. One for each line of [achievements.csv](apple/achievements.csv), with its picture from `apple/icons`. **They can't be changed or taken out once they're live,** so read them once more before.
5. **Leaderboards:** one for each line of [leaderboards.csv](apple/leaderboards.csv).
6. **Add Game Center to the app's version,** with the achievements and leaderboards, before it goes to review.

94 achievements by hand are a lot of clicks. Apple's [App Store Connect API](https://developer.apple.com/documentation/appstoreconnectapi/game-center) can add them from the same list once somebody has a key for it.

- [ ] The game compiles with `StoreApple.cpp` (it never has)
- [ ] The sign-in comes once and can be closed
- [ ] Earn one: it's in Game Center, and only the game's own sign shows
- [ ] Play on an iPhone and an iPad with the same Apple account: both have everything
