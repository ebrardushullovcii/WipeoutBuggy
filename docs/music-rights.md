# Who made the music, and may it be sold?

An inventory from 2 January 2027 of everything you can hear in the main game, for the day it's sold on Steam or in the App Store. Agents wrote it, and it isn't legal advice. The modes that are built apart from the main game aren't in it.

**In short:** only the songs from Google's Flow Music have unclear rights. The game now has an own song for each of them. Before selling, listen to both in F1 → Sound, "Songs of the maps and menus", and then take the ones from Flow Music out.

## What plays where

| Where | From Flow Music, rights unclear | The game's own song instead |
|---|---|---|
| The coast | `music_battle_new`, `music_battle_b_new` | `music_battle_own`, `music_battle_b_own` |
| Redwater | `music_redwater_new`, `music_redwater_b_new` | `music_redwater_own`, `music_redwater_b_own` |
| The giant dam | `music_dam_new`, `music_dam_b_new` | `music_dam_own`, `music_dam_b_own` |
| The cruise ship | `music_ship_new`, `music_ship_b_new` | `music_ship_own`, `music_ship_b_own` |
| The corn field | `music_corn_new`, `music_corn_b_new` | `music_corn_own`, `music_corn_b_own` |
| The airport | `music_airport_new`, `music_airport_b_new` | `music_airport_own`, `music_airport_b_own` |
| The ski valley | `music_ski_new`, `music_ski_b_new` | `music_ski_own`, `music_ski_b_own` |
| The moon, second song | `music_moon_b_new` | `music_moon_b_own` |
| The menus and after a race | `music_title_new` | `music_title_own` |

**No unclear rights found:**

| What | Where it comes from |
|---|---|
| The moon's first song, building, races, the last ride, winning and losing | Made with this project's own code, in `art/sound/source` |
| The older pieces of every map and of the menus | The same. They lost a blind test against the songs from Flow Music, and play only where a newer song is missing or F1 asks for them |
| Some layers inside the songs from Flow Music | The same: layer 4 on the coast, in Redwater and at the dam, layer 5 in the ship's second song, layers 4 and 5 in the corn field, at the airport, in the ski valley and on the moon |
| All 1246 sound effects | The same. Each has its script, and we found none that came from a recording or a library |

## Why the songs from Flow Music are unclear

Google lists commercial use rights, and no sentence forbids a game that's sold. None allows it in so many words either, and nobody promises that a song is unique. The details are in [sound-and-music.md](research/sound-and-music.md#8-rules-for-ai-made-sound). Whoever wants to keep them has to read the terms again on the day of the sale, or ask Google.

## The game's own songs

The tunes, chords and arrangements were written for this game by an AI agent, as code, in [own_songs.py](../art/sound/source/own_songs.py). No generative music model made any of it, and no melody was taken from another song on purpose. Nobody has checked them against a database of known songs.

**The instruments are recordings:** the sound library MuseScore_General 0.2.1, under the MIT License. Some of its parts are public domain or CC0. The license allows use, changes and sale, and asks for one thing: its copyright notice and text have to come along.

- The text is in [recorded-LICENSE.txt](../art/sound/source/recorded-LICENSE.txt).
- `make_zip.py` puts it into the folder "Licenses", and the credits page and `Credits.txt` name the library.
- The library itself isn't in this repo. `recorded.py` fetches it and checks its sum.

## The blind tests

The owner asked that Astra, an AI agent that can hear, judges the songs. It heard each own song next to the one from Flow Music, equally loud, without knowing which was which, and the songs that lost were reworked and heard again. The last answer for each:

| Song | Own | Flow Music |
|---|---|---|
| The coast, first and second | 8 and 8.5 | 7 and 8 |
| Redwater, second | 9 | 7 |
| The dam, first and second | 8 and 9 | 7 and 7 |
| The corn field, first and second | 8 and 8.5 | 7 and 8 |
| The airport, second | 9 | 7 |
| The ski valley, first and second | 8 and 8.5 | 7 and 8 |

- **Redwater's first, the ship's two, the airport's first and the moon's second** had already won or been equal in the first round. After that they were only compared with their own earlier versions.
- **The menus' song** never won: 6 to 8, 7 to 8.5, and 7.5 to 8.5 in the last round, which is "nearly" good enough to sell. What still bothered Astra was a nasal guitar that came back too often in the middle. After that it got fewer bars, and nobody has heard that version. It plays anyway, because its rights are clear.
- Different listeners judged, so compare the numbers in a row, not between rows. Nobody has heard the songs in the game for many minutes.

## Before the game is sold

1. **Compare both** in F1 → Sound, "Songs of the maps and menus". It switches right away, also in the middle of a round. The owner decides.
2. **Take the songs from Flow Music out of the game.** That is finished and only waits for the owner's yes: undo the commit "The songs from Flow Music come back beside the game's own until the owner has compared them" with `git revert`, in one step. It takes out the songs, the switch, the credit and these words. With `git log --grep "come back beside the game's own"` you find it.
3. **Run the import on a copy first.** The removal brings a step with it that deletes `Content/Art/Sound/music_*_new_*` and `music_title_new`, which an older import left behind. Nothing brings them back into that copy of the project.
4. **Until then nothing can be made for the store.** `make_store.py` stops while it finds the songs, the switch or the credit in a build. `python Game/Tools/check_songs.py` says what is left.
5. **On the phone, show the license inside the app.** There's no folder "Licenses" next to an app, so the credits page needs a page with the texts.
6. **Fill in Steam's form about AI** with the draft in [sound-and-music.md](research/sound-and-music.md#8-rules-for-ai-made-sound), which has a version for after the removal.
