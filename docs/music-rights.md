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

Astra, an AI agent that can hear, has compared them blind with the songs from Flow Music, twice, without knowing which was which. Of the 16, 10 were good enough to sell in the second round: some beat the song from Flow Music, the others lost by half a point at most or kept the place they had won in the first round. Six were "nearly" good enough (the menus, the coast's first, both of the dam, the corn field's first and the ski valley's first), 7 or 7.5 points out of 10. Those six and four others were changed after that, and the changed versions haven't been heard yet. The owner hasn't heard them, and decides song by song.

## Before the game is sold

1. **Listen to both** and say which own songs aren't good enough yet.
2. **Take the songs from Flow Music out of the game:** their rows in `sounds.csv` and `music_table.py`, their names in `MapMusic.cpp`, and the switch. A song that's only switched off would still be in the files that people buy.
3. **On the phone, show the license inside the app.** There's no folder "Licenses" next to an app, so the credits page needs a page with the texts.
4. **Fill in Steam's form about AI** with the draft in [sound-and-music.md](research/sound-and-music.md#8-rules-for-ai-made-sound), which has a version for after the switch.
