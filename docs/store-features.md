# Achievements, leaderboards and cloud saves

Suggested and built by an agent on 2 January 2027, because the owner wants the game to work properly with Steam and the App Store. How it works, and how to add to it. What somebody has to do in Steamworks and App Store Connect is in [stores/README.md](../stores/README.md).

## The short version

- **The game counts for itself.** Everything earned is in `Trophies.json` beside the save. It works without any store and without the internet, and what somebody did before there were achievements counts right away.
- **The store gets it later.** The game compares what is earned with what the store has, twice a second. Whatever is missing goes over, however long ago it was. There is no list of things to send that could get lost.
- **Nothing in the game knows which store it is.** [Stores.h](../Game/Source/WipeoutBuggy/Stores.h) says what the game wants from a store. Steam, Game Center, a pretend one for F1 and "nobody" stand behind it.

| File | What's in it |
|---|---|
| `Trophies.h` | What there is, what is earned, the counting, the best scores. In the code an achievement is a trophy, because that's shorter |
| `TrophyDesk.h` | The sign on the screen, and handing everything over |
| `CloudSaves.h` | How two saves become one |
| `SaveSteps.h` | Versions of the save files |
| `StoreSteam.cpp`, `StoreApple.cpp` | The two real stores |
| `MenuTrophies.cpp`, `TrophyPage.cpp` | The page from the title, and the two pages in F1 |
| [trophies.csv](../data/trophies.csv), [boards.csv](../data/boards.csv) | The lists |

## Adding one

1. **Add a line to `data/trophies.csv`.** `Stat` is what it counts and `Amount` how many. `All` means every one there is, so it grows with the game.
2. **Count it,** if nobody does yet: `FTrophies::Get().Add("Honks", 1)` for something that adds up, `Best("LongestAir", Seconds)` for the best of one round. Another mode says what it has counted anyway with `FTrophies::Provide("TowerDefense", ...)`, and then all of its past counts too.
3. **Run `python3 stores/make.py`.** It writes the lists for both stores and draws the icons from the game's own pictures.

**Names never change once the game is out,** because the stores know an achievement by its name and can't rename or remove it. The game's own name stays out of all of them, as long as it may still change.

**Together there is room for 100 achievements and 1,000 points.** Wipeout uses 46 and 500, Survival 18 and 155, Tower Defense 16 and 130, Races 12 and 160, and two worth 15 are for all modes, so 6 places and 40 points are left. `sim/check-data.mjs` watches that.

## What counts

- **A round or race with changed rules in F1 doesn't count,** and neither does what F1 gives away. The line "Rounds with changed rules count too" changes that.
- **The tutorial and the short wave lists** don't count for the achievements about a full round.
- **Race times** go to the leaderboard only from the road everybody drives.

## Cloud saves

Saves are the one thing that must never get lost, so they never go to the cloud themselves. **Every computer writes one letter with a copy of its save, and only it writes that letter.** When the game starts, and on the title, it reads the letters of the others and adds what it doesn't have yet. No two computers ever write the same file, so neither Steam nor Apple ever has to ask which save is the right one.

| What | How two become one |
|---|---|
| Cars, drivers, maps, races won, stickers, hats, achievements | There if either has it |
| Levels, stars, records | The better one |
| Rounds, surfers, flips | Counted for each computer and added up, so they're right however often two computers meet |
| Garage points | All points ever earned everywhere, less what the garage costs. An upgrade that was bought on both is only paid once |
| Settings, the last choice, a round that waits | Stay on their computer |

- **Starting fresh** counts for all computers. Another one that still has the old save asks before it follows, and keeps a copy.
- **A newer version of the game** on one computer: the older one leaves its letter alone and says so on the title, until it's updated.
- **Somebody else's Steam account on the same Windows user** gets nothing of this: no achievements and no cloud. Both would share the save on the disk, as they always did, and the first account owns it.
- **Two computers that spend the same points while both are offline** on different things keep both. Nobody loses what they bought for it, and the points don't go below zero.

**Another mode with a save of its own** joins in with `FCloudSaves::Provide`: one function says what goes into the letter, and one adds what another computer has. Tower Defense and Road Trip do that in `ModeTrophies.cpp`:

- **Tower Defense** keeps the better result of every island, job, medal and bench of the workshop. Shells spent on both computers never leave a debt. While somebody is at the board, it waits until they are back on the title.
- **Road Trip** adds up what both computers have driven, beaten and earned, and keeps the best of everything else. Which car, driver and weapon are picked stays as it is on each computer.
- **The Race club** is part of the main save, so `CloudSaves.cpp` joins it: the better of every trophy, medal and duel, the faster of every time trial, and the number of races from both. A cup that is being driven stays on its device, and so do the ghosts.

The largest letter is about 5 kB. iCloud has room for 1 MB and the setup for Steam allows more than that.

## Versions of a save

`SaveSteps.cpp` has a list of steps from one version of a save file to the next. It's empty, because nothing has needed one. A new field never does. When a file really changes its shape, one line there is enough: the old file is copied first, and a save from a newer game is kept as well.

## What the stores allow

Looked up on their own pages on 2 January 2027.

| | Steam | Game Center |
|---|---|---|
| How many | 100 until Valve has seen enough players, then up to 5,000 ([source](https://partner.steamgames.com/doc/features/achievements)) | 100, with 1,000 points together and 100 at most for one ([source](https://developer.apple.com/help/app-store-connect/reference/game-center/achievements/)) |
| Icons | Two each, 256 × 256 | One each, 1024 × 1024 |
| Changing them later | Possible, but players keep what they have | Not once they're live |
| Leaderboards | 10,000, whole numbers ([source](https://partner.steamgames.com/doc/features/leaderboards)) | 100, or 500 in sets |
| Sending | Scores 10 times in 10 minutes, one at a time ([source](https://partner.steamgames.com/doc/api/isteamuserstats)). The game waits 65 seconds between two | No number given |
| Cloud | A folder that Steam copies before and after playing ([source](https://partner.steamgames.com/doc/features/cloud)) | 1 MB and 1,024 keys ([source](https://developer.apple.com/documentation/foundation/nsubiquitouskeyvaluestore)) |

## Testing

- `python3 harness/harness.py trophies` plays several computers with one cloud: in any order, offline for days, two devices at the same time, a save from before all this, with broken and old letters, a full disk, a fresh start, a copied save folder and a newer version. It runs `StoreSteam.cpp` against a small stand-in for Steam too.
- **In the game:** F1, page "Achievements", "Pretend there's a store". It can go offline as well. The page "Cloud saves" can pretend that another device has played.
- **In the real game:** `-MenuTest=trophies` walks through the whole page, earns something on the title, loses a round and takes in news from the cloud.
- **Not tested yet:** the real Steam and the real Game Center. Both need the accounts, see [stores/README.md](../stores/README.md). `StoreApple.cpp` has never been compiled with Apple's tools.

## Ideas for later

- **Leaderboards for daily and weekly games,** as soon as there are such games. Steam can make a new one for each day by itself. Game Center has recurring ones.
- **Cheaters:** scores come from the player's computer, so somebody can fake one. Steam can delete single entries, and only a server of our own could prevent it.
