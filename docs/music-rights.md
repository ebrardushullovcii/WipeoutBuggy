# Who made the music, and may it be sold?

An inventory from 2 January 2027 of everything you can hear in the main game, for the day it's sold on Steam or in the App Store. Agents wrote it, and it isn't legal advice. The modes that are built apart from the main game aren't in it.

**In short:** we found nothing with unclear rights any more. The songs from Google's Flow Music had them, so they left the game on 2 January 2027, and songs written for this game took their places.

## What plays where

| Where | Songs |
|---|---|
| The coast | `music_battle_own`, `music_battle_b_own` |
| Redwater | `music_redwater_own`, `music_redwater_b_own` |
| The giant dam | `music_dam_own`, `music_dam_b_own` |
| The cruise ship | `music_ship_own`, `music_ship_b_own` |
| The corn field | `music_corn_own`, `music_corn_b_own` |
| The airport | `music_airport_own`, `music_airport_b_own` |
| The ski valley | `music_ski_own`, `music_ski_b_own` |
| The moon | `music_moon`, `music_moon_b_own` |
| The menus and after a race | `music_title_own` |

**Everything else you hear:**

| What | Where it comes from |
|---|---|
| The moon's first song, building, races, the last ride, winning and losing | Made with this project's own code, in `art/sound/source` |
| The older pieces of every map and of the menus | The same. They play only where an own song's file is missing or F1 asks for them |
| All 1246 sound effects | The same. Each has its script, and we found none that came from a recording or a library |

## Why the songs from Flow Music had to go

Google lists commercial use rights, and no sentence forbids a game that's sold. None allows it in so many words either, and nobody promises that a song is unique. The details are in [sound-and-music.md](research/sound-and-music.md#8-rules-for-ai-made-sound).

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
- **The menus' song** never won: 6 to 8, 7 to 8.5, and 7.5 to 8.5 in the last round, which is "nearly" good enough to sell. What still bothered Astra was a nasal guitar that came back too often in the middle. After that it got fewer bars, and nobody has heard that version. It stays in the game, because its rights are clear.
- Different listeners judged, so compare the numbers in a row, not between rows. Nobody has heard the songs in the game for many minutes.

## Before the game is sold

1. **Render the own songs before the import,** see [art/sound](../art/sound/README.md#the-games-own-songs). On a phone nothing else could play.
2. **Delete what an older import left behind:** `Content/Art/Sound/music_*_new_*` and `music_title_new`. The next import of the sounds does it, and nothing brings them back into that copy of the project. So let it run on a copy of `Game/Content` first and look at the lines that start with "deleted": they may name only those 76 sounds.
3. **Ask `python Game/Tools/check_songs.py`,** first without a folder and then with the finished build. `make_store.py` does it too and makes nothing while it finds something.
4. **On the phone, show the license inside the app.** There's no folder "Licenses" next to an app, so the credits page needs a page with the texts.
5. **Fill in Steam's form about AI** with the draft in [sound-and-music.md](research/sound-and-music.md#8-rules-for-ai-made-sound).
