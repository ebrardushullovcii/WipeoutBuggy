# Wipeout Buggy sound

1407 effects in 4650 files and 329 music files, made with code in `source`, without existing melodies. **Two groups aren't pure code:** the new songs, `music_…_new_…`, come from Google's Flow Music, see [New songs](#new-songs). The game's own songs, `music_…_own_…`, are written in code and played by recorded instruments that may be sold with a game, see [The game's own songs](#the-games-own-songs).

**Listen:** open `index.html`, it works without a server. `demo/demo_wave.wav` is one minute of an early wave, `demo/demo_late_wave.wav` a late one with six weapons, four towers and a boss, and `demo/demo_late_wave_2.wav` the same wave with tower breakers. `demo/demo_race_start.wav` is the start of a race.

## How to use the tables

- Files are 48 kHz, 16 bit WAV. Effects are mono, music is stereo.
- `effects/name_01.wav`, `_02` and so on are versions of the same sound. Pick one at random, never the same twice in a row. A sound with one version has no number.
- When the Versions column names something, such as "by tower", don't pick at random. The notes say which number belongs to what. "Step up" means play them in order. In `sounds.csv` that is `VersionPer`.
- **Loudness** is in LUFS and is already in the file. Play everything at volume 1.0 and the mix is right. Effects are measured on their loudest 0.4 s, loops and music as a whole.
- **At once** is the most copies that may play. When it's full, skip the new one, and keep the ones closest to the camera.
- **Gap** is the shortest time between two starts of the same sound, over all sources together.
- **`GroupGapMs`** in `sounds.csv` is the time since *any* sound of the same Group started. Skip the sound if it's shorter. It's 0 for almost everything, and 4000 for the drivers' lines, so nobody has to remember that.
- **Pitch** is the random change for each play.
- **!** marks sounds that must always be heard. They may push out others.
- `sounds.csv` has the same facts for import.

## Mix

- Everything together is about -14.5 LUFS in an early fight and -12.5 in a late one with a boss. That's too loud for a game at home: turn the main output down to 0.35, which is 9 dB, and put a limiter at -1 dB behind it.
- **Turn the engine down by 8 dB.** `EngineSound.cpp` is louder than the whole soundtrack as it is.
- Use 24 effect voices in total, loops not counted. When they are full, skip everything except sounds marked **!**. Drop far sounds first.
- 3D sounds: full volume up to 15 m, then down to silence at 120 m, with less treble far away. Music, menus, XP, the start and clear signals and `beach_loop` are 2D.
- In the building view, silence all 3D sounds and keep `beach_loop`.

## Timing

Sounds that follow an animation start on the frame named in the notes. Where a sound has to hit at a certain moment, that moment was measured in the file and is within 0.025 s of the clip. If a clip plays faster or slower, change the pitch of the sound by the same factor.

## Six weapons at once

Every weapon has its own place, so any six work together. `source/fight.py` plays a late fight and measures it. If you add or change one, keep it in its place:

| Weapon | Its place | Rhythm |
|---|---|---|
| Whale, meteor | Deep boom | Rare |
| Bubble tuba | One low note that fits the music, 75 to 200 Hz | Every 2 s |
| Beach ball | Rubber, 150 to 350 Hz, lower as it grows | Bounces |
| Personal wave | Soft water, 250 to 900 Hz | Every 1.5 s |
| Tornado | A howl going round, 400 to 900 Hz, and a rattling zipper | Long |
| Coconut mortar | Dry wood, 500 to 1400 Hz | Every 3 s |
| Rubber ducks | Squeaks, 700 to 1800 Hz | In groups |
| Boomerang | Chopped swish, 1.2 to 2.5 kHz | Long |
| Sharks | Teeth, 1.5 to 3 kHz | Very short |
| Fire | Snaps, 1.5 to 5 kHz | Long |
| Loud speakers | A round doof, 80 to 110 Hz, with a tiny run of lights on top | On the beat |
| Disco ball | A funk groove in time with the battle music | 2 to 3 s |
| Harpoon chain | Barks, 400 to 800 Hz, and rattling links on top | Every 2 s |
| Giant octopus | A flat wet slap, 400 Hz to 2 kHz | Every 1.3 s |
| UFO | A wobbling hum, 450 to 900 Hz, with toy bleeps | Every 3 s |
| Black hole drain | Gurgling, 200 to 500 Hz, and a burp | Every 8 s |
| Seagull swarm | Short cries, 900 Hz to 1.6 kHz | Every 1 s |
| Crab crew | Tiny ratchets, 1.5 to 3 kHz | Every 1.3 s |
| Inflatable flamingo | A hollow plastic tock, 600 Hz to 1.4 kHz, and a hiss of air | Every 0.5 s |
| Saw wheels | A thin singing ring, 500 Hz to 2 kHz, very quiet | Long |
| Frost exhaust | A sneeze, 700 Hz to 2 kHz, with ice on top | Every 1 s |
| Laser headlights | Two ants humming a fifth, 900 Hz and 1.3 kHz | Long |
| Sunscreen slick | A pump bottle, 300 to 800 Hz | Long |
| Lightning link | Purring, 100 to 300 Hz, with sparks on top | Long |
| Ghost cars | A wavering "woo", 350 to 700 Hz | Long |
| Roof tower | A pop and a baby's giggle, 700 Hz to 1.8 kHz | Every 1.4 s |
| Kraken | A deep bark and paws, 150 Hz to 1 kHz | Every 1 s |
| Dance floor | A sub-bass on the bar, with its own music | Every 3 s |
| Alien abduction | A wet vacuum cleaner, 200 to 700 Hz, and a nagging mother on top | Every 5 s, long |
| Flamingo blender | A music box, 1 to 2.5 kHz, in time with the battle music | Long |
| Ghost army | Giant babies, 180 to 500 Hz: BOO, HOO | Every 0.6 s |
| Storm grid | Purring thunder, 60 to 250 Hz, with sparks on top | Long |
| Crab bombers | Tin propellers, 250 to 600 Hz, spanners and very small engines | Every 1.5 s |
| Slip and slide | A coffin with bottles on ice, 700 Hz to 1.6 kHz | Long |
| Sharknado, fire tornado | Each plays its own music in time with the battle | Long |
| Meteor shower | Deep wooden cracks | In groups of five |
| Nuclear ducks | Three gulps going up, then a soft boom | In groups of six |

**Mini evolutions** keep the place of their weapon and are quieter than the super weapons. Their loops replace the loop of the weapon, the notes say which. `evolve` is the one short jingle for all of them.

| Evolution | Its place | Rhythm |
|---|---|---|
| Dinosaur Boots | Wet rubber, 90 to 300 Hz | Every 0.6 s |
| Angry Palm | Grumbling, 300 to 700 Hz | Every 1 s |
| Joyride | The UFO's hum with wind and a scarf | Long |
| Walkabout | Lips and bath water, 150 to 500 Hz | Long |
| Finders Keepers | A gull's laugh and an angry kettle, 900 Hz to 1.7 kHz | Every 1 s |
| Wobbly Tower | Creaking and small feet, 500 Hz to 2 kHz | Long |
| Frying Pan | Sizzling, 2 to 4 kHz | Long |
| Walkies | A growl, 100 to 500 Hz | Long |
| Sticky Ball | Chewing gum, 300 to 900 Hz | Long |
| Dizzy Board | Chopped wind, 500 Hz to 1.5 kHz | Long |
| Gulp | A throat, 150 to 500 Hz, and a squeak down a neck | Every 1 s |
| Loose Screws | A thin ring that rolls, 600 Hz to 1.8 kHz | Long |
| Conga Line | Hand drums, maracas and a crowd, on the beat | Long |
| Wall of Sound | A round doof, 80 to 200 Hz | Every second beat |
| Nest Egg | Cracking shells and a whistle, 700 Hz to 2 kHz | In groups |
| Bubble Wrap | Soap skin, 300 to 900 Hz, with tiny pops | When you're attacked |
| Bouncy Whale | A snore in a bubble, 90 to 400 Hz | Long |
| Day Out | Squeaky booties, 700 Hz to 1.6 kHz | Rare |
| Gift Wrap | Paper and a dog, with complaints from inside, 300 to 900 Hz | Long |
| Grabby Water | Two slaps of water, 200 to 900 Hz | Every 2.5 s |
| Hall of Mirrors | Six glass notes in a row, 900 Hz to 2.4 kHz | Every 0.5 s |
| It's Catching | Sneezes, 700 Hz to 2 kHz, and a squeaky nose | In groups |
| Juggling Act | A drum roll and a hand every 0.5 s | Long |
| Spare Sheets | A flap and a small high BOO, 500 Hz to 1.1 kHz | Every 1 s |
| Static Cling | A wooden peg that bites, 600 Hz to 1.8 kHz | Every 0.5 s |
| Strike! | A rolling ball, 90 to 350 Hz, and wooden pins | In groups |
| Synchronised Sharks | A music box, one snap, six splashes | Every 5 s |

Up to about 2.5 kHz a late fight is full, above that there is room. So sharks, tornadoes, the fan and the freezer each have one small bright detail between 3 and 4.5 kHz: tooth tips, a rattling zipper, blade ticks, ice crystals. Their strength is `LIFT` in `effects.py`. The number of enemies must never make a weapon louder. **At once** and **Gap** count for the whole game, not per enemy.

## Music in the game

1. Start all five battle layers together and in sync, with 2 to 5 silent. Change only their volume. Unreal plays 32 sounds at once and drops the quietest first, and a layer that was dropped comes back from the beginning of the song. `LoopVoice` in `SoundBoard.cpp` keeps music from being dropped.
2. **When:** play layer 1 on the last hit of `wave_start`, 2.05 s after it begins. Open a layer on the next bar (every 1.5 s) with a 0.05 s fade, and close it over 3 s.
3. **How wild:** surfers near the buggy or tank ÷ 100, plus 0.3 if the tank was hit in the last 5 s. Layer 2 from 0.15, layer 3 from 0.4, layer 4 from 0.75. Keep a layer open for at least 12 s. The last rush opens all four.
   **Boss:** layer 5 comes on with the bar after `van_entrance` or `tiny_entrance`, whatever the other layers do, and keeps 1 to 3 on. It goes off over 3 s when the boss is beaten.
4. **Building view:** cross to `music_build` over 0.6 s at the same position. Both are 72 s long and share the beat and the scale, so the cross stays in time. The chords differ, so keep it short.
5. **All clear:** on the next bar, fade the battle music in 0.06 s and play `wave_clear`.
6. **Second pieces:** `music_battle_b_…`, `music_redwater_b_…` and `music_dam_b_…` are used exactly like the first ones. Odd waves play the first piece, even waves the second. If a wave takes longer than 72 s, cross to the other one over 0.05 s right at the end. The last wave always plays the first.

**What the game's code does today and what it should change is in [in-the-game.md](in-the-game.md).**

7. **Races:** start `music_race` on GO. **Title, garage and map:** `music_title`.

These numbers are proposals, tested in the demo mix but not in the game.

## Redwater, the second map

- `music_redwater_1_groove` to `_5_boss` replace `music_battle_…` with exactly the same length, tempo, bars and rules. Only the name changes with the map.
- `redwater_loop` replaces `beach_loop`. The later maps have `dam_loop`, `place_corn_loop`, `place_airport_loop`, `place_ski_loop` and `place_moon_loop`.
- `music_build` and the ice cream truck's jingle work on both maps. They share the beat and most notes.
- The shark rider and the kite captain are made from their moves in `data/boss_moves.csv`. Their models were not finished, so check the timing once they are in.

## The five newer maps

Each has two pieces of its own: `music_ship_…` and `music_ship_b_…`, and the same with `corn`, `airport`, `ski` and `moon`. Same length, tempo, bars, layers, loudness and rules as `music_battle_…`, and only notes that fit the weapons. Before, these maps borrowed pieces from the first three, and F1 → Sound still brings those back.

| Map | First piece | Second piece | Its boss brings |
|---|---|---|---|
| Ship | Calypso with steel pans and the ship's horn | A mambo with a plunger trumpet and the bosun's pipe | The kitchen crew with its pots |
| Corn | A barn dance: banjo, jug, fiddle and a cow | A slow stomp with a harmonica | The hen house |
| Airport | A bossa nova with a flute and the gate chime | A samba with two elegant singers | A sighing queue and a trolley |
| Ski | An accordion, cow bells, a yodel and an alphorn | A gallop with sleigh bells and a glockenspiel | A clock and its cuckoo |
| Moon | A theremin, satellites and long jumps, at half speed | Low-gravity disco | A growling stomach |

**In the breaks** (bars 26 and 28, about 38 seconds in) the band stops and the place answers: the horn, the cow, an announcement, the yodel, a satellite. They're part of layer 1, so they come even in a quiet wave.

The WAVs of these ten pieces aren't in Git, because they'd make it 0.7 GB bigger for good. They're in five zips, `new-map-music-ship.zip` and so on, which travel outside the repo: unpack them into `art/sound/music`, and Git ignores them there. Or make them again, which gives the same sound: `ship.py`, `corn.py`, `airport.py`, `ski.py` and `moon.py`, started in `source`, about three minutes when all five run at once. They need Python with numpy, scipy and numba. `sha256sum -c new-maps.sha256` in `music` compares the files. Another processor or other versions of the packages may round differently: then the sums differ, and `check.py music` says whether the sound is right. Without them the import still works, and each map plays what it borrowed before. The game's log says what each map picked, such as `Battle music: Ship, wave 2: music_ship_b`, and adds which piece was missing. To hear the layers together, run `source/demo_places.py` with the names of the maps.

## Tower Defense and Road Trip

Both modes have songs of their own, **all made with code**: no samples, no libraries, no existing melodies. `tide.py`, `trip.py` and `trip_lands.py` hold them, `modes_band.py` what they share. They keep to the maps' rules: 72.0 s, 160 beats a minute, five layers, the same loudness, the notes of E minor or G major.

| Song | What it is | When |
|---|---|---|
| `music_tide_…` | The guard of the sandcastle: a toy march with a tuba and hammers | Tower Defense, every fourth wave from the first |
| `music_tide_b_…` | The bucket brigade: ska with two trombones | Every fourth wave from the third |
| `music_tide_king_…` | The king dances: a tango with castanets | Waves with the king |
| `music_tide_build`, `_win`, `_lose` | Marimba and a hammer in no hurry, and two endings | Between waves, at the end |
| `music_trip_coast_…` and ten more | Each land's own song, with one musician too many | The first song in a land |
| `music_trip_…` | Windows down: road rock with a bottle neck guitar | In turn with the land's song |
| `music_trip_b_…` | The night shift: disco on a surf board | The same |
| `music_trip_last_…` | The last exit: half as fast, twice as heavy | The last boss |
| `music_trip_garage`, `_win`, `_lose` | A lazy funk from the garage radio, and two endings | Garage, at the end |

In between, the modes play the maps' older pieces, never their own newer songs (`_new_` and `_own_`). `ModeMusic.cpp` picks them, and F1 → Songs of the modes brings one to stay. The WAVs aren't in Git, like those of the five newer maps: run `tide.py`, `trip.py` and `trip_lands.py` in `source` (about four minutes with `WORKERS=4`), and `sha256sum -c mode-songs.sha256` in `music` compares them. Until they are imported, the map's older pieces play.

## New songs

Since 26 December 2026 the music comes from Google's Flow Music where it wins. A new song and the map's own piece are heard blind, without knowing which is which, and the better one goes into the game. So far these have won:

| Song | Plays instead of | Still made with code |
|---|---|---|
| `music_battle_new_…` | `music_battle_…` on the coast | Layer 4 |
| `music_battle_b_new_…` | `music_battle_b_…` on the coast | Layer 4 |
| `music_redwater_new_…` | `music_redwater_…` | Layer 4 |
| `music_redwater_b_new_…` | `music_redwater_b_…` | Layer 4 |
| `music_dam_new_…` | `music_dam_…` | Layer 4 |
| `music_dam_b_new_…` | `music_dam_b_…` | Layer 4 |
| `music_ship_new_…`, a calypso | `music_ship_…` | Nothing |
| `music_ship_b_new_…`, a mambo | `music_ship_b_…` | Layer 5 |
| `music_corn_new_…` | `music_corn_…` | Layers 4 and 5 |
| `music_corn_b_new_…` | `music_corn_b_…` | Layers 4 and 5 |
| `music_airport_new_…` | `music_airport_…` | Layers 4 and 5 |
| `music_airport_b_new_…` | `music_airport_b_…` | Layers 4 and 5 |
| `music_ski_new_…` | `music_ski_…` | Layers 4 and 5 |
| `music_ski_b_new_…` | `music_ski_b_…` | Layers 4 and 5 |
| `music_moon_b_new_…` | `music_moon_b_…` | Layers 4 and 5 |
| `music_title_new` | `music_title` in the menus and after a race | Nothing |

The moon's first piece, `music_moon_…`, won against the new song and stays.

Maps that borrow another map's pieces in F1 still get the earlier ones.

The new songs were generated, so never say in the game, its credits or its docs that somebody composed or played them. What Google's terms say is in [sound-and-music.md](../../docs/research/sound-and-music.md).

- **To get the files:** they aren't in Git, like the ones above. In the draft release `workshop-files` they are called `<map>-new-layers.zip` and `<map>-b-new-layers.zip`, for the corn field, the airport and the ski valley. The coast, the dam and Redwater have new boss layers, so take their zips that end in `-2`. The ship has `ship-new-layers-2.zip` and `ship-b-new-layers.zip`, the moon only `moon-b-new-layers.zip`, and the menus `title-new-music.zip`. In `source`, run `python bring_song.py` with their paths. It checks them against `music/new-songs.sha256` and puts them into `music` under their new names. Without them the earlier piece plays.
- **To go back:** F1 → Sound, a line for each map, such as "The coast's music", and "The menus' music".
- **To add a song:** its files need the names, length, tempo and format of the piece they replace. Run `bring_song.py --add` with the zip, then follow the comment at `Songs` in `MapMusic.cpp`, and add the rows to `music_table.py` and `sounds.csv`.
- **Leave the levels alone.** Layers 1 and 2 of a song share the same drums, so they only sound right together as they are. All five layers together come to between -16.4 and -17.3 LUFS. The highest peaks are -0.3 dB in the mambo, -0.4 in the coast's first song and -0.9 in the calypso.
- **The notes:** apart from the calypso, every new song keeps to the notes of the piece it replaces. The calypso is in G major with an F natural instead of F sharp in the bass, in 12 of 48 bars, and a B flat in two. Against that, the tuba, the disco ball, the loud speakers and the ice cream truck never play an F sharp. The conga line, the flamingo ballet, the synchronised sharks, the leader's march and the can-can have a few short ones, so now and then one rubs for a moment. `music_build` has F sharps too, but it only plays between waves and while you build.

## The game's own songs

Written on 2 January 2027 so that the game can be sold without the songs from Flow Music: two for each map, the moon's second, and one for the menus. They play instead of `music_…_new_…`. Astra, an AI agent that can hear, compared both blind, song by song. How that went is in [music-rights.md](../../docs/music-rights.md). Where everything comes from and what its license asks for is there too.

| Map | First song | Second song |
|---|---|---|
| The coast | `music_battle_own_…`, a surf band | `music_battle_b_own_…`, a twist with a saxophone |
| Redwater | `music_redwater_own_…`, a western with a trumpet and a whistler | `music_redwater_b_own_…`, outlaws with a muted trumpet |
| The dam | `music_dam_own_…`, a big band after a spy | `music_dam_b_own_…`, a court orchestra with a drum kit |
| The ship | `music_ship_own_…`, a calypso with steel drums | `music_ship_b_own_…`, a mambo |
| The corn field | `music_corn_own_…`, a barn dance | `music_corn_b_own_…`, a stomp with a harmonica |
| The airport | `music_airport_own_…`, a bossa nova | `music_airport_b_own_…`, a samba |
| The ski valley | `music_ski_own_…`, a polka | `music_ski_b_own_…`, a gallop with sleigh bells |
| The moon | `music_moon_…` stays | `music_moon_b_own_…`, a disco |
| The menus | `music_title_own`, a whistler with a ukulele | |

- **To get the files:** their WAVs aren't in Git. In `source`, run `python recorded.py` once, which fetches the instruments (330 MB), and then `WORKERS=4 python own_songs.py`, about three minutes. `sha256sum -c own-songs.sha256` in `music` compares the result. Another processor may round differently: then `check.py music battle_own` and so on says whether the sound is right. Without the files the songs from Flow Music play.
- **To go back:** F1 → Sound, "Songs of the maps and menus". "Battle music" plays any single one on any map.
- **Everything else is the same as before:** length, tempo, bars, layers and the notes that fit the weapons. All five layers together come to about -17 LUFS.
- **To change a song:** its tune, chords and band are a few lines in `own_songs.py`. `python own_songs.py look` lists the notes that don't belong to their chord.

## Engines

The buggy's engine is made by the game's code. All other cars use loops, on the same values: `Rpm` (0.18 standing, 1.0 flat out), `Load` and `Boost`. `engines.csv` has all the numbers, `mix()` in `source/demo_cars.py` is this recipe as working code.

1. **Speed.** All three loops of a car always run at the same number of explosions per second: `FiresBase + FiresPerRpm × Rpm`. So the pitch of each loop is that number divided by the same formula with its own Rpm (`IdleRpm`, `DriveRpm`, `FullRpm`).
2. **Volume.** `_drive_loop` takes over from `_idle_loop` between `DriveFrom` and `DriveTo`, `_full_loop` from there between `FullFrom` and `FullTo`. Use the square root of the share, so it stays equally loud.
3. **Gas.** Without gas multiply the volume by `VolumeNoGas` and put a low-pass at `LowPassNoGas` Hz. With full gas 1.0 and `LowPassGas`.
4. **Boost.** `_boost_start` once, and `_boost_loop` on top of the engine while it lasts. The pitch of the boost loop stays 1.0.
5. **Gears.** `Gears` in the table says how many you hear. With 0 the car has none: `Rpm` just follows the speed, `0.18 + 0.82 × speed / top speed`. That's for the bumper car's electric motor, the swan's pedals and the limousine's very polite automatic.
6. **Letting go of the gas** plays one `_pop` or `_lid`, if the car has any.
7. **From the game's code** keep wind, tires, splash and the trick chime. Switch off the engine tone, boost and thump for these cars.

The loops are as loud as the buggy after its 8 dB, so play them at volume 1.0.

**The jingle** of the ice cream truck always plays. It is as long as the battle music and shares its beat and notes, so start it together with the music and leave it running. It is quiet on purpose and changes every 6 s.

**The shopping cart** has no engine worth the name. Its three loops are the rattling basket and the one wheel that always squeaks, on the same rules.

**The five newest cars** follow their jokes:

| Car | Engine | When you let go of the gas |
|---|---|---|
| Lawnmower | One small, rattling cylinder on a tin roof, with the knives humming under it. Standing still, the gnome bobs on his spring | It coughs |
| Bumper car | A humming transformer and a singing electric motor, with crackles from the pole | The pole loses the current: bzzt |
| Swan boat | No engine: squeaking pedals, a ticking chain and the water she carries around. Standing still she only rocks | A short, annoyed honk |
| Dragster | Eight open pipes that don't agree with each other. Shakes even standing still | Fire bangs out of the pipes |
| Stretch limo | Twelve cylinders behind velvet, almost silent. Behind the closed window there's a party | The glasses on the bar slide and clink |

Their tricks bring nine sounds of their own: `mower_blades`, `mower_burp`, `bumper_bell`, `bumper_boing`, `swan_honk`, `swan_flap`, `dragster_parasol`, `limo_carpet_out` and `limo_carpet_rolls`. Everything else in these tricks uses sounds that already exist. `SoundBoard.cpp` has the list.

## The finds and King Kelvin

- **The Golden Duck:** start `duck_quack_loop` when she sits on the roof and stop it only for `duck_offended`, `duck_beam` and `duck_leap`.
- **The Wheel:** one `wheel_tick` for each peg that passes, so the rattle always fits the speed. Stop `wheel_music_loop` before `wheel_cheat`.
- **Gnorman:** `gnorman_too_small` is one file with all its silences. Keep everything else quiet from 5.6 to 10.2 s, or the joke is gone.
- **King Kelvin:** each move is one file that starts with its clip. `king_wave` warns for two seconds, then `king_wave_loop` rolls with the wave until `king_wave_break`.
- **His fall:** stop the music at once and play `king_wipeout`. It has near silence from 0.9 to 1.5 s, and its last second is only the shadow of the ultimate wave. The breaking wave behind him is `ultimate_wave_breaks`.

## The giant dam

The times are the ones in [finale.md](../map-dam/finale.md).

**A falling lake,** seconds after the wave is beaten:

| Second | Play |
|---:|---|
| 0 | `dam_horn` |
| 1 | `king_sip` |
| 2 | `lake_falls`. Over the same 12 s cross from one `far_wave` loop to the next |
| 14 | `road_open`, and 2 s later `king_burp`, number 1 to 3 |

**Wave 15:** stop the battle music and play `king_rides_down`, then `king_entrance` at 5.0 s. Cross to `far_wave_5_loop` when he shoots up. Below 66% health add `far_wave_crumbles`, below 33% `far_wave_leans`. `lake_flood_in` and `lake_flood_out` are the two floods.

**He is beaten,** seconds after his health is zero:

| Second | Play |
|---:|---|
| 0 | Stop the music within 0.04 s. `king_wipeout` |
| 2.4 | `ultimate_wave_breaks`. It breaks at second 7.0 |
| 7.6 | `music_ride` and `ride_board_loop` |
| 9 to 24 | `plughole_loop` in 3D, `ride_cheer` and `tsunami_ride` left and right |
| 27 to 29 | `ride_awning` for each awning |
| 31 | `tank_happy`, and `king_float_loop` on the king |
| 35.0 | `dam_cracks` |
| 38.6 | `dam_bursts`. Fade `ride_board_loop` out in 0.1 s |
| 39.0 | `guard_snore`, because the music holds its breath |
| 39.6 | `camera_click`, and cut everything except the music within 0.03 s |
| 41.8 | `music_win` |

- `king_wipeout`, `ultimate_wave_breaks` and `music_ride` belong together. If the first half second runs in slow motion, start `king_wipeout` later, so that its pop at 0.83 s still meets the plug, and move everything after it by the same time.
- **Skipping the ride:** fade everything in 0.2 s, then `camera_click` and `music_win`.
- `ride_ring` counts up: play number 1 for the first ring you get, whichever it is. `ride_lift_call` and `ride_lift_jump` go by lift.

**He wins:** `tank_burst` at 0, `king_sip` at 2.5, `king_fanfare` at 4, `ultimate_wave_swallows` at 4.7, `music_lose` at 7.5, `camera_click` at 9. If the tank bursts before wave 15, play `far_cheer` when his wave jumps.

## The five bosses of the new maps

One group and one file each: "Boss: lord thermidor", "Boss: big brenda", "Boss: excess baggage", "Boss: cuckoo klaus" and "Boss: planet gouda". The game asks for them in `FreshBosses.cpp`, `FreshFights.cpp` and `FreshBossCues.inl`.

- **A warning and its hit are two sounds,** because a tower can stop a boss in between. The warning starts on the first frame of a move, the hit when it lands. Only the swing at the tank is one sound with the hit inside.
- **Hits on them say whether you're doing it right.** Thermidor's shell knocks and his belly booms, Brenda's feathers swallow a shot until you hit her from behind, and Gouda's ring rings until it's broken.
- **Klaus is a clock you can hear.** `klaus_tick` and `klaus_tock` get louder in the last 4 seconds. The game raises the second and third `klaus_cuckoo` by 15% each, and every further `gouda_ring` by 8%, so they have no random pitch of their own.
- **The three suitcases hit the tank at the same moment,** so `baggage_attack_middle` starts 0.27 s later than the big one's, and `baggage_attack_small` 0.73 s later.
- **Loops:** `thermidor_roll_loop`, `thermidor_belly_loop`, `brenda_stare_loop`, `baggage_wheels_loop`, `baggage_run_loop`, `baggage_down_loop`, `baggage_hang_loop`, `klaus_dizzy_loop`, `klaus_stopped_loop`, `gouda_feet_loop`, `gouda_inhale_loop` and `gouda_float_loop`. All of them are in 3D on the boss.

## The five towers from the first model brief

One group and one file each: "Auntie Ouch" (`ouch.py`), "Sublet" (`sublet.py`), "Tank Topps" (`topps.py`), "Norbert" (`norbert.py`) and "Clamantha" (`clamantha.py`). The game asks for them in `SoundBoard.cpp`.

- **They speak without words,** each with one voice: `auntie`, `agent`, `host`, `guide` and `diva`. The line in the table is what they mean.
- **Long moves are one sound from frame 1,** with the moments inside: `sublet_hotel`, `sublet_posts`, `topps_signs`, `topps_home_game`, `clam_pays`, and everything that knocks them out or brings them back. If a move gets other timings, its sound has to follow. The times are in the notes of the table.
- **A hit is a sound of its own** and starts when it lands: `sublet_slam`, `sublet_sits`, `sublet_delivered`, `clam_snaps`, `clam_briefcase`, `topps_boss_shirt`.
- **`ouch_bell` is one ring.** The bell swings three times, and each ring takes another version.
- **`norbert_talks` starts 0.3 s late in the game,** because that's when he opens his mouth.
- **Two ways to be knocked out:** `norbert_knocked` when he falls over, `norbert_nods_off` when he is too big for that.
- **Loop:** `sublet_drive_loop`, in 3D on the camper van for as long as it drives. His other homes walk, with `sublet_step`.

## The two big events

Every second is in the notes of the table. **All of it is 2D unless the note says otherwise.**

**Storm tide on the coast** (group "Storm tide"), after wave 10:

| When | Play |
|---|---|
| Waves 4, 7 and 10 end | `barry_puffs` 01, 02, 03, on Barry |
| Second 0 | `tide_ooh` and `tide_rises`. He sits down at second 14, where the file ends |
| Wave 11 | `tide_wave_loop` on each big wave for 9 s, then `tide_wave_breaks`. `tide_sweep` for each surfer you sweep off, `tide_munch` about every 10 s |
| Wave 11 is beaten: second 0 | `tide_score`. 01 is 3 points, 08 is 10 points |
| 1.5 | `tide_laughs`, and `popcorn_lands` for each piece |
| 3 to 13 | `tide_falls`, then `barry_deflates` |

**The Drop in Redwater** (group "The Drop"):

| When | Play |
|---|---|
| Wave 8, the boss lands a hit | `flood_wobbles`, on the tap |
| Second 0 | `flood_plip`. Fade the music out before it, and **keep everything quiet until second 3.** The silence is the joke |
| 3 to 17 | `flood_rises` |
| 15 and 18 | `regatta_wakes`, `regatta_starts` |
| Wave 9 | `regatta_loop` on the three closest boats, started together with `Rower_Row`, one stroke per 1.2 s. `regatta_knocks`, `regatta_head`, `regatta_chest`, `regatta_jump`, `river_splash` when they happen |
| Wave 9 is beaten: 0 to 11 | `flood_slurps`, the pop is at 11.0 s |
| 11.5 | `flood_hiccup` |

## Car tricks

- **Belly flop:** `flop_falls`, `flop_lands`, 0.25 s later `flop_judges`, and `flop_judges_leave` at the end. They replace the truck's own landing sounds.
- **Giant scoop:** `scoop_falls`, `scoop_lands`, `scoop_fight_loop`, `scoop_shrinks` at each new stage, `scoop_bursts`.
- **Wheelie:** `wheelie_up`, `wheelie_loop` with the pitch rising to 1.12, then `wheelie_down` or `wheelie_falls`.
- **Hammer throw:** `hammer_spins` for 2 s, then `hammer_throw`.
- **Crowd surfing:** `crowdsurf_up`, `crowdsurf_loop`, `crowdsurf_down`.
- `trick_ready` when the button can be used again.

## Car effects

Wet socks, grudge, show-off, snacks and cactus hug. In `CarEffects.cpp`, one line takes all five: `SquelchSound = "socks_squelch"`, `ScratchSound = "grudge_scratch"`, `ScoreSound = "show_score"`, `BiteSound = "snack_bite"`, `PrickSound = "hug_prick"`. The volumes and pitches next to them (0.4 and 1.2 to 1.5, 0.3 and 1.3 to 1.6, 0.8 and 1.35) were for the borrowed sounds. Set them to 1.0 for these.

## Merge effects

One for each super weapon, on top of the sounds it already has. The Use text starts with the weapon.

- **They come at 0 s of the effect**, 2D when the whole map is affected (`bigone_siren`, `bigone_wave`, `moon_…`, `drop_…`), otherwise in 3D.
- **Counting up:** `smoothie_glass` 1 to 12, `pitstop_part` 1 to 5 and `foamparty_goes` 1 to 8 climb, so you hear how far it is.
- **On the music:** start `drop_build_up` on a bar. It's two bars long, and `drop_drops` is on the next one.
- **If an effect is switched off** in the F1 menu, its sounds are off, too.

## Merged towers

`towers_merge` when two become one. For everything the two towers could do before, keep their own sounds. All fourteen work the same way:

1. **The attack is one single file.** It starts on frame 1 of the attack clip and includes everything that happens in it, so there's nothing to line up: `speedtrap_attack`, `flume_ride`, `slushie_attack`, `frankenfridge_attack` and so on. For Dunk Tank, Wacky Walter, Bug Zapper and Free Samples: `dunk_attack`, `walter_slaps`, `zapper_attack`, `samples_attack`.
2. **The four with Big Phony** also throw the handbag. `dunk_bag`, `walter_bag`, `zapper_bag` and `samples_bag` start with the throw clip, then `bag_flies`.
3. **`_knocked`** starts with the KnockedOut clip.
4. **The surfers' own sounds** (`dunk_wet`, `walter_look`, `zapper_lured`, `samples_lick`, `samples_stuck`, `samples_free`) are for a few of them, not for all. The table has the limits.
5. **`walter_loop` and `zapper_loop`** run while the tower stands there, and stop during an attack.
6. **The two with Max Volume** have `flow_` and `coach_` for the attack, the surfers (`_caught`), `_knocked`, `_revives` and `_idle`, which starts 2.0 s into the idle clip. Their other moves borrow: `whirlpool_laugh`, `whirlpool_gulp`, `whirlpool_offended`, `ramp_score`, `ramp_coach`.

## Big Phony's bag, and things you throw

- **The bag:** `decoy_bag_take`, then one of the throws (`decoy_purse_throw`, `decoy_bag_throw`, `decoy_bag_punch`, `decoy_bag_shop`), `bag_flies` when it's off, `bag_lands`, `bag_fight_loop`, `bag_strains_loop`, `bag_bursts`. On frame 9 of the burst `bag_pops_out` for the next one, and `bag_teeth_out`, `bag_teeth_loop`, `bag_teeth_gone` at the very end.
- **The springboard** works for everything you'll throw: `board_out`, `board_bends_loop` while you hold, `board_fling` and `board_away`. For a tap only `board_flick`.
- **Grandpa:** `grandpa_sleeps_loop` flies along with him, then `grandpa_lands`, `grandpa_wakes`, `grandpa_shouts`, `grandpa_folds`, `grandpa_stomps_loop`.

## After listening to real play

Ten recordings of 15 seconds each were heard twice, without knowing what the other round said. Only what both rounds heard was changed, in small steps, and every step has a line in F1 → Sound:

| What | Change |
|---|---|
| `chest_appear`, it whistles through everything | -1.5 dB |
| `tower_alarm` | +2 dB |
| `car_repair`, it hid the alarm | -2 dB |
| `tower_upgrade` in a fight | +2 dB |
| `ui_click` in the quiet building view | -1.5 dB |
| `cannon_flood` and `fan_category6`, they cover everything for seconds | Full strength at first, then -3 and -2 dB |
| `surfer_bonk` and `tough_hit` | 40% rarer when more than five come in a second |
| `race_overtake` and `race_overtaken` | At most every 1.5 s, and nothing if you're back in the same place |
| The buggy's and every other car's engine | -4 dB and a little duller at steady speed, back at once when you speed up |

The files stay as they are. What both rounds want to keep: the music and its level, the near silence while you choose a card or build, the drivers' voices, the soft first weapon and the first hit of every big one. Two other alarms for the towers were tried and lost to today's.

**How loud a new game starts:** Everything 50%, Music 70%, Engine 60%, Weapons and fights 80%, your driver's voice 80%. A limiter (`SoundLimit.cpp`) sits behind everything, so the densest moments are held below the point where they would crackle.

## The drivers

`<driver>_start`, `_boost`, `_jump`, `_ouch`, `_win` and `_lose` for all ten, always 2D and only for the one at the wheel. **Never more than one at a time, and at least 4 s apart**, except for `_ouch`. The table says so in `GroupGapMs`. They are meant to be missed when they're gone, so rather play too few than too many. The names are the ones of the folders in `art/drivers`, with Kevin as `kevin`.

## The race

1. **Start:** play `race_countdown`. 3, 2, 1 and GO are 1.0 s apart. Start `music_race` on the same sample as GO. `race_crowd_loop` runs at the gate, `race_crowd_cheer` comes at GO.
2. **Rivals:** each vehicle has its own `_engine_loop`, `_pass` and `ram_` sounds: `dart` is the rocket surfboard, `float` the flamingo kart, `tug` the shark boat. Behind the camera an engine is 4 dB louder than in front.
3. **Ramming:** `_light` up to 5 m/s difference in speed, `_hit` from 5 to 12, `_off` above that or when a racer leaves the road. Play the sound of the rival, `car_hit` only when you lose health.
4. **Bridges:** `bridge_creak` (1.6 s), `bridge_fall` (0.9 s), `bridge_crash`, and `bridge_flat` if somebody was under it. If a bridge falls sooner, cut the creak, not the fall.
5. **Finish:** 300 m before the line `race_final` on the next bar (every 1.333 s), then `race_final_loop` in time with the music. On the line stop both and play `race_finish_win` or `race_finish_lose`.

The speeds and distances are proposals.

## Effects

### Buggy

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `personal_wave` | The buggy's starting weapon rolls out, levels 1 and 2. Play on every shot. | 8 | no | 1.0 s | -27 | 2 | - | ±8% | Every 1.3 to 1.8 s for the whole round, so it stays soft and low. Never play the same version twice in a row |
| `personal_wave_big` | The same weapon from level 3: a second wave and later a full ring. Use instead of the small one. | 6 | no | 1.2 s | -25 | 2 | - | ±8% |  |
| `car_hit` **!** | A surfer hits the buggy. | 6 | no | 0.2 s | -22.5 | 2 | 150 ms | ±8% |  |
| `car_critical` **!** | The buggy drops to 30 health or less. Once, then start the loop. | 1 | no | 1.3 s | -18 | 1 | - | - |  |
| `car_critical_loop` | Runs quietly while the buggy has 30 health or less. | 1 | yes | 2.4 s | -33 | 1 | - | - |  |
| `car_wrecked` **!** | The buggy falls apart and the round is lost. | 1 | no | 3.8 s | -14 | 1 | - | - | Start music_lose 1.8 s later |
| `car_repair` | The drive-thru garage works on the buggy. Exactly 4 s, like the repair. | 1 | no | 4.0 s | -21 | 1 | - | - | Stop with a 0.2 s fade if the player leaves early |
| `car_repair_done` | The buggy is as good as new. | 1 | no | 1.1 s | -18 | 1 | - | - |  |
| `boost_full` | Your boost is full. | 3 | no | 0.6 s | -25 | 1 | 3000 ms | ±2% | 2D, with the pulsing surfboard. Not again before half of it was used |

### Drivers

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `nana_nitro_start` **!** | Nana Nitro is at the wheel. For the driver screen and the first wave. | 2 | no | 1.1 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `nana_nitro_boost` **!** | Nana Nitro boosts. | 4 | no | 0.8 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `nana_nitro_jump` **!** | Nana Nitro is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `nana_nitro_ouch` **!** | Nana Nitro gets hit. | 4 | no | 0.4 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `nana_nitro_win` **!** | Nana Nitro has won. | 2 | no | 1.5 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `nana_nitro_lose` **!** | Nana Nitro has lost. | 2 | no | 1.1 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `big_tuna_start` **!** | Big Tuna is at the wheel. For the driver screen and the first wave. | 2 | no | 1.3 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `big_tuna_boost` **!** | Big Tuna boosts. | 4 | no | 0.8 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `big_tuna_jump` **!** | Big Tuna is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `big_tuna_ouch` **!** | Big Tuna gets hit. | 4 | no | 0.4 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `big_tuna_win` **!** | Big Tuna has won. | 2 | no | 1.8 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `big_tuna_lose` **!** | Big Tuna has lost. | 2 | no | 1.3 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `dj_coconut_start` **!** | DJ Coconut is at the wheel. For the driver screen and the first wave. | 2 | no | 1.2 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `dj_coconut_boost` **!** | DJ Coconut boosts. | 4 | no | 0.9 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `dj_coconut_jump` **!** | DJ Coconut is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `dj_coconut_ouch` **!** | DJ Coconut gets hit. | 4 | no | 0.5 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `dj_coconut_win` **!** | DJ Coconut has won. | 2 | no | 2.1 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `dj_coconut_lose` **!** | DJ Coconut has lost. | 2 | no | 1.6 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `captain_crumbs_start` **!** | Captain Crumbs is at the wheel. For the driver screen and the first wave. | 2 | no | 1.4 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `captain_crumbs_boost` **!** | Captain Crumbs boosts. | 4 | no | 0.7 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `captain_crumbs_jump` **!** | Captain Crumbs is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `captain_crumbs_ouch` **!** | Captain Crumbs gets hit. | 4 | no | 0.3 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `captain_crumbs_win` **!** | Captain Crumbs has won. | 2 | no | 1.9 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `captain_crumbs_lose` **!** | Captain Crumbs has lost. | 2 | no | 1.5 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `pinchy_start` **!** | Pinchy is at the wheel. For the driver screen and the first wave. | 2 | no | 1.0 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `pinchy_boost` **!** | Pinchy boosts. | 4 | no | 0.6 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `pinchy_jump` **!** | Pinchy is in the air, and high up. | 3 | no | 0.9 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `pinchy_ouch` **!** | Pinchy gets hit. | 4 | no | 0.2 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `pinchy_win` **!** | Pinchy has won. | 2 | no | 1.4 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `pinchy_lose` **!** | Pinchy has lost. | 2 | no | 0.9 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `professor_puddle_start` **!** | Professor Puddle is at the wheel. For the driver screen and the first wave. | 2 | no | 1.5 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `professor_puddle_boost` **!** | Professor Puddle boosts. | 4 | no | 0.9 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `professor_puddle_jump` **!** | Professor Puddle is in the air, and high up. | 3 | no | 1.3 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `professor_puddle_ouch` **!** | Professor Puddle gets hit. | 4 | no | 0.6 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `professor_puddle_win` **!** | Professor Puddle has won. | 2 | no | 1.8 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `professor_puddle_lose` **!** | Professor Puddle has lost. | 2 | no | 1.4 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `tina_torque_start` **!** | Tina Torque is at the wheel. For the driver screen and the first wave. | 2 | no | 1.0 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `tina_torque_boost` **!** | Tina Torque boosts. | 4 | no | 0.8 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `tina_torque_jump` **!** | Tina Torque is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `tina_torque_ouch` **!** | Tina Torque gets hit. | 4 | no | 0.5 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `tina_torque_win` **!** | Tina Torque has won. | 2 | no | 1.5 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `tina_torque_lose` **!** | Tina Torque has lost. | 2 | no | 1.2 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `lucky_lou_start` **!** | Lucky Lou is at the wheel. For the driver screen and the first wave. | 2 | no | 1.5 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `lucky_lou_boost` **!** | Lucky Lou boosts. | 4 | no | 0.8 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `lucky_lou_jump` **!** | Lucky Lou is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `lucky_lou_ouch` **!** | Lucky Lou gets hit. | 4 | no | 0.5 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `lucky_lou_win` **!** | Lucky Lou has won. | 2 | no | 2.0 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `lucky_lou_lose` **!** | Lucky Lou has lost. | 2 | no | 1.6 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `sir_floats_start` **!** | Sir Floats is at the wheel. For the driver screen and the first wave. | 2 | no | 1.8 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `sir_floats_boost` **!** | Sir Floats boosts. | 4 | no | 0.9 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `sir_floats_jump` **!** | Sir Floats is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `sir_floats_ouch` **!** | Sir Floats gets hit. | 4 | no | 0.4 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `sir_floats_win` **!** | Sir Floats has won. | 2 | no | 2.2 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `sir_floats_lose` **!** | Sir Floats has lost. | 2 | no | 1.7 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `kevin_start` **!** | Kevin the intern is at the wheel. For the driver screen and the first wave. | 2 | no | 1.4 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `kevin_boost` **!** | Kevin the intern boosts. | 4 | no | 0.8 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `kevin_jump` **!** | Kevin the intern is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `kevin_ouch` **!** | Kevin the intern gets hit. | 4 | no | 0.4 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `kevin_win` **!** | Kevin the intern has won. | 2 | no | 1.6 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `kevin_lose` **!** | Kevin the intern has lost. | 2 | no | 1.4 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `brrnard_start` **!** | Brrnard is at the wheel. For the driver screen and the first wave. | 2 | no | 1.4 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `brrnard_boost` **!** | Brrnard boosts. | 4 | no | 0.8 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `brrnard_jump` **!** | Brrnard is in the air, and high up. | 3 | no | 1.2 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `brrnard_ouch` **!** | Brrnard gets hit. | 4 | no | 0.4 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `brrnard_win` **!** | Brrnard has won. | 2 | no | 1.7 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `brrnard_lose` **!** | Brrnard has lost. | 2 | no | 1.4 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `scaredy_crow_start` **!** | Scaredy Crow is at the wheel. For the driver screen and the first wave. | 2 | no | 1.2 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `scaredy_crow_boost` **!** | Scaredy Crow boosts. | 4 | no | 0.8 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `scaredy_crow_jump` **!** | Scaredy Crow is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `scaredy_crow_ouch` **!** | Scaredy Crow gets hit. | 4 | no | 0.4 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `scaredy_crow_win` **!** | Scaredy Crow has won. | 2 | no | 1.8 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `scaredy_crow_lose` **!** | Scaredy Crow has lost. | 2 | no | 1.5 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `bella_forte_start` **!** | Bella Forte is at the wheel. For the driver screen and the first wave. | 2 | no | 1.4 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `bella_forte_boost` **!** | Bella Forte boosts. | 4 | no | 0.9 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `bella_forte_jump` **!** | Bella Forte is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `bella_forte_ouch` **!** | Bella Forte gets hit. | 4 | no | 0.5 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `bella_forte_win` **!** | Bella Forte has won. | 2 | no | 1.8 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `bella_forte_lose` **!** | Bella Forte has lost. | 2 | no | 1.6 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `captain_jetlag_start` **!** | Captain Jetlag is at the wheel. For the driver screen and the first wave. | 2 | no | 1.7 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `captain_jetlag_boost` **!** | Captain Jetlag boosts. | 4 | no | 0.9 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `captain_jetlag_jump` **!** | Captain Jetlag is in the air, and high up. | 3 | no | 1.1 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `captain_jetlag_ouch` **!** | Captain Jetlag gets hit. | 4 | no | 0.4 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `captain_jetlag_win` **!** | Captain Jetlag has won. | 2 | no | 1.9 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `captain_jetlag_lose` **!** | Captain Jetlag has lost. | 2 | no | 1.7 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |
| `auntie_gravity_start` **!** | Auntie Gravity is at the wheel. For the driver screen and the first wave. | 2 | no | 1.4 s | -20.5 | 1 | 3000 ms | ±3% | On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins |
| `auntie_gravity_boost` **!** | Auntie Gravity boosts. | 4 | no | 0.9 s | -22.5 | 1 | 4000 ms | ±3% | At the start of a boost, about every second time |
| `auntie_gravity_jump` **!** | Auntie Gravity is in the air, and high up. | 3 | no | 1.2 s | -22 | 1 | 5000 ms | ±3% | On jumps of more than 1.2 s, as soon as the car is on its way up |
| `auntie_gravity_ouch` **!** | Auntie Gravity gets hit. | 4 | no | 0.4 s | -21.5 | 1 | 2500 ms | ±3% | When the car loses health, about 1 hit in 3. Always at 30 health or less |
| `auntie_gravity_win` **!** | Auntie Gravity has won. | 2 | no | 1.8 s | -20 | 1 | - | ±3% | After the first bar of music_win, and behind the finish line |
| `auntie_gravity_lose` **!** | Auntie Gravity has lost. | 2 | no | 1.3 s | -21 | 1 | - | ±3% | 1.5 s after music_lose begins, and after a lost race |

### Car tricks

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trick_ready` **!** | The trick button is ready again. | 1 | no | 0.6 s | -25 | 1 | 2000 ms | - | 2D, for all five cars. Quieter than boost_full, because it doesn't hurry |
| `flop_falls` **!** | Belly flop: ten tons of truck turn onto their belly in mid-air. | 2 | no | 1.2 s | -21 | 1 | 1000 ms | ±4% | The moment the trick starts in the air. Cut it off in 0.02 s when flop_lands starts |
| `flop_lands` **!** | Belly flop: SPLAT. A crater as wide as the truck is long. | 3 | no | 1.7 s | -14 | 1 | 800 ms | ±3% | When the truck hits the ground. Instead of monster_truck_land and monster_truck_weight. Turn the music down by 4 dB for 0.6 s |
| `flop_judges` **!** | Belly flop: three crabs pop up and hold up their cards. Ten. Ten. And a two. | 3 | no | 1.6 s | -21 | 1 | 1500 ms | - | 0.25 s after flop_lands, when the judges come up |
| `flop_judges_leave` | Belly flop: the judges go home, and the crater closes. | 2 | no | 1.0 s | -27 | 1 | 1500 ms | ±5% | After about 4 s |
| `scoop_falls` | The giant scoop: it slides off the truck and falls. | 2 | no | 1.1 s | -24.5 | 1 | 800 ms | ±4% | From the drop until it lands, 1.1 s from 6 m |
| `scoop_lands` **!** | The giant scoop lands. Serves 1. | 3 | no | 1.1 s | -19.5 | 1 | 800 ms | ±4% | When it touches the ground |
| `scoop_fight_loop` **!** | The giant scoop: they lick, they pull, and nobody wants to share. | 1 | yes | 6.0 s | -25.5 | 1 | - | - | In 3D on the scoop while they pull. Two pulls per second, like the clip |
| `scoop_shrinks` | The giant scoop: a third of it is gone. It hops. | 2, step up | no | 0.6 s | -23 | 1 | 400 ms | - | On each new stage. 1 for half eaten, 2 for nearly gone |
| `scoop_bursts` **!** | The giant scoop bursts. Serves 0. | 3 | no | 1.4 s | -18 | 1 | 800 ms | ±4% | On the burst, everybody nearby falls over |
| `wheelie_up` **!** | Wheelie: the front wheel leaves the ground. | 3 | no | 1.0 s | -20.5 | 1 | 500 ms | ±4% | When the front wheel comes up. Then wheelie_loop on top of the engine |
| `wheelie_loop` **!** | Wheelie: as long as you balance, everything fires faster. | 1 | yes | 3.0 s | -25 | 1 | - | - | 3 s, two bars of the battle music. Pitch 1.0 at the start, up to 1.12 after 4 s: that's how you hear that you should come down |
| `wheelie_down` | Wheelie: the front wheel is back on the road. | 3 | no | 0.2 s | -22 | 1 | 400 ms | ±5% | When he comes down on purpose |
| `wheelie_falls` **!** | Wheelie: too long. He sits on the road, and the motorcycle sits on him. | 3 | no | 1.4 s | -19 | 1 | 1000 ms | ±4% | When you hold it too long and fall on your back |
| `hammer_spins` **!** | Hammer throw: the tow truck spins on the spot, with everybody on its chain. Faster. Faster! | 2 | no | 2.0 s | -17 | 1 | 1500 ms | - | The 2 s of spinning, then hammer_throw. If the spin takes longer or shorter, change the pitch by the same factor |
| `hammer_throw` **!** | Hammer throw: and he lets go. New record. | 3 | no | 2.1 s | -16.5 | 1 | 800 ms | ±4% | When the chain lets go |
| `crowdsurf_up` **!** | Crowd surfing: the roof surfboard flips under the wheels, and up you go. | 3 | no | 1.3 s | -19.5 | 1 | 1000 ms | ±4% | When the trick starts. Then crowdsurf_loop on the next beat |
| `crowdsurf_loop` **!** | Crowd surfing: hundreds of hands carry you, and everybody sings along. | 1 | yes | 6.0 s | -21 | 1 | - | - | 6 s, four bars of the battle music, start it on a beat. While it runs, turn wheels and engine down by 4 dB: they aren't touching the road |
| `crowdsurf_down` **!** | Crowd surfing: they put you down. Applause, and a few flat surfers. | 3 | no | 1.2 s | -20.5 | 1 | 1000 ms | ±4% | When the car touches the ground again |

### Car: monster truck

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `monster_truck_idle_loop` **!** | Cannonball stands and waits. | 1 | yes | 4.0 s | -29 | 1 | - | - | How to mix the three: see Engines |
| `monster_truck_drive_loop` **!** | Cannonball drives. | 1 | yes | 4.0 s | -25.5 | 1 | - | - | How to mix the three: see Engines |
| `monster_truck_full_loop` **!** | Cannonball goes flat out. | 1 | yes | 4.0 s | -23.5 | 1 | - | - | How to mix the three: see Engines |
| `monster_truck_boost_start` **!** | Boost: both lids fly open and fire comes out. | 3 | no | 0.7 s | -20 | 1 | 200 ms | ±4% |  |
| `monster_truck_boost_loop` **!** | Boost: flames in two stacks, the blower screams, the lids chatter. | 1 | yes | 3.0 s | -23.5 | 1 | - | - | On top of the engine while boosting. In 0.08 s, out 0.25 s |
| `monster_truck_land` **!** | Cannonball lands on four fat tires. | 5 | no | 0.9 s | -19 | 1 | 150 ms | ±5% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing. Then monster_truck_weight |
| `monster_truck_weight` **!** | The ten-ton weight in the bed slams down after the wheels. | 5 | no | 0.7 s | -18.5 | 1 | 150 ms | ±4% | 0.12 s after a small landing, up to 0.28 s after a big one, when the TenTon hits the bed. Same volume as the landing |
| `monster_truck_lid` | The exhaust lids clap: when you let go of the gas, and on bumps. | 6 | no | 0.2 s | -28 | 2 | 90 ms | ±8% |  |

### Car: motorcycle

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `motorcycle_idle_loop` **!** | Scorchfin stands and waits. | 1 | yes | 4.0 s | -30 | 1 | - | - | How to mix the three: see Engines |
| `motorcycle_drive_loop` **!** | Scorchfin drives. | 1 | yes | 4.0 s | -26 | 1 | - | - | How to mix the three: see Engines |
| `motorcycle_full_loop` **!** | Scorchfin goes flat out. | 1 | yes | 4.0 s | -24 | 1 | - | - | How to mix the three: see Engines |
| `motorcycle_boost_start` **!** | Boost: the twin burners light up, one after the other. | 3 | no | 0.6 s | -20 | 1 | 200 ms | ±4% |  |
| `motorcycle_boost_loop` **!** | Boost: twin burners, a tearing jet. | 1 | yes | 3.0 s | -23.5 | 1 | - | - | On top of the engine while boosting. In 0.05 s, out 0.2 s |
| `motorcycle_land` **!** | Scorchfin lands: light, hard, and the back wheel skips. | 5 | no | 0.3 s | -20.5 | 1 | 120 ms | ±6% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `motorcycle_pop` | Pops and bangs in the pipes when you let go of the gas. | 6 | no | 0.2 s | -25.5 | 2 | 120 ms | ±8% | After at least 1 s of full gas, now and then. Always when boost ends |

### Car: tow truck

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `tow_truck_idle_loop` **!** | The tow truck stands and waits. | 1 | yes | 4.0 s | -29.5 | 1 | - | - | How to mix the three: see Engines |
| `tow_truck_drive_loop` **!** | The tow truck drives. | 1 | yes | 4.0 s | -26 | 1 | - | - | How to mix the three: see Engines |
| `tow_truck_full_loop` **!** | The tow truck goes flat out. | 1 | yes | 4.0 s | -24 | 1 | - | - | How to mix the three: see Engines |
| `tow_truck_boost_start` **!** | Boost: the air brake lets go and the turbo spools up. | 3 | no | 0.9 s | -21 | 1 | 200 ms | ±4% |  |
| `tow_truck_boost_loop` **!** | Boost: turbo whistle, and every chain stands straight out. | 1 | yes | 3.0 s | -24 | 1 | - | - | On top of the engine while boosting. In 0.1 s, out 0.3 s |
| `tow_truck_land` **!** | The tow truck lands, and then its whole toolbox does. | 5 | no | 0.9 s | -19.5 | 1 | 150 ms | ±5% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `tow_truck_chain` | Hooks and chains swing in bends and over bumps. | 6 | no | 0.4 s | -28 | 2 | 160 ms | ±8% |  |
| `tow_truck_winch_loop` | The winch pulls: while surfers hang on the chain. | 1 | yes | 2.0 s | -28 | 1 | - | - | Together with harpoon_drag_loop. Pitch 0.9 with one surfer, 1.2 when the chain is full |

### Car: ice cream truck

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `ice_cream_truck_idle_loop` **!** | The ice cream truck stands and waits. | 1 | yes | 4.0 s | -31 | 1 | - | - | How to mix the three: see Engines |
| `ice_cream_truck_drive_loop` **!** | The ice cream truck drives. | 1 | yes | 4.0 s | -27 | 1 | - | - | How to mix the three: see Engines |
| `ice_cream_truck_full_loop` **!** | The ice cream truck goes flat out. | 1 | yes | 4.0 s | -25 | 1 | - | - | How to mix the three: see Engines |
| `ice_cream_truck_boost_start` **!** | Boost: somebody leans on the whipped cream. | 3 | no | 0.6 s | -21.5 | 1 | 200 ms | ±4% |  |
| `ice_cream_truck_boost_loop` **!** | Boost: whipped cream at full pressure. | 1 | yes | 3.0 s | -25 | 1 | - | - | On top of the engine while boosting. In 0.06 s, out 0.25 s |
| `ice_cream_truck_land` **!** | The ice cream truck lands: a wobble, and every cone hops. | 5 | no | 0.5 s | -20.5 | 1 | 150 ms | ±5% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `surfer_voice_icecream` | A surfer hears the jingle and drops everything: 'ooh!' | 6 | no | 0.6 s | -26 | 2 | 450 ms | ±9% | When somebody starts to follow. About 1 in 3 |
| `ice_cream_truck_jingle_loop` **!** | The jingle that lures surfers. It always plays. | 1 | yes | 72.0 s | -30 | 1 | - | - | 72 s, as long as the battle and the building music. Start it together with them, at the same position. Every 6 s the drum has turned once and the tune comes back in other clothes. Louder by 4 dB for 3 s when somebody starts to follow. Organ clip at speed 0.889 |

### Car: shopping cart

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `shopping_cart_idle_loop` **!** | Rattles stands and waits. | 1 | yes | 4.0 s | -32 | 1 | - | - | How to mix the three: see Engines |
| `shopping_cart_drive_loop` **!** | Rattles drives. | 1 | yes | 4.0 s | -27.5 | 1 | - | - | How to mix the three: see Engines |
| `shopping_cart_full_loop` **!** | Rattles goes flat out. | 1 | yes | 4.0 s | -25 | 1 | - | - | How to mix the three: see Engines |
| `shopping_cart_boost_start` **!** | Boost: both fire extinguishers go off. | 3 | no | 0.7 s | -21 | 1 | 200 ms | ±4% |  |
| `shopping_cart_boost_loop` **!** | Boost: two fire extinguishers, full on. | 1 | yes | 3.0 s | -25 | 1 | - | - | On top of the rattling while boosting. In 0.05 s, out 0.25 s |
| `shopping_cart_land` **!** | The shopping cart lands: everything in it jumps. | 5 | no | 0.7 s | -19.5 | 1 | 150 ms | ±6% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `shopping_cart_squeak` | The wheel that always squeaks, in a tight bend. | 6 | no | 0.3 s | -26 | 1 | 250 ms | ±6% | While turning right, because it pulls to the left |

### Car: lawnmower

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `lawnmower_idle_loop` **!** | The lawnmower stands and waits. | 1 | yes | 4.0 s | -30 | 1 | - | - | How to mix the three: see Engines |
| `lawnmower_drive_loop` **!** | The lawnmower drives. | 1 | yes | 4.0 s | -26.5 | 1 | - | - | How to mix the three: see Engines |
| `lawnmower_full_loop` **!** | The lawnmower goes flat out. | 1 | yes | 4.0 s | -24.5 | 1 | - | - | How to mix the three: see Engines |
| `lawnmower_boost_start` **!** | Boost: somebody pulls the cord, twice, and all three knives wake up. | 3 | no | 1.0 s | -20.5 | 1 | 200 ms | ±4% |  |
| `lawnmower_boost_loop` **!** | Boost: the knives turn into a leaf blower. | 1 | yes | 3.0 s | -24 | 1 | - | - | On top of the engine while boosting. In 0.06 s, out 0.3 s |
| `lawnmower_land` **!** | The mower lands: a tin roof, three knives and a gnome on a spring. | 5 | no | 0.6 s | -20 | 1 | 130 ms | ±6% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `lawnmower_pop` | The engine coughs, and thinks about giving up. | 6 | no | 0.4 s | -26.5 | 1 | 200 ms | ±8% | Whenever you let go of the gas |
| `mower_blades` **!** | Fresh cut: the mower goes down on its knees and the knives speed up. | 2 | no | 1.6 s | -20 | 1 | 500 ms | ±3% | The moment the trick starts |
| `mower_burp` **!** | The grass bag has eaten too many surfers. | 3 | no | 0.8 s | -20 | 1 | 400 ms | ±5% | When the bag is full and empties itself |

### Car: bumper car

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `bumper_car_idle_loop` **!** | The bumper car stands and waits. | 1 | yes | 4.0 s | -32 | 1 | - | - | How to mix the three: see Engines |
| `bumper_car_drive_loop` **!** | The bumper car drives. | 1 | yes | 4.0 s | -27.5 | 1 | - | - | How to mix the three: see Engines |
| `bumper_car_full_loop` **!** | The bumper car goes flat out. | 1 | yes | 4.0 s | -25.5 | 1 | - | - | How to mix the three: see Engines |
| `bumper_car_boost_start` **!** | Boost: too much electricity. | 3 | no | 0.8 s | -20.5 | 1 | 200 ms | ±4% |  |
| `bumper_car_boost_loop` **!** | Boost: a blue arc stands on the pole. | 1 | yes | 3.0 s | -24.5 | 1 | - | - | On top of the hum while boosting. In 0.04 s, out 0.2 s |
| `bumper_car_land` **!** | The bumper car lands on its ring and hops once more. | 5 | no | 0.7 s | -20 | 1 | 130 ms | ±6% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `bumper_car_pop` | The pole loses the current for a moment: bzzt. | 6 | no | 0.2 s | -28 | 1 | 160 ms | ±8% | Whenever you let go of the gas |
| `bumper_boing` **!** | The rubber ring hits something and both fly apart: BOING. | 5 | no | 0.5 s | -19.5 | 2 | 90 ms | ±6% | Every bump, with or without the trick |
| `bumper_bell` **!** | Ding ding: the fairground bell starts the trick. | 2 | no | 0.9 s | -19 | 1 | 400 ms | ±2% | The moment the trick starts. One stroke of it, higher each time, would do for every bump |

### Car: swan boat

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `swan_boat_idle_loop` **!** | The swan stands and waits. | 1 | yes | 4.0 s | -34 | 1 | - | - | How to mix the three: see Engines |
| `swan_boat_drive_loop` **!** | The swan drives. | 1 | yes | 4.0 s | -28 | 1 | - | - | How to mix the three: see Engines |
| `swan_boat_full_loop` **!** | The swan goes flat out. | 1 | yes | 4.0 s | -26 | 1 | - | - | How to mix the three: see Engines |
| `swan_boat_boost_start` **!** | Boost: she honks, stands up in the water and pedals for her life. | 3 | no | 0.9 s | -20 | 1 | 200 ms | ±4% |  |
| `swan_boat_boost_loop` **!** | Boost: both wings beat the water, and nobody knew she could do that. | 1 | yes | 3.0 s | -24.5 | 1 | - | - | On top of the pedals while boosting. In 0.08 s, out 0.3 s |
| `swan_boat_land` **!** | The swan lands like a bathtub: thud, splash, and an insulted squeak. | 5 | no | 0.8 s | -19.5 | 1 | 150 ms | ±5% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `swan_boat_pop` | She says what she thinks of slowing down. Short. | 6 | no | 0.3 s | -27 | 1 | 350 ms | ±7% | Whenever you let go of the gas |
| `swan_honk` **!** | Ugly takeoff: one honk, much too deep for her neck. | 3 | no | 1.2 s | -18 | 1 | 500 ms | ±3% | At takeoff. Once more, softer, when she is down again |
| `swan_flap` | One beat of two very large wings. | 5 | no | 0.3 s | -25 | 2 | 90 ms | ±7% | With every beat of the wings in the trick |

### Car: dragster

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `dragster_idle_loop` **!** | The dragster stands and waits. | 1 | yes | 4.0 s | -26.5 | 1 | - | - | How to mix the three: see Engines |
| `dragster_drive_loop` **!** | The dragster drives. | 1 | yes | 4.0 s | -24 | 1 | - | - | How to mix the three: see Engines |
| `dragster_full_loop` **!** | The dragster goes flat out. | 1 | yes | 4.0 s | -22.5 | 1 | - | - | How to mix the three: see Engines |
| `dragster_boost_start` **!** | Boost: eight pipes, eight flames, and the front wheels leave the ground. | 3 | no | 1.0 s | -18.5 | 1 | 200 ms | ±4% |  |
| `dragster_boost_loop` **!** | Boost: nitro. The blower screams and the pipes crackle. | 1 | yes | 3.0 s | -22.5 | 1 | - | - | On top of the engine while boosting. In 0.05 s, out 0.3 s |
| `dragster_land` **!** | The dragster lands: two fat tires, then two bicycle wheels. | 5 | no | 0.9 s | -19 | 1 | 150 ms | ±5% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `dragster_pop` | Fire shoots out of the pipes: BANG, bababang. | 6 | no | 0.7 s | -23 | 2 | 150 ms | ±8% | Whenever you let go of the gas |
| `dragster_parasol` **!** | Parasol brake: the beach umbrella pops open behind the car, and the tires complain. | 2 | no | 1.0 s | -18.5 | 1 | 500 ms | ±3% | The moment the trick starts |

### Car: stretch limo

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `stretch_limo_idle_loop` **!** | The limousine stands and waits. | 1 | yes | 4.0 s | -33.5 | 1 | - | - | How to mix the three: see Engines |
| `stretch_limo_drive_loop` **!** | The limousine drives. | 1 | yes | 4.0 s | -30 | 1 | - | - | How to mix the three: see Engines |
| `stretch_limo_full_loop` **!** | The limousine goes flat out. | 1 | yes | 4.0 s | -28.5 | 1 | - | - | How to mix the three: see Engines |
| `stretch_limo_boost_start` **!** | Boost: somebody in the back opens the champagne. | 3 | no | 0.8 s | -21 | 1 | 200 ms | ±4% |  |
| `stretch_limo_boost_loop` **!** | Boost: the bottle is used as a rocket. Very discreetly. | 1 | yes | 3.0 s | -26 | 1 | - | - | On top of the engine while boosting. In 0.1 s, out 0.4 s |
| `stretch_limo_land` **!** | The limousine lands on cushions. The glasses and the hot tub don't. | 5 | no | 0.7 s | -21 | 1 | 150 ms | ±5% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `stretch_limo_pop` | Everything on the bar slides forward: clink. | 6 | no | 0.4 s | -29 | 1 | 250 ms | ±6% | Whenever you let go of the gas |
| `limo_carpet_out` **!** | Red carpet: it rolls out, the photographers wake up, and somebody important waves. | 2 | no | 1.7 s | -18.5 | 1 | 800 ms | ±2% | The moment the trick starts |
| `limo_carpet_rolls` **!** | The carpet rolls itself up, with everybody still on it. | 2 | no | 1.4 s | -20 | 1 | 500 ms | ±3% | When the end of the carpet starts to move |

### Car: snow cat

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `snow_cat_idle_loop` **!** | The cat stands and waits. | 1 | yes | 4.0 s | -31 | 1 | - | - | How to mix the three: see Engines |
| `snow_cat_drive_loop` **!** | The cat drives. | 1 | yes | 4.0 s | -27.5 | 1 | - | - | How to mix the three: see Engines |
| `snow_cat_full_loop` **!** | The cat goes flat out. | 1 | yes | 4.0 s | -26 | 1 | - | - | How to mix the three: see Engines |
| `snow_cat_boost_start` **!** | Boost: somebody stepped on its tail. | 3 | no | 0.6 s | -20.5 | 1 | 200 ms | ±4% |  |
| `snow_cat_boost_loop` **!** | Boost: four paws at full gallop. | 1 | yes | 3.0 s | -25 | 1 | - | - | On top of the purring while boosting. In 0.06 s, out 0.3 s |
| `snow_cat_land` **!** | The cat lands on its feet. Of course it does. | 5 | no | 0.4 s | -20.5 | 1 | 130 ms | ±6% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `snow_cat_pop` | Prrt? | 6 | no | 0.3 s | -27.5 | 1 | 260 ms | ±7% | Whenever you let go of the gas |

### Car: popcorn harvester

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `popcorn_harvester_idle_loop` **!** | The harvester stands and waits. | 1 | yes | 4.0 s | -30 | 1 | - | - | How to mix the three: see Engines |
| `popcorn_harvester_drive_loop` **!** | The harvester drives. | 1 | yes | 4.0 s | -26.5 | 1 | - | - | How to mix the three: see Engines |
| `popcorn_harvester_full_loop` **!** | The harvester goes flat out. | 1 | yes | 4.0 s | -25 | 1 | - | - | How to mix the three: see Engines |
| `popcorn_harvester_boost_start` **!** | Boost: the whole pan goes off at once. | 3 | no | 0.9 s | -20 | 1 | 200 ms | ±4% |  |
| `popcorn_harvester_boost_loop` **!** | Boost: it rains popcorn. | 1 | yes | 3.0 s | -24.5 | 1 | - | - | On top of the engine while boosting. In 0.06 s, out 0.3 s |
| `popcorn_harvester_land` **!** | The harvester lands: a farm shed falls over, and popcorn rains on the roof. | 5 | no | 0.6 s | -19.5 | 1 | 140 ms | ±6% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `popcorn_harvester_pop` | Three late ones: pop, pop. Pop. | 6 | no | 0.3 s | -26.5 | 1 | 200 ms | ±8% | Whenever you let go of the gas |

### Car: runaway piano

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `runaway_piano_idle_loop` **!** | The piano stands and waits. | 1 | yes | 4.0 s | -33 | 1 | - | - | How to mix the three: see Engines |
| `runaway_piano_drive_loop` **!** | The piano drives. | 1 | yes | 4.0 s | -28.5 | 1 | - | - | How to mix the three: see Engines |
| `runaway_piano_full_loop` **!** | The piano goes flat out. | 1 | yes | 4.0 s | -26.5 | 1 | - | - | How to mix the three: see Engines |
| `runaway_piano_boost_start` **!** | Boost: one thumb from the lowest key to the highest. | 3 | no | 0.8 s | -20.5 | 1 | 200 ms | ±4% |  |
| `runaway_piano_boost_loop` **!** | Boost: the left hand gives up and hammers. | 1 | yes | 3.0 s | -24.5 | 1 | - | - | On top of the boogie while boosting. In 0.06 s, out 0.3 s |
| `runaway_piano_land` **!** | The piano lands. All 88 keys have something to say about it. | 5 | no | 1.1 s | -19 | 1 | 150 ms | ±5% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `runaway_piano_pop` | A wrong note. She heard it. | 6 | no | 0.5 s | -27.5 | 1 | 260 ms | ±7% | Whenever you let go of the gas |

### Car: lost luggage

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `lost_luggage_idle_loop` **!** | The suitcase stands and waits. | 1 | yes | 4.0 s | -34 | 1 | - | - | How to mix the three: see Engines |
| `lost_luggage_drive_loop` **!** | The suitcase drives. | 1 | yes | 4.0 s | -28.5 | 1 | - | - | How to mix the three: see Engines |
| `lost_luggage_full_loop` **!** | The suitcase goes flat out. | 1 | yes | 4.0 s | -26.5 | 1 | - | - | How to mix the three: see Engines |
| `lost_luggage_boost_start` **!** | Boost: the zip flies open and something pushes from inside. | 3 | no | 0.8 s | -21 | 1 | 200 ms | ±4% |  |
| `lost_luggage_boost_loop` **!** | Boost: all four wheels wobble, as they always do. | 1 | yes | 3.0 s | -24.5 | 1 | - | - | On top of the wheels while boosting. In 0.05 s, out 0.3 s |
| `lost_luggage_land` **!** | The suitcase lands the way every suitcase lands. | 5 | no | 0.4 s | -20 | 1 | 130 ms | ±6% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `lost_luggage_pop` | Zzip. Something was looking out. | 6 | no | 0.2 s | -28.5 | 1 | 200 ms | ±8% | Whenever you let go of the gas |

### Car: flying saucer

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `flying_saucer_idle_loop` **!** | The saucer stands and waits. | 1 | yes | 4.0 s | -34 | 1 | - | - | How to mix the three: see Engines |
| `flying_saucer_drive_loop` **!** | The saucer drives. | 1 | yes | 4.0 s | -29.5 | 1 | - | - | How to mix the three: see Engines |
| `flying_saucer_full_loop` **!** | The saucer goes flat out. | 1 | yes | 4.0 s | -27.5 | 1 | - | - | How to mix the three: see Engines |
| `flying_saucer_boost_start` **!** | Boost: up, up and a little tea over the edge. | 3 | no | 0.9 s | -21 | 1 | 200 ms | ±4% |  |
| `flying_saucer_boost_loop` **!** | Boost: the wobble turns into a warble. | 1 | yes | 3.0 s | -25.5 | 1 | - | - | On top of the hum while boosting. In 0.06 s, out 0.3 s |
| `flying_saucer_land` **!** | The best china lands. Nothing broke. Nearly nothing. | 5 | no | 0.7 s | -21 | 1 | 140 ms | ±6% | Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing |
| `flying_saucer_pop` | The spoon goes once around the cup. | 6 | no | 0.4 s | -29 | 1 | 260 ms | ±6% | Whenever you let go of the gas |

### Weapons

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `shark_bite` | Shark pack: one shark jumps and snaps. | 10 | no | 0.5 s | -28.5 | 3 | 110 ms | ±9% | Start on frame 9 of Shark_Bite, the teeth close 0.2 s later. The huge shark of level 5: pitch 0.7 |
| `ball_throw` | Beach ball: the air pump spits a ball out. | 4 | no | 0.3 s | -28 | 2 | 80 ms | ±6% | With the Pump clip |
| `ball_bounce` | Beach ball: it bounces off a surfer or the ground. | 8 | no | 0.3 s | -29.5 | 3 | 70 ms | ±5% | The ball grows: pitch 1.0 for the first bounce, then 0.95 times that for each hit, down to 0.6 |
| `mortar_fire` | Coconut mortar: a coconut leaves the bamboo tube. | 5 | no | 0.5 s | -26 | 3 | 90 ms | ±6% | On frame 3 of Mortar_Fire |
| `mortar_fall` | Coconut mortar: the coconut comes down. Only for the one closest to you. | 3 | no | 0.6 s | -34 | 1 | 500 ms | ±5% | Start 0.6 s before it lands |
| `mortar_land` | Coconut mortar: the coconut cracks open in the crowd. | 7 | no | 0.4 s | -24.5 | 3 | 90 ms | ±8% |  |
| `duck_out` | Duck army: a duck drops out of the gumball machine. | 5 | no | 0.5 s | -30 | 2 | 90 ms | ±6% |  |
| `duck_march_loop` | Duck army: the ducks waddle along. One loop for all ducks. | 1 | yes | 4.0 s | -38 | 1 | - | - | Fade out when the last duck is gone |
| `duck_boom` | Duck army: a duck blows up next to surfers. | 8 | no | 0.5 s | -25 | 3 | 100 ms | ±8% | The giant duck of level 5: pitch 0.65 |
| `boomerang_throw` | Boomerang surfboard: the glove throws it. | 4 | no | 0.5 s | -28 | 2 | 90 ms | ±6% | On frame 6 of Catcher_Throw |
| `boomerang_loop` | Boomerang surfboard: it spins through the air. One loop per board, up to 3. | 1 | yes | 2.0 s | -34 | 3 | - | - | In 3D on the board. Pitch 0.95, 1.0 and 1.06 for three boards |
| `boomerang_catch` | Boomerang surfboard: back in the glove. | 4 | no | 0.2 s | -28 | 2 | 90 ms | ±6% |  |
| `whale_fall` | Whale drop: Belly Flo falls from the sky. | 2 | no | 1.1 s | -25 | 2 | 300 ms | ±4% | Exactly 1.0 s: start on frame 1 of Whale_Drop. whale_flop follows on the landing |
| `whale_flop` **!** | Whale drop: the belly flop. Her peg pops off, she sprays, plugs it and takes a bow. | 3 | no | 2.5 s | -17 | 1 | 300 ms | ±4% | On frame 31 of Whale_Drop. Turn the music down by 2 dB for 0.8 s |
| `whale_exit` | Whale drop: she jumps back up and the stuck surfers peel off. | 2 | no | 1.1 s | -23 | 1 | 300 ms | ±4% | On frame 89 of Whale_Drop |
| `tornado_start` | Tornado drift: the spin cycle lets go of a tornado. | 2 | no | 1.1 s | -23.5 | 2 | 300 ms | ±5% | 1.0 s, with Tornado_Appear |
| `tornado_loop` | Tornado drift: the pink tornado hunts. One loop per tornado. | 1 | yes | 4.0 s | -28 | 2 | - | - | In 3D on the tornado, for 4 to 6 s. Fade in 0.3 s, fade out 0.3 s |
| `tornado_end` | Tornado drift: out of wind. The boxers drop, the sock lands on top. | 3 | no | 1.1 s | -28 | 2 | 300 ms | ±6% | 1.25 s, with Tornado_Vanish |
| `washer_loop` | Tornado drift: the washing machine on the roof spins while you drift. | 1 | yes | 2.1 s | -36 | 1 | - | - | Fade in and out 0.2 s |
| `bubble_blow` | Bubble blower: the pufferfish toots, a bubble leaves the tuba. | 6 | no | 0.7 s | -26 | 2 | 200 ms | - | Start on frame 8 of Tuba_Blow. No random pitch, the notes fit the music. One toot per shot, however many bubbles |
| `bubble_pop` | Bubble blower: a bubble pops and drops its surfer. | 7 | no | 0.1 s | -31 | 3 | 70 ms | ±10% | On frame 4 of Bubble_Pop |
| `meteor_fall` | Meteor landing: a little meteor comes down with you (level 3 and up). | 3 | no | 0.7 s | -29 | 2 | 150 ms | ±6% | Start 0.7 s before it lands |
| `meteor_land` | Meteor landing: your landing, or a meteor hits. Higher jumps: louder by up to 3 dB. | 5 | no | 1.1 s | -21 | 2 | 120 ms | ±6% | On frame 1 of Footprint_Stomp. It replaces the landing thump from the game's code |
| `meteor_rex` | Meteor landing: the tiny T-rex roars. About 1 landing in 3. | 4 | no | 0.5 s | -29 | 1 | 2500 ms | ±5% | 0.25 s after the landing |
| `fire_start` | Fire trail: the flip-flop slaps the hot sauce and the exhaust lights up. | 4 | no | 0.8 s | -25 | 1 | 200 ms | ±6% | Start on frame 5 of Sauce_Slap, when the boost begins |
| `fire_loop` | Fire trail: the road burns behind you. One loop for the whole trail, at its closest point. | 1 | yes | 5.0 s | -33 | 1 | - | - | Fade in 0.2 s, fade out 0.8 s after the last flame. Louder close to the camera |
| `speaker_beat` | Loud speakers: the bass lands on the woofer and the bass drops. | 8 | no | 0.6 s | -25.5 | 2 | 250 ms | - | On frame 1 of Speakers_Beat. No random pitch, the notes fit the music. If it can wait up to 0.19 s for the next half beat of the battle music, it grooves. Level 4 and 5: pitch 0.84 |
| `speaker_loud` | Loud speakers: surfers cover their ears. About 1 in 8. | 5 | no | 0.4 s | -28 | 2 | 450 ms | ±10% |  |
| `disco_start` | Disco ball: the armadillo curls up, shoots into the sky and opens as the ball. | 2 | no | 1.4 s | -22 | 1 | 1000 ms | - | With Dillo_Tuck, Disco_Rise follows after 0.5 s. Start disco_loop 1.125 s in, on a beat of the battle music if you can |
| `disco_loop` **!** | Disco ball: everybody has to dance. | 1 | yes | 3.0 s | -25 | 1 | - | - | 3 s, two bars of the battle music. Turn the music down by 3 dB while it plays, fade out 0.15 s. Play Disco_Party and the dance clips at speed 1.33, then every hop is on the beat |
| `disco_voice` | Disco ball: a dancing surfer: 'ooh', 'uh-huh', 'yeah'. About 1 in 6. | 6 | no | 0.4 s | -26 | 2 | 375 ms | ±7% |  |
| `disco_end` | Disco ball: the party is over. He drops back onto the car, dizzy. | 2 | no | 1.9 s | -25 | 1 | 1000 ms | ±4% | With Disco_Fall, Dillo_Dizzy follows after 0.8 s |
| `harpoon_fire` | Harpoon chain: the kennel fires a dachshund on an anchor chain. | 6 | no | 0.5 s | -26 | 2 | 90 ms | ±6% | On frame 5 of Kennel_Fire. One for all dogs of a shot, 0.1 s apart at most two |
| `harpoon_bite` | Harpoon chain: he bites a surfer by the shorts and doesn't let go. | 7 | no | 0.4 s | -26 | 3 | 90 ms | ±8% | On frame 7 of Dog_Bite |
| `harpoon_drag_loop` | Harpoon chain: a surfer is dragged over the sand behind the car. One loop for all of them. | 1 | yes | 2.1 s | -30 | 1 | - | - | While anyone hangs on a chain, 1 to 1.6 s. Fade in 0.05 s, out 0.15 s |
| `harpoon_home` | Harpoon chain: reeled in, back into the kennel. | 5 | no | 0.8 s | -28 | 2 | 120 ms | ±6% | Start on frame 1 of Kennel_Home, the clonk comes 0.25 s later |
| `octopus_swat` | Giant octopus: a fly swatter as big as a car comes down. | 9 | no | 0.7 s | -29 | 3 | 100 ms | ±7% | Start on frame 7 of Arm_Swat, the slap is on frame 13, 0.25 s later. Made from his animation script before the model was finished, so check the timing once |
| `octopus_bored` | Giant octopus: 'hmm'. He turns a page. About 1 swat in 10. | 4 | no | 1.0 s | -28 | 1 | 5000 ms | ±5% | During Octopus_Read |
| `ufo_fire` | UFO: a coin drops into the machine, the joystick jerks and the saucer is off. | 5 | no | 0.9 s | -27 | 1 | 250 ms | - | On frame 1 of Arcade_Fire, the saucer leaves on frame 13 |
| `ufo_hover_loop` | UFO: it hovers and looks for a good one. One loop per saucer. | 1 | yes | 3.0 s | -32 | 2 | - | - | In 3D on the saucer. The second one at pitch 1.12 |
| `ufo_grab` | UFO: the claw comes down, closes, and for a moment it looks good. | 6 | no | 1.0 s | -26 | 3 | 130 ms | ±5% | On frame 1 of UFO_Grab, it closes on frame 14 |
| `ufo_drop` | UFO: the claw opens. It always does. | 6 | no | 1.1 s | -25 | 3 | 130 ms | ±6% | On frame 1 of UFO_Drop, it opens on frame 6 and the surfer lands 0.45 s later |
| `drain_open` | Black hole drain: plop, somebody pulled the plug out of the beach. | 3 | no | 1.1 s | -23 | 2 | 400 ms | ±5% | On frame 1 of Drain_Open, the plug pops on frame 4 |
| `drain_loop` | Black hole drain: the beach goes down the drain. One loop per hole. | 1 | yes | 4.0 s | -28 | 2 | - | - | In 3D on the hole, for 3 to 4.5 s. Fade in 0.3 s, out 0.2 s |
| `drain_close` | Black hole drain: the last things go down, a burp, and the plug is back. | 4 | no | 1.8 s | -22 | 2 | 400 ms | ±4% | On frame 1 of Drain_Close, the plug lands on frame 31 |
| `gull_toss` | Seagull swarm: the spoon throws fries at the surfers. | 4 | no | 0.3 s | -31 | 1 | 200 ms | ±7% | On frame 5 of FryBox_Toss |
| `gull_dive` | Seagull swarm: a greedy gull swoops, bites and is off. | 9 | no | 0.7 s | -27 | 3 | 90 ms | ±8% | On frame 1 of Gull_Snatch, the bite is on frame 7 |
| `gull_squabble` | Seagull swarm: two gulls, one fry. About 1 throw in 8. | 3 | no | 0.8 s | -27 | 1 | 5000 ms | ±5% |  |
| `crab_out` | Crab crew: the toolbox flies open and the crew jumps out. | 4 | no | 0.4 s | -28 | 1 | 300 ms | ±5% | On frame 1 of Toolbox_Out, crabs on frames 4 and 7 |
| `crab_run_loop` | Crab crew: many small feet and one loose spanner. One loop for the whole crew. | 1 | yes | 3.0 s | -35 | 1 | - | - |  |
| `crab_pinch` | Crab crew: got it. A quarter turn at a time. Ow. | 9 | no | 0.4 s | -28.5 | 3 | 90 ms | ±7% | On frame 7 of Crab_Pinch |
| `crab_king` | Crab crew: the king himself. A much bigger spanner. | 3 | no | 0.8 s | -23 | 1 | 600 ms | ±5% | On frame 7 of King_Pinch, level 5 |
| `flamingo_peck` | Inflatable flamingo: a peck with a hollow plastic beak, and he loses some air. | 9 | no | 0.6 s | -28 | 3 | 90 ms | ±7% | On frame 1 of Neck_Peck, the beak hits on frame 7 |
| `flamingo_pump` | Inflatable flamingo: the foot pump brings the air back. | 4 | no | 0.7 s | -31 | 1 | 1500 ms | ±6% | About every 6th peck |
| `saw_loop` | Saw wheels: four dizzy saw fish spin in the hubs. One loop for all four. | 1 | yes | 3.0 s | -32 | 1 | - | - | Pitch 0.6 standing, 1.0 at 15 m/s, 1.2 at most. Silent when the car stands still for 1 s |
| `saw_hit` | Saw wheels: zing, a surfboard is two surfboards now. | 8 | no | 0.4 s | -30 | 3 | 80 ms | ±8% |  |
| `frost_sneeze` | Frost exhaust: the snowman with a cold. Ah... ah... tschoo. | 7 | no | 1.2 s | -26 | 1 | 500 ms | ±6% | On frame 1 of Snowman_Sneeze, the blast is on frame 11 |
| `frost_break` | Frost exhaust: the ice block around a surfer bursts. | 5 | no | 0.4 s | -26 | 2 | 120 ms | ±8% | On frame 4 of Ice_Burst |
| `laser_loop` | Laser headlights: two ants and a magnifying glass. The beam while it's on. | 1 | yes | 3.0 s | -31 | 1 | - | - | Fade in 0.08 s, out 0.15 s. Level 5: a second one at pitch 1.12 |
| `laser_burn` | Laser headlights: a surfer gets a spot of sun on the seat of the shorts. | 6 | no | 0.4 s | -29 | 3 | 90 ms | ±9% |  |
| `slick_loop` | Sunscreen slick: the vampire pumps for his life. One loop while the trail is on. | 1 | yes | 3.0 s | -31 | 1 | - | - | With Count_Pump: 1 s per clip, the plunger is down on frames 3, 11 and 19 |
| `slick_slip` | Sunscreen slick: a surfer's feet leave without him. | 7 | no | 0.9 s | -27 | 3 | 110 ms | ±9% | On frame 1 of Surfer_Slip, he lands on frame 15 |
| `link_loop` | Lightning link: a charged cat, purring down the wire. One loop for all links. | 1 | yes | 3.0 s | -31 | 1 | - | - | While at least one tower is linked. Louder by 1 dB per tower |
| `link_zap` | Lightning link: somebody walked into the wire. X-ray. | 8 | no | 0.3 s | -28 | 3 | 90 ms | ±7% |  |
| `link_cat` | Lightning link: 'mrrow'. Do not pet. | 5 | no | 0.6 s | -28 | 1 | 5000 ms | ±6% | When a new tower is linked, and now and then |
| `ghost_start` | Ghost cars: a bed sheet comes down on nothing, and drives off. | 4 | no | 1.2 s | -26 | 1 | 600 ms | ±5% | On frame 1 of Ghost_Appear |
| `ghost_loop` | Ghost cars: the ghosts drive two seconds behind you. One loop for all. | 1 | yes | 4.0 s | -33 | 1 | - | - | In 3D on the closest ghost |
| `ghost_boo` | Ghost cars: 'boo!' And everybody around jumps. | 7 | no | 0.4 s | -27.5 | 2 | 200 ms | ±7% | On frame 6 of Ghost_Boo, or at Boo_Pop |
| `baby_fire` | Roof tower: the pacifier pops out, somebody gets it, and the baby giggles. | 8 | no | 0.9 s | -27 | 2 | 250 ms | ±7% | On frame 1 of Baby_Fire, the shot is on frame 6. The hit uses the big tower's own sound at half volume and pitch 1.4 |
| `baby_babble` | Roof tower: the baby talks to the surfers. About every 8 s. | 6 | no | 0.5 s | -29 | 1 | 5000 ms | ±7% |  |
| `popcorn_fire` | Popcorn cannon: the cob spits a handful of kernels. | 9 | no | 0.2 s | -31 | 2 | 90 ms | ±7% | Once per shot, however many kernels fly. Every 0.4 to 0.55 s for the whole round, so it stays soft |
| `popcorn_pop` | Popcorn cannon: a kernel pops open on a surfer. | 12 | no | 0.1 s | -32 | 5 | 28 ms | ±9% | On frame 1 of Pop_Burst. Eight kernels a shot make a crackle, never a machine gun |
| `squirt_loop` | Squirt gun: the stream while it's on, and a goldfish who has opinions. | 1 | yes | 4.0 s | -33 | 1 | - | - | One loop however many jets there are. Fade in 0.08 s, out 0.15 s. It's on for most of the round, so it hides under everything |
| `squirt_refill` | Squirt gun: the bowl fills up again, glug by glug. | 4 | no | 0.9 s | -31 | 1 | 1500 ms | ±5% | Every few seconds. The fish is relieved |
| `flop_throw` | Flip-flop launcher: the centipede kicks one off. | 9 | no | 0.2 s | -31 | 3 | 80 ms | ±8% | When it leaves the foot, frame 5 of Pede_Throw |
| `flop_slap` | Flip-flop launcher: slap. And the next one. And the next one. | 10 | no | 0.2 s | -29.5 | 4 | 35 ms | ±5% | The game raises the pitch with every surfer it jumps to |

### Mini evolutions

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `evolve` **!** | A weapon has learned a new trick. The same short jingle for all 27. | 1 | no | 1.0 s | -18.5 | 1 | - | - | Once, right when it evolves. 2D. The game goes on and so does the music, its notes fit both. If two evolve at once, play it once |
| `boots_drop` | Dinosaur Boots: two giant rubber boots fall from the sky. LEFT, and ALSO LEFT. | 3 | no | 1.3 s | -22 | 1 | 800 ms | ±4% | On frame 1 of Boots_Drop. They land on frames 8 and 12 |
| `boots_step` | Dinosaur Boots: a step, with nobody in it. | 7 | no | 0.4 s | -26.5 | 2 | 200 ms | ±5% | On frames 1 and 19 of Boots_Walk |
| `boots_leave` | Dinosaur Boots: they click their heels twice, and jump home. | 3 | no | 1.8 s | -24 | 1 | 1500 ms | ±4% | On frame 1 of Boots_Leave. The heels click on frames 18 and 26, they jump on frame 36 |
| `palm_grow` | Angry Palm: the coconut cracks, and somebody who was asleep in it isn't any more. | 4 | no | 0.9 s | -23.5 | 2 | 250 ms | ±5% | On frame 1 of Palm_Grow, after mortar_land. He is full size on frame 13 |
| `palm_throw` | Angry Palm: he pulls a coconut out of his own hair and throws it. | 7 | no | 0.8 s | -26 | 2 | 150 ms | ±7% | On frame 1 of Palm_Throw, the coconut leaves on frame 12. For the hit play mortar_land at volume 0.5 and pitch 1.25 |
| `palm_grumble` | Angry Palm: he mutters, and lets off steam. | 5 | no | 1.1 s | -29.5 | 1 | 3500 ms | ±6% | Now and then, with Palm_Grumble. For the seedling in the barrel at pitch 1.6 and half volume |
| `palm_leave` | Angry Palm: he sinks into the ground. The last thing you see is his fist. | 3 | no | 1.2 s | -26 | 1 | 500 ms | ±5% | On frame 1 of Palm_Leave |
| `joyride_loop` | Joyride: the roof is down, the scarf flaps, and he has his tongue out like a dog. | 1 | yes | 4.8 s | -29 | 2 | - | - | In 3D on the saucer, instead of ufo_hover_loop. The second one at pitch 1.1. With a full net at pitch 0.88 |
| `joyride_scoop` | Joyride: the net goes through a whole group. | 5 | no | 1.0 s | -25 | 2 | 300 ms | ±6% | On frame 1 of Joyride_Scoop, the ring drags through the group on frames 10 to 20 |
| `joyride_tip` | Joyride: all change! He tips everybody out over the next group. | 5 | no | 1.2 s | -25 | 2 | 300 ms | ±6% | On frame 1 of Joyride_Tip, everybody is out between frames 14 and 24. For the landing use surfer_bonk |
| `walkabout_rise` | Walkabout: the plug pops, and somebody pushes his mouth up through the drain. | 3 | no | 1.2 s | -23.5 | 2 | 500 ms | ±4% | On frame 1 of Walkabout_Rise, the plug pops on frame 5 |
| `walkabout_loop` | Walkabout: a hungry hole goes looking for lunch. The plug rattles along behind. | 1 | yes | 6.4 s | -29 | 2 | - | - | In 3D on the hole, instead of drain_loop. Two steps per 1.6 s, like Walkabout_Roam. The second one at pitch 1.1 |
| `walkabout_gulp` | Walkabout: he opens wide, snaps shut, chews and swallows. Lunch. | 5 | no | 1.4 s | -24 | 2 | 400 ms | ±5% | On frame 1 of Walkabout_Gulp. The lips snap shut on frame 14, he swallows on frame 28 |
| `walkabout_leave` | Walkabout: a burp, somebody's shorts, and the plug drops back into the hole. | 3 | no | 1.6 s | -24.5 | 2 | 500 ms | ±4% | On frame 1 of Walkabout_Leave. The burp is on frame 11, the plug drops in on frame 36 |
| `thief_grab` | Finders Keepers: a gull in a mask steals a board, and laughs about it. | 8 | no | 0.9 s | -26 | 3 | 130 ms | ±7% | On frame 1 of Thief_Grab, the claws close on frame 7. Instead of gull_dive |
| `thief_victim` | Finders Keepers: hey, my board! He runs after it with steam coming out of his ears. | 8 | no | 1.1 s | -26.5 | 2 | 350 ms | ±7% | On frame 1 of Surfer_Robbed or while he chases, for the closest ones |
| `thief_drop` | Finders Keepers: the gull gets bored and lets go of the board. | 4 | no | 0.8 s | -28 | 2 | 200 ms | ±7% | On frame 1 of Thief_Drop, he lets go on frame 6. Then thief_board when it hits the ground |
| `thief_board` | Finders Keepers: the board is back. It clatters on the road. | 5 | no | 0.5 s | -26 | 2 | 150 ms | ±8% | When the falling board touches the ground |
| `wobbly_build` | Wobbly Tower: nine crabs climb on top of each other. The sign says three. | 4 | no | 2.0 s | -24 | 1 | 800 ms | ±4% | On frame 1 of Tower_Build, 24 frames a second. One lands every 0.13 s, the king last, on frame 38 |
| `wobbly_loop` | Wobbly Tower: it creaks, it sways, and the one at the bottom is running. | 1 | yes | 6.0 s | -31 | 1 | - | - | In 3D on the tower. It sways once every 2 s, like Tower_Wobble. Instead of crab_run_loop |
| `wobbly_snap` | Wobbly Tower: the king on top snaps at a flyer. | 4 | no | 0.7 s | -26 | 1 | 300 ms | ±6% | On frame 1 of Tower_Snap, the claw is shut on frame 9 |
| `wobbly_fall` | Wobbly Tower: a long whistle, nine crabs, and all their pans. | 4 | no | 2.2 s | -21.5 | 1 | 600 ms | ±5% | On frame 1 of Tower_Fall, 24 frames a second. It hits the ground on frame 21 |
| `pan_closes` **!** | Frying Pan: the circle is closed. CLANG. | 3 | no | 1.3 s | -20.5 | 1 | 1200 ms | ±4% | The moment the loop closes and the pan appears, 24 frames a second. Pitch 1.15 for a small pan, 0.9 for the biggest |
| `pan_sizzle_loop` | Frying Pan: everything in it sizzles. One loop for the whole pan. | 1 | yes | 5.0 s | -28 | 1 | - | - | In 3D on the pan, on top of fire_loop. For the hopping surfers use surfer_voice_hot |
| `pan_butter_drop` | Frying Pan: a pat of butter falls in, and makes himself comfortable. | 3 | no | 1.2 s | -24.5 | 1 | 1200 ms | ±5% | On frame 1 of Butter_Drop, 24 frames a second. He lands on frame 9 |
| `pan_butter_melt` | Frying Pan: he melts with a smile. The sunglasses go last. | 3 | no | 1.4 s | -26 | 1 | 1200 ms | ±5% | On frame 1 of Butter_Melt. Then the pan shrinks: pan_gone |
| `pan_gone` | Frying Pan: the pan shrinks away, and somebody forgot to jump. | 3 | no | 1.0 s | -24 | 1 | 1200 ms | ±5% | When Pan_Size runs backwards, 0.33 s |
| `fluffy_appear` | Walkies: he pours up from the ground, pulls up his shorts, and the collar snaps shut. WOOF. | 3 | no | 1.6 s | -22 | 1 | 800 ms | ±4% | On frame 1 of Fluffy_Appear, 24 frames a second. The collar snaps on frame 18 |
| `fluffy_loop` | Walkies: a tornado called Fluffy strains at his lead. Half growl, half wind. | 1 | yes | 6.0 s | -28 | 1 | - | - | In 3D on him, instead of tornado_loop. He sways once every 2 s, like Fluffy_Loop. Pitch 1.1 while he swings to the other side |
| `fluffy_bark` | Walkies: he has seen somebody. | 5 | no | 0.4 s | -25.5 | 1 | 1800 ms | ±6% | When he catches a surfer, not every time |
| `fluffy_lead` | Walkies: the lead creaks when it's taut. | 6 | no | 0.4 s | -30 | 1 | 700 ms | ±8% | Each time he swings to the other side |
| `fluffy_shake` | Walkies: he shakes himself like a wet dog, everybody flies, and he's gone. | 3 | no | 1.3 s | -22.5 | 1 | 800 ms | ±5% | On frame 1 of Fluffy_Shake, 24 frames a second. He shakes from frame 5 to 25 |
| `sticky_loop` | Sticky Ball: a ball of bubblegum rolls over the road. | 1 | yes | 5.0 s | -30.5 | 3 | - | - | In 3D on the ball. One turn per second at 12.6 m/s, like Sticky_Roll, so pitch follows the speed, 0.7 to 1.2 |
| `sticky_stick` | Sticky Ball: smack. Another one. | 9 | no | 0.3 s | -27.5 | 3 | 70 ms | ±9% | Each time a surfer sticks to the ball |
| `sticky_full` | Sticky Ball: he's full. He swells... | 3 | no | 0.8 s | -26 | 2 | 500 ms | ±5% | On frame 1 of Sticky_Full, 0.83 s. sticky_burst follows on its last frame |
| `sticky_burst` **!** | Sticky Ball: ...and bursts. Everybody flies, and his face stays. | 4 | no | 1.3 s | -20.5 | 2 | 300 ms | ±5% | On frame 1 of Gum_Burst |
| `dizzy_unfold` | Dizzy Board: he stops in the air and unfolds two more arms. Clack, clack, clack. | 4 | no | 0.9 s | -26 | 2 | 200 ms | ±6% | On frame 1 of Dizzy_Unfold. The arms snap out on frames 8, 11 and 14 |
| `dizzy_loop` | Dizzy Board: he thinks he's a helicopter. | 1 | yes | 4.8 s | -29 | 3 | - | - | In 3D on the board while he hovers, instead of boomerang_loop. Two turns per 0.8 s with four arms, like Dizzy_Hover. In 0.3 s. While he's dizzy, pitch down to 0.6 over 1 s |
| `dizzy_blown` | Dizzy Board: the wind blows a surfer away, bottom first. | 8 | no | 0.5 s | -27.5 | 3 | 110 ms | ±8% | On frame 1 of Surfer_BlownAway |
| `dizzy_sick` | Dizzy Board: now he feels it himself. His eyes roll over, and the wind stops. | 3 | no | 1.4 s | -26 | 2 | 500 ms | ±5% | On frame 1 of Dizzy_TurnSick, one second before the wind stops. It's the sign that he's about to go home |
| `gulp_swallow` | Gulp: all you can eat. He swallows a surfer whole, and the lump squeaks down his neck. | 6 | no | 1.6 s | -24.5 | 3 | 220 ms | ±6% | On frame 1 of GulpNeck_Swallow, 24 frames a second. The beak shuts on frame 7, the lump arrives in the belly on frame 29 |
| `gulp_burp` **!** | Gulp: he's full. He swells, he holds it... BUUURP. Five surfers, bubbles, and somebody's flip-flop. | 3 | no | 2.3 s | -19 | 1 | 800 ms | ±4% | On frame 1 of Gulp_Burp and GulpNeck_Burp. He lets go on frame 21 |
| `gulp_appears` | Gulp: he ties on his bib and picks up knife and fork. | 2 | no | 0.8 s | -24 | 1 | 1500 ms | ±4% | On frame 1 of Gulp_Appear, right after evolve |
| `loose_let_go` | Loose Screws: a very dizzy saw fish lets go of the wheel. | 5 | no | 0.8 s | -26.5 | 2 | 200 ms | ±7% | On frame 1 of Round_LetGo, 24 frames a second, then loose_roll_loop |
| `loose_roll_loop` | Loose Screws: a round saw with a face rolls through the crowd. | 1 | yes | 3.2 s | -29.5 | 2 | - | - | In 3D on a rolling blade, for the two closest. Two turns per 1.08 s at 13 m/s, like Round_Roll. For the hits use saw_hit |
| `loose_turn` | Loose Screws: he leans into the corner like a coin, and rolls back. | 4 | no | 0.8 s | -27.5 | 2 | 250 ms | ±7% | On frame 1 of Round_Turn |
| `loose_clip_on` | Loose Screws: he clips back onto the wheel. Clonk, clink. | 5 | no | 0.7 s | -26 | 2 | 200 ms | ±7% | On frame 1 of Round_ClipOn, 24 frames a second |
| `conga_loop` **!** | Conga Line: the whole beach dances after you. One, two, three, KICK. | 1 | yes | 6.0 s | -23.5 | 1 | - | - | 6 s, four bars of the battle music: start it on a bar and play all conga clips at 1.333 speed, then every kick is on the KICK. In 3D on the car. Turn the music's tune layer down by 4 dB meanwhile |
| `conga_arrives` **!** | Conga Line: the bandleader drops in, lands on his drum and shakes his feathers. | 2 | no | 1.7 s | -20.5 | 1 | 1500 ms | ±3% | On frame 1 of Bandleader_Arrive. Then conga_loop on the next bar |
| `conga_ends` | Conga Line: the music stops. Everybody bumps into the one in front. | 3 | no | 1.3 s | -23 | 1 | 1500 ms | ±4% | When a line ends, after 10 s at the latest. They are dizzy for one more second |
| `wall_rises` **!** | Wall of Sound: a tower of old speakers shoots out of the ground. | 4 | no | 1.3 s | -21.5 | 2 | 150 ms | ±5% | On frame 1 of Tower_A_Rise or _B_Rise, 24 frames a second. Up to four at once: start them 0.1 s apart |
| `wall_beat` | Wall of Sound: DOOF. Everybody nearby hops. | 4 | no | 0.6 s | -23 | 2 | 120 ms | - | On frames 1 and 25 of Tower_Beat. Play the clip at 1.333 speed, then a hit falls on every second beat of the battle music. One sound for all towers, on the closest one. Tuned: no random pitch |
| `wall_hop` | Wall of Sound: a surfer is thrown up by the bass, and starts to like it. | 7 | no | 0.4 s | -28 | 2 | 200 ms | ±8% | On frame 3 of Surfer_BeatHop, for a few of them |
| `wall_sinks` | Wall of Sound: the towers go back down. The mole takes his plug. | 3 | no | 0.9 s | -25 | 2 | 200 ms | ±5% | On frame 1 of Tower_Sink |
| `egg_drops` | Nest Egg: an egg comes down on a fried egg, digs in, and puts its helmet on. | 5 | no | 1.8 s | -25 | 2 | 200 ms | ±6% | On frame 1 of Egg_Drop, 24 frames a second, right after duck_boom. The parachute opens on frame 8, it lands on frame 31 |
| `egg_hatches` | Nest Egg: crack. The lid flies off, and there stands a recruit in half a shell. | 6 | no | 1.6 s | -24 | 3 | 150 ms | ±6% | On frame 1 of Egg_Hatch, the lid flies on frame 12, the helmet lands on his head on frame 27. Then duck_march_loop at pitch 1.3, and duck_boom |
| `egg_sergeant` | Nest Egg: the mother of them all blows her whistle, and there is a new egg. | 4 | no | 0.9 s | -26.5 | 1 | 800 ms | ±5% | On frame 1 of Brood_Drill, whenever the machine drops ducks |
| `wrap_grows` **!** | Bubble Wrap: a bubble swells up around your car. Fragile. Driver inside. | 2 | no | 1.5 s | -21.5 | 1 | 1500 ms | ±3% | On frame 1 of Wrap_Grow, 24 frames a second |
| `wrap_hit` **!** | Bubble Wrap: a surfer bounces off. A few of the little bubbles pop, and he enjoyed that. | 8 | no | 0.7 s | -24 | 2 | 150 ms | ±7% | On frame 1 of Wrap_Hit, he is thrown back from frame 8. It replaces car_hit, because it doesn't hurt |
| `wrap_bursts` **!** | Bubble Wrap: one last deep breath, and BANG. Everybody close by floats off in a bubble of their own. | 3 | no | 1.8 s | -19 | 1 | 1500 ms | ±4% | On frame 1 of Wrap_Burst, it goes off on frame 5 |
| `bouncy_rolls` | Bouncy Whale: she rolls onto her back, pops on her sleep mask, and is gone. | 2 | no | 2.0 s | -22.5 | 1 | 1000 ms | ±3% | 1.7 s after Bouncy_Drop starts, that's 0.7 s after whale_flop. The mask is on after 0.7 s |
| `bouncy_snore_loop` **!** | Bouncy Whale: six seconds of sleep, with a bubble as big as your car. | 1 | yes | 4.0 s | -26 | 1 | - | - | With Bouncy_Nap_Loop, one snore every 2 s. In 3D on her, up to 80 m: here's your trampoline |
| `bouncy_jump` **!** | Bouncy Whale: your car lands on her belly. Boiiing! | 3 | no | 1.6 s | -19 | 1 | 400 ms | ±4% | On frame 1 of Bouncy_Boing when it's the car. The deepest point is frame 5, then you fly |
| `bouncy_bounce` | Bouncy Whale: a surfer bounces off her. | 7 | no | 0.6 s | -26 | 2 | 180 ms | ±7% | On Bouncy_Boing for a surfer, at most twice a second |
| `bouncy_wakes` | Bouncy Whale: the bubble bursts, she wakes up, and remembers she has an audience. | 2 | no | 1.6 s | -23 | 1 | 1000 ms | ±3% | On frame 1 of Bouncy_WakeUp, the bubble bursts at 0.3 s. whale_exit at 1.4 s |
| `dayout_lands` | Day Out: a baby tower lets go of the car, lands on the nappy, and takes out the bottle. | 5 | no | 1.6 s | -24.5 | 2 | 250 ms | ±7% | On frame 1 of Day_Hop, it lands on frame 11. For the shots use baby_fire |
| `dayout_walk_loop` | Day Out: a baby toddles after the car. It won't catch it. | 1 | yes | 4.0 s | -29.5 | 2 | - | - | In 3D on the baby. Two steps per 0.5 s, like Day_Walk |
| `dayout_carry` | Day Out: both arms up. Carry me! | 4 | no | 0.8 s | -26 | 1 | 1500 ms | ±6% | On Day_Up. When it's back in its seat play baby_babble |
| `gift_laps` | Gift Wrap: the dog runs round a whole group. Twice. They don't see it coming. | 3 | no | 1.2 s | -24 | 2 | 400 ms | ±5% | From the bite until the chain is used up, 1.2 s for two laps |
| `gift_ties` | Gift Wrap: paper, chain, and a bow. Pop! | 4 | no | 1.4 s | -22.5 | 2 | 400 ms | ±5% | On frame 1 of Bundle_Tie, the bow pops up on frame 16 |
| `gift_drag_loop` | Gift Wrap: you drag the parcel along behind you. It complains. | 1 | yes | 5.0 s | -27.5 | 2 | - | - | In 3D on the parcel, instead of harpoon_drag_loop. The second one at pitch 1.1 |
| `gift_opens` | Gift Wrap: the paper flies up, and so does everybody. Return to sea! | 3 | no | 1.6 s | -21 | 2 | 500 ms | ±5% | On frame 1 of Bundle_Open, everybody is flung out on frame 8 |
| `grabby_rises` | Grabby Water: two giant hands of water come up beside the car. | 3 | no | 1.0 s | -24 | 1 | 600 ms | ±4% | On frame 1 of Hands_Rise, 0.7 s |
| `grabby_grabs` **!** | Grabby Water: they reach out, SLAP down behind everybody, and rake them into a heap. Squeeze, squeeze. | 4 | no | 2.7 s | -20.5 | 1 | 800 ms | ±4% | On frame 1 of Hands_Grab, the whole 2.5 s in one file. Instead of personal_wave_big |
| `grabby_dizzy` | Grabby Water: a surfer sits in the heap and counts starfish. | 6 | no | 1.0 s | -27.5 | 2 | 350 ms | ±7% | With Surfer_Dizzy, for one or two of them |
| `grabby_sinks` | Grabby Water: the hands fall apart. | 3 | no | 0.7 s | -26.5 | 1 | 500 ms | ±5% | On frame 1 of Hands_Sink |
| `mirrors_beam` | Hall of Mirrors: the beam jumps from surfer to surfer. Ping, ping, ping, ping, ping! | 7 | no | 0.6 s | -24 | 2 | 250 ms | - | On frame 1 of MirrorAnt_Flash, together with laser_loop. One colour and one note per jump, 0.055 s apart: let the stretches of the beam appear in the same rhythm. Tuned, no random pitch |
| `mirrors_flip` | Hall of Mirrors: enough admiring. The ants turn their mirrors to the front. | 3 | no | 0.4 s | -28 | 1 | 800 ms | ±5% | On frame 1 of MirrorAnt_Flip |
| `mirrors_dazzled` | Hall of Mirrors: a surfer fixes his hair, and the beam comes back. Ooh... AAH. | 6 | no | 0.9 s | -27 | 3 | 160 ms | ±8% | When the beam leaves him, with Surfer_Dazzled |
| `catching_achoo` | It's Catching: a frozen surfer. Aah... aaah... TSCHI. Out comes a germ with a woolly hat. | 7 | no | 1.4 s | -25 | 3 | 180 ms | ±8% | On frame 1 of Surfer_Achoo, the sneeze is on frame 17. frost_sneeze stays with the snowman |
| `catching_leap` | It's Catching: the germ hops on to the next nose. | 5 | no | 0.9 s | -27 | 3 | 150 ms | ±8% | On frame 1 of Germ_Leap, off the ground on frame 7, down on frame 20 |
| `catching_nose` | It's Catching: he rubs noses three times. Squeak, squeak, squeak, and the next one is frozen. | 6 | no | 1.0 s | -26 | 3 | 200 ms | ±7% | On frame 1 of Germ_Nose, the surfer freezes on frame 12 |
| `catching_melt` | It's Catching: now the germ has a cold of his own, and sneezes himself to bits. His hat sails down. | 5 | no | 1.4 s | -24.5 | 2 | 200 ms | ±7% | On frame 1 of Germ_Melt, he bursts on frame 18 |
| `juggle_paper` **!** | Juggling Act: for the first time, the octopus puts his newspaper down. And folds a hat. | 2 | no | 2.1 s | -21.5 | 1 | 2000 ms | ±3% | On frame 1 of Juggler_PaperDown, 1.9 s, right after evolve |
| `juggle_loop` **!** | Juggling Act: three surfers in the air, a hand every half second, and a drum roll. | 1 | yes | 6.0 s | -24.5 | 1 | - | - | With Juggle_L, Juggle_R and Juggle_Surfers, all from frame 1. 6 s, two rounds, and exactly four bars of the battle music |
| `juggle_grab` | Juggling Act: a long arm picks the next one. | 5 | no | 1.1 s | -26 | 1 | 300 ms | ±7% | On frame 1 of Arm_Grab, the hand closes on frame 13 |
| `juggle_throw` | Juggling Act: he has had enough of that one. Wheee, and into the others. | 5 | no | 1.4 s | -22.5 | 1 | 300 ms | ±6% | On frame 1 of Arm_Throw, he lets go on frame 13 |
| `spare_catch` | Spare Sheets: a sheet lands on him. Now it's dark, and he's a ghost. | 6 | no | 1.2 s | -26 | 3 | 200 ms | ±7% | On frame 1 of Spare_Catch, the sheet lands on frame 12 |
| `spare_boo` | Spare Sheets: BOO! But a small one, and in flip-flops. | 7 | no | 0.8 s | -25.5 | 2 | 180 ms | ±8% | On frame 1 of Spare_Boo, BOO on frame 6. Higher and squeakier than ghost_boo |
| `spare_run_loop` | Spare Sheets: a small ghost in flip-flops looks for company. | 1 | yes | 4.0 s | -31 | 2 | - | - | In 3D on the closest one. Two steps per 0.5 s, like Spare_Run |
| `spare_vanish` | Spare Sheets: nobody home. Only his flip-flops are left. | 4 | no | 0.9 s | -27.5 | 2 | 200 ms | ±7% | On frame 1 of Spare_Vanish |
| `cling_poof` **!** | Static Cling: the cat goes POOF. Now she is a ball, and it's your fault. | 2 | no | 1.2 s | -20.5 | 1 | 2000 ms | ±3% | On frame 1 of Fluff_Puff, right after evolve. Then link_loop as before, at pitch 0.9 |
| `cling_peg` | Static Cling: a clothes peg bites, and another one hangs on the line. | 8 | no | 0.9 s | -25 | 3 | 110 ms | ±8% | On frame 1 of Peg_Snap, it bites on frame 7. Instead of link_zap |
| `cling_drop` | Static Cling: the line breaks. Plop, plop, plop. | 5 | no | 0.8 s | -25.5 | 3 | 80 ms | ±8% | On frame 1 of Surfer_Plop, one for each, not all at once |
| `strike_lane` | Strike!: squirt, clack-clack-clack, there's a bowling lane. | 3 | no | 0.8 s | -26.5 | 1 | 500 ms | ±5% | On frame 1 of Lane_Land, for each new stretch, not for each tile |
| `strike_ball` | Strike!: whoever slips is the ball. He rolls, and says so. | 6 | no | 1.3 s | -25.5 | 2 | 250 ms | ±7% | When a surfer slips, with Ball_Pop and Surfer_Bowl. Instead of slick_slip |
| `strike_pin` | Strike!: he knocks somebody over. Klock. | 8 | no | 0.3 s | -25.5 | 4 | 60 ms | ±8% | For each surfer the ball hits |
| `strike_sign` **!** | STRIKE! In very big letters. | 4 | no | 1.5 s | -20 | 1 | 1200 ms | - | On frame 1 of Strike_Pop, when one ball gets a whole group. Also for CountBall_Strike |
| `synchro_pool` | Synchronised Sharks: a round pool opens around a group. No running. Biting OK. | 3 | no | 1.2 s | -22.5 | 1 | 800 ms | ±4% | On frame 1 of Pool_Open, 1 s |
| `synchro_loop` **!** | Synchronised Sharks: music for a water ballet. They have been taking classes. | 1 | yes | 6.0 s | -25 | 1 | - | - | In 3D on the pool while they circle. 6 s, four bars of the battle music |
| `synchro_leap` **!** | Synchronised Sharks: a whistle, a leap, one SNAP, and six splashes at once. A flower! | 4 | no | 1.9 s | -19.5 | 1 | 800 ms | ±3% | On frame 1 of Synchro_Leap, the jaws snap on frame 16, they're back in the water on frame 27 |
| `synchro_close` | Synchronised Sharks: somebody pulls the plug. The show is over. | 3 | no | 0.9 s | -27 | 1 | 800 ms | ±5% | On frame 1 of Pool_Close |
| `movie_tub_fall` | Movie Night: a tub of popcorn as big as a van is on its way down. | 2 | no | 0.8 s | -28 | 1 | 1500 ms | ±4% | When the tub appears in the sky |
| `movie_tub_land` | Movie Night: the tub lands. The film can start. | 3 | no | 0.7 s | -23.5 | 1 | 1500 ms | ±4% | On frame 1 of Tub_Land |
| `movie_tub_burst` **!** | Movie Night: the end. The whole tub pops at once. | 3 | no | 1.1 s | -21.5 | 1 | 1200 ms | ±4% | On the moment the popcorn leaves, a third into Tub_Burst |
| `drill_bell` | Fire Drill: the fish chief rings the bell. Everybody out of the way, please. | 3 | no | 0.5 s | -27 | 1 | 1500 ms | ±3% | Together with drill_whip |
| `drill_whip` **!** | Fire Drill: the hose swings once around the car. | 3 | no | 1.4 s | -23.5 | 1 | 1500 ms | ±4% | 1.1 s for one turn, with the jet |
| `mates_whoosh` | Sole Mates: two flip-flops as big as surfboards open up. | 3 | no | 0.6 s | -27.5 | 1 | 1000 ms | ±4% | On frame 1 of Mates_Clap, the clap comes 0.54 s later |
| `mates_clap` **!** | Sole Mates: they meet. There was somebody in between. | 4 | no | 0.5 s | -22 | 1 | 800 ms | ±4% | On frame 14 of Mates_Clap |

### Car effects

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `socks_squelch` | Wet socks: squelch. Every step from now on. | 8 | no | 0.2 s | -29 | 2 | 150 ms | ±8% | Instead of SquelchSound in CarEffects.cpp. In 3D on the surfer, when he gets the socks. At volume 1.0 and pitch 1.0, both are in the file already |
| `grudge_scratch` | Grudge: one more tally mark. He's keeping count. | 8 | no | 0.2 s | -30 | 1 | 300 ms | ±6% | Instead of ScratchSound in CarEffects.cpp. At the car, for each step. At volume 1.0 and pitch 1.0 |
| `show_score` **!** | Show-off: a bored cough, and one clap. 6.5. | 4 | no | 0.7 s | -22.5 | 1 | 1000 ms | ±3% | Instead of ScoreSound in CarEffects.cpp. At the car, when the card comes up. At volume 1.0 |
| `snack_bite` | Snacks: CHOMP. A hot dog for the car. Mmh. | 5 | no | 0.6 s | -23 | 1 | 200 ms | ±6% | Instead of BiteSound in CarEffects.cpp. When the car picks up a hot dog. At volume 1.0 and pitch 1.0 |
| `hug_prick` | Cactus hug: prick! And one hop. | 8 | no | 0.2 s | -27 | 3 | 80 ms | ±8% | Instead of PrickSound in CarEffects.cpp. In 3D on the enemy. At volume 1.0 and pitch 1.0. No voice in it, the 'ow' is surfer_voice_hurt as in the code |

### Super weapons

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `pinball_fire` | Pinball: the machine on the roof shoots five balls. | 3 | no | 1.1 s | -26 | 1 | 400 ms | - | On frame 1 of Machine_Fire, the balls leave from 0.3 to 0.7 s |
| `pinball_bounce` | Pinball: a giant ball bounces off the ground or a crowd. | 8 | no | 0.4 s | -30.5 | 3 | 90 ms | ±4% | On frame 1 of Boing_Bounce |
| `pinball_bumper` | Pinball: a surfer is hit and scores. The bells climb with every hit. | 8, step up | no | 0.2 s | -31 | 3 | 60 ms | - | Versions 1 to 8 are notes going up. Play the next one for each hit of a shot and stay on 8. Back to 1 with pinball_fire |
| `pinball_bonk` | Pinball: Bonk, the board with the clown nose, hits somebody. | 5 | no | 0.2 s | -26 | 2 | 110 ms | ±6% | On frame 1 of Bonk_Bounce |
| `pinball_kid` | Pinball: a surfer stuffed into a beach ball bounces along. | 6 | no | 0.2 s | -30 | 3 | 120 ms | ±8% | On every second landing of BallKid_Bounce |
| `tsunami_wave` | Tsunami: a ring of water and ten whales roll out from the buggy. | 8 | no | 1.7 s | -23 | 2 | - | ±5% | On every shot, 1.5 s apart, instead of personal_wave_big. As soft as that one on purpose |
| `tsunami_cheer` | Tsunami: the whales are proud of their stadium wave. About 1 ring in 5. | 3 | no | 1.0 s | -25 | 1 | 4000 ms | - | 0.6 s after the wave |
| `tsunami_ride` | Tsunami: surfers are carried off on the ring and love it. | 5 | no | 0.8 s | -28 | 2 | 500 ms | ±9% |  |
| `sharknado_start` | Shark-go-round: the swing ride starts up, tickets please. | 2 | no | 1.4 s | -20 | 1 | 500 ms | - | On frame 1 of Sharknado_Appear. Start the loop 1.0 s later, on a beat if you can |
| `sharknado_loop` **!** | Shark-go-round: the sharks are having the best day of their lives. One loop for all tornadoes. | 1 | yes | 6.0 s | -23.5 | 1 | - | - | 6 s, four bars of the battle music, like the ride. Fade in 0.2 s, out 0.5 s. shark_bite as before for each bite |
| `sharknado_end` | Shark-go-round: the ride is over, please leave your shark in the seat. | 2 | no | 1.2 s | -23 | 1 | 500 ms | - | On frame 1 of Sharknado_Vanish |
| `shower_fire` | Meteor shower: T-rex finally gets to throw them. Five coconuts. | 4 | no | 1.2 s | -24 | 1 | 500 ms | ±5% | On frame 1 of RexMortar_Fire, shots on frames 5, 10, 15, 20 and 25 |
| `shower_fall` | Meteor shower: a giant coconut comes down on a cocktail umbrella. | 4 | no | 0.8 s | -30 | 2 | 200 ms | ±6% | 0.8 s, ends with the landing |
| `shower_land` | Meteor shower: the coconut lands, and becomes a cocktail. | 8 | no | 1.1 s | -25 | 3 | 110 ms | ±6% | On frame 1 of Coco_Land. Straw on frame 8, umbrella on frame 12 |
| `fire_tornado_start` | Fire tornado: she enters. Heads turn. | 2 | no | 1.4 s | -20 | 1 | 500 ms | - | On frame 1 of FireTornado_Appear. Start the loop 1.0 s later, on a beat if you can |
| `fire_tornado_loop` **!** | Fire tornado: she dances until everybody has to dance along. One loop for all of them. | 1 | yes | 6.0 s | -25.5 | 1 | - | - | 6 s, four bars of the battle music. Fade in 0.2 s, out 0.4 s |
| `fire_tornado_end` | Fire tornado: a deep curtsy, and she goes out. | 2 | no | 1.2 s | -22.5 | 1 | 500 ms | - | On frame 1 of FireTornado_Vanish |
| `nuke_tub` | Nuclear ducks: the bathtub blows out five giant bubbles. | 4 | no | 1.1 s | -26 | 1 | 500 ms | - | On frame 1 of BathTub_Fire, bubbles on frames 9, 13, 17, 21 and 25 |
| `nuke_fuse` | Nuclear ducks: the bubble pops, the duck spits out its plug and swells up in three gulps. | 6 | no | 1.4 s | -26 | 2 | 180 ms | ±5% | On frame 1 of Duck_Fuse. nuke_boom follows on frame 41, 1.33 s later |
| `nuke_boom` **!** | Nuclear ducks: an even bigger duck, made of foam. | 8 | no | 1.4 s | -22.5 | 3 | 130 ms | ±5% | On frame 1 of FoamDuck_Boom |
| `kraken_dog` | Kraken: 'walk the dog'. A dachshund as long as a bus flies out, gallops through the crowd and is reeled in. | 7 | no | 2.0 s | -23 | 3 | 160 ms | ±6% | On frame 1 of Kraken_WalkTheDog. He lands on frame 15 and is reeled in from frame 36 |
| `kraken_paper` | Kraken: the octopus turns a page. 'Nothing unusual.' | 3 | no | 1.2 s | -26 | 1 | 6000 ms | ±4% | Now and then, with KrakenKennel_Read |
| `dance_drop` **!** | Dance floor: the bass drops. It is a fish, nine metres long. | 4 | no | 2.8 s | -18.5 | 1 | 1000 ms | - | On frame 1 of Bass_Drop, he hits the floor on frame 16. Every 3 s is exactly two bars of the battle music, so keep it on the bar |
| `dance_loop` **!** | Dance floor: everybody copies the fish. | 1 | yes | 3.0 s | -24 | 1 | - | - | 3 s, two bars of the battle music. Turn the music down by 3 dB while it plays, fade out 0.2 s |
| `mother_call` | Alien abduction: he dials, his mother answers before it rings, and she is on her way. | 5 | no | 1.4 s | -25 | 1 | 1500 ms | ±4% | On frame 1 of MumPhone_Call. The dish sends its rings on frames 8 and 13 |
| `mother_phone_loop` | Alien abduction: yes, Mum. No, Mum. The receiver never stops. | 1 | yes | 12.0 s | -33 | 1 | - | - | On the car, with MumPhone_Idle. Off while a mothership is near, because then she says it in person |
| `mother_hangup` | Alien abduction: she hung up. Tuuut. He breathes again. | 3 | no | 1.6 s | -28 | 1 | 4000 ms | ±2% | After the last mothership has left, about every second time |
| `mother_arrive` **!** | Alien abduction: the mothership drops out of the sky, stops dead, and Mum switches on the vacuum cleaner. | 3 | no | 1.8 s | -21 | 2 | 300 ms | ±3% | On frame 1 of Mothership_Arrive. She stops on frame 13, the vacuum starts on frame 21. mother_vacuum_loop fades in from frame 34 |
| `mother_vacuum_loop` **!** | Alien abduction: Mum vacuums the beach. The whirlpool runs upwards, and she has a lot to say about all of this. | 1 | yes | 9.6 s | -27.5 | 2 | - | - | In 3D on the mothership, for 4 s. The second one at pitch 1.06. Fade 0.15 s |
| `mother_slurp` | Alien abduction: thwoop. Another surfer goes up the nozzle and into the bag. | 8 | no | 0.4 s | -26 | 2 | 170 ms | ±8% | When a caught surfer reaches the nozzle, at the top of catch_1 to catch_8 |
| `mother_leave` **!** | Alien abduction: she switches off, burps the bag, nods, and shoots back up. | 3 | no | 1.5 s | -22 | 2 | 300 ms | ±3% | On frame 1 of Mothership_Leave. The bag is squeezed on frame 16, she shoots up from frame 26 |
| `ballet_loop` **!** | Flamingo blender: a kitchen blender that thinks it is a music box. The ballet for eleven flamingos. | 1 | yes | 12.0 s | -28.5 | 1 | - | - | 12 s, eight bars of the battle music: start it on a bar. 2D, on the car. Fade 0.3 s |
| `ballet_saws_loop` | Flamingo blender: the tutus. Six very dizzy saw fish each. | 1 | yes | 4.8 s | -33 | 1 | - | - | One loop for all dancers, in 3D on the car. A turn takes 0.8 s, like Ballerina_Pirouette |
| `ballet_hit` | Flamingo blender: a surfer is caught by a tutu, gets one, and leaves twirling. | 9 | no | 0.5 s | -27 | 3 | 90 ms | ±7% | On frame 1 of Surfer_Pirouette |
| `ballet_appear` | Flamingo blender: a ballerina blows herself up from the toe, and the tutu snaps open. | 4 | no | 1.4 s | -23 | 3 | 90 ms | ±6% | On frame 1 of Ballerina_Appear. The tutu opens on frame 21 |
| `ballet_vanish` | Flamingo blender: a last bow, the valve pops, and she whizzes off like the balloon she is. | 5 | no | 1.3 s | -23 | 3 | 90 ms | ±7% | On frame 1 of Ballerina_Vanish. The valve pops on frame 11 |
| `ballet_leap` | Flamingo blender: a grand jete. She has practised. | 4 | no | 1.2 s | -26 | 1 | 900 ms | ±4% | On frame 1 of Ballerina_Leap, she lands on frame 27 |
| `army_boohoo` **!** | Ghost army: the pacifier pops out through the sheet. BOO! And then: HOO. | 9 | no | 1.0 s | -22 | 2 | 250 ms | ±5% | On frame 1 of Ghost_BooHoo. One sound for all six, on the closest one. Pop on frame 5, BOO on 6, HOO from 10 to 15 |
| `army_march_loop` **!** | Ghost army: a column of haunted prams rolls in your tracks. Somebody hums them a lullaby. It doesn't help. | 1 | yes | 9.6 s | -28 | 1 | - | - | In 3D on the closest pram. 9.6 s, a wheel turns in 0.8 s, like Ghost_March |
| `army_start` **!** | Ghost army: six prams roll out of nowhere, and six blankets come down. | 3 | no | 1.5 s | -21 | 1 | 1000 ms | ±3% | On frame 1 of Ghost_Appear. The blanket lands on frame 15 |
| `army_end` | Ghost army: nobody home. The blankets fall flat, and the prams roll into nothing. | 3 | no | 1.2 s | -23 | 1 | 1000 ms | ±3% | On frame 1 of Ghost_Vanish |
| `army_nightshift` | Ghost army: the ghost on night duty nods off, and jumps awake. Coffee. | 3 | no | 2.6 s | -29 | 1 | 9000 ms | ±3% | On frame 1 of NightShift_Rock, he jumps awake on frame 52 |
| `storm_loop` **!** | Storm grid: a thundercloud that purrs, and a ball of lightning wool from tower to tower. | 1 | yes | 6.0 s | -28 | 1 | - | - | 2D while the grid is up. Fade in 0.3 s, out 0.5 s |
| `storm_zap` | Storm grid: a surfer walks into the wool. | 9 | no | 0.3 s | -26 | 3 | 90 ms | ±7% |  |
| `storm_pounce` **!** | Storm grid: the storm cat has seen the red dot. Wiggle, wiggle, leap, THUNDER. Where is it? | 6 | no | 2.0 s | -19.5 | 2 | 500 ms | ±4% | On frame 1 of Storm_Pounce. She leaps on frame 18, her paws land on frame 27 |
| `storm_chatter` | Storm grid: the cat on the car has seen it too. Ek-ek-ek-ek. | 5 | no | 0.6 s | -28 | 1 | 4000 ms | ±5% | Now and then, with LaserCat_Aim |
| `storm_start` **!** | Storm grid: a small cloud that was having a quiet day. | 2 | no | 2.5 s | -18 | 1 | - | - | On frame 1 of Storm_Appear. She is big on frame 19 |
| `storm_end` | Storm grid: she has rained herself empty. | 2 | no | 1.6 s | -22 | 1 | - | - | On frame 1 of Storm_Vanish |
| `bomber_tower` | Crab bombers: the tower talks to the planes, into a french fry. | 5 | no | 0.9 s | -30 | 1 | 6000 ms | ±4% | Now and then, with Tower_Idle |
| `bomber_launch` | Crab bombers: WAIT turns to GO, and the next plane leaves the drawer. | 5 | no | 1.1 s | -27 | 1 | 500 ms | ±5% | On frame 1 of Tower_Launch. The board turns on frame 6, the plane takes off from 9 to 16 |
| `bomber_fly_loop` **!** | Crab bombers: a seagull with tin propellers, and one fry just out of reach. | 1 | yes | 4.8 s | -31 | 2 | - | - | In 3D on a bomber, for the two closest. The second one at pitch 1.09. Two flaps per 0.8 s, like Bomber_Fly |
| `bomber_drop` | Crab bombers: the feet let go, the gull shoots up, and a mechanic is on his way down. | 7 | no | 1.2 s | -26.5 | 3 | 130 ms | ±7% | On frame 1 of Bomber_Drop, the feet open on frame 8 |
| `bomber_land` **!** | Crab bombers: he lands, the helmet pops off, four wheels, a whirl of spanners. GO! | 8 | no | 1.3 s | -25.5 | 3 | 180 ms | ±6% | On frame 1 of Bomb_Land, that is the hit. The helmet flies on frame 3, the spanners whirl from 7 to 31, GO is on frame 34 |
| `bomber_kart` | Crab bombers: too fast! A surfer leaves as a racing car. | 8 | no | 1.2 s | -27.5 | 3 | 130 ms | ±9% | On GO, with Surfer_Kart. He is gone after 1.5 s |
| `bomber_tips` | Crab bombers: a gull brings the XP home in a bucket. Tips! | 4 | no | 0.9 s | -26 | 1 | 600 ms | ±5% | When a gull with CrabBomber_Tips is over the car |
| `bomber_snack` **!** | Crab bombers: a seagull finally gets the fry. Now nobody is steering. | 4 | no | 2.1 s | -21 | 1 | 900 ms | ±4% | On frame 1 of Bomber_Snack. The beak snaps shut on frame 16 |
| `slide_freeze` | Slip and slide: sunscreen on the road, a sneeze on top, and there's your bob run. | 8 | no | 1.0 s | -27 | 1 | 600 ms | ±7% | On frame 1 of IceRun_Freeze, the sneeze is on frame 9. One for each new stretch, not for each tile |
| `slide_spin` | Slip and slide: nobody can stand on it. A surfer discovers figure skating. | 9 | no | 0.6 s | -26.5 | 3 | 110 ms | ±8% | On frame 1 of Surfer_CamelSpin or Surfer_Slide |
| `slide_bob_loop` **!** | Slip and slide: three surfers in a coffin marked JUST BURIED, with bottles rattling behind it. | 1 | yes | 4.8 s | -27.5 | 2 | - | - | In 3D on the coffin, for the two closest. The second one at pitch 1.1. It leans over every 0.8 s, like Bob_Ride |
| `slide_bob_start` | Slip and slide: a coffin climbs out of the snow like its owner out of bed, and the count gives it a push. | 5 | no | 1.4 s | -24 | 2 | 400 ms | ±5% | On frame 1 of Bob_Appear, it flops down on frame 15 |
| `slide_bob_jump` | Slip and slide: over the end of the run. For a moment nobody is sitting on anything. | 5 | no | 1.4 s | -24 | 2 | 400 ms | ±5% | On frame 1 of Bob_Jump, it takes off on frame 6 and lands on frame 29 |
| `slide_bob_crash` **!** | Slip and slide: nose into the snow, three surfers out, and the coffin stands there like a tombstone. Number 13. | 5 | no | 1.9 s | -20.5 | 2 | 500 ms | ±4% | On frame 1 of Bob_Crash. The nose digs in on frame 9, the surfers land around frame 28 |
| `slide_score` | Slip and slide: the vampire pumps, and gives it a 13. Like everything else. | 5 | no | 2.3 s | -25 | 1 | 5000 ms | ±4% | On frame 1 of Judges_Score. Pumps on frames 4, 16 and 28, the 13 is up on frame 44 |
| `slide_judge_sneeze` **!** | Slip and slide: aah... aaah... CHOO. The snowman's cards fly up, and all three come back. | 5 | no | 1.8 s | -21.5 | 1 | 4000 ms | ±4% | On frame 1 of Judges_Sneeze, the sneeze is on frame 17. Sometimes instead of slide_freeze |
| `slide_melt` | Slip and slide: the run sags and sinks into the road. | 4 | no | 0.9 s | -30 | 1 | 1500 ms | ±5% | On frame 1 of IceRun_Melt, for a whole stretch |
| `storm_lump` | Storm grid: a tower with nothing to do sends its shot through the wool. Glup... it comes out of another tower. | 5 | no | 0.7 s | -26.5 | 3 | 150 ms | ±7% | When a shot goes in. The pop at 0.62 s is where it comes out: if the way takes longer, delay the tower's own shot sound instead |
| `bouncer_closes` **!** | Kraken: the Bouncer. Two giant arms stand at one landing place, and a rope clicks shut. Not with those flip-flops. | 2 | no | 2.1 s | -19.5 | 1 | - | ±3% | At the start of a wave, in 3D at the landing place that closes, and quietly for everybody |
| `bouncer_no` | Kraken: the Bouncer turns somebody away. You're not on the list. | 5 | no | 1.0 s | -24.5 | 1 | 1500 ms | ±5% | When a group is turned round there, not for each surfer |
| `bigone_siren` **!** | Tsunami: the Big One. A siren over the whole beach. You may be looking the other way, so listen. | 1 | no | 4.5 s | -15 | 1 | - | - | 2D, 3 s before the wave comes. bigone_wave starts at 3.0 s |
| `bigone_wave` **!** | Tsunami: the Big One. A wave as wide as the map with ten giant Flos on it takes everybody back to the beach. They love it. | 1 | no | 6.0 s | -12.5 | 1 | - | - | 2D while the wave crosses the map, about 5 s. Turn the music down by 6 dB |
| `bigone_lands` **!** | Tsunami: the Big One puts everybody down in one big heap. They look around. | 2 | no | 2.3 s | -17 | 1 | - | ±3% | When they land, in 3D on the heap |
| `sitter_rises` **!** | Ghost army: the Babysitter. Six babies climb on top of each other under one quilt and pretend to be a grown-up. | 2 | no | 2.2 s | -19.5 | 1 | - | ±3% | When it stands up, every 20 s |
| `sitter_loop` **!** | Ghost army: the Babysitter stands guard. Hm-hm. Very grown-up. | 1 | yes | 6.0 s | -26 | 1 | - | - | In 3D on it for 12 s. The weapons that fire out of its sleeve keep their own sounds |
| `sitter_falls` **!** | Ghost army: the Babysitter falls apart. BOO-HOO! And everybody runs. | 2 | no | 2.4 s | -16 | 1 | - | ±3% | After 12 s, when everybody within 24 m runs. The BOO is at 0.35 s |
| `mum_tidies` | Alien abduction: Mum tidies up. Pots, noodles and oven gloves fly up into her bag. And not another word. | 7 | no | 1.0 s | -24.5 | 2 | 400 ms | ±6% | Each time she takes a layer off somebody, once per group |
| `mum_tidies_boss` **!** | Alien abduction: Mum takes the hat off a boss. In this house we don't wear hats at the table. | 2 | no | 1.8 s | -19 | 1 | 2000 ms | ±3% | When a boss loses something, and takes 35% more damage for 12 s |
| `pitstop_part` **!** | Crab bombers: they bolt something onto a boss. Wheel, wheel, wheel, wheel, and a rear wing. | 5, step up | no | 1.0 s | -19.5 | 1 | 300 ms | - | 1 to 4 for the wheels, 5 for the wing, then pitstop_go. The notes climb, so you hear how far they are |
| `pitstop_go` **!** | Crab bombers: GO! The boss is a racing car now, and drives home. Backwards. | 2 | no | 2.2 s | -15.5 | 1 | 1000 ms | ±3% | After the fifth part. Then pitstop_loop on him until he stops |
| `pitstop_loop` **!** | Crab bombers: a boss on four wheels, straight through his own surfers. | 1 | yes | 4.0 s | -20.5 | 1 | - | - | In 3D on the boss for 120 m. For everybody he hits use bomber_kart now and then. Then pitstop_stops |
| `pitstop_stops` **!** | Crab bombers: the wheels come off. The boss sits there and wonders how he got home. | 2 | no | 2.1 s | -18.5 | 1 | 1000 ms | ±3% | Where he stops. He is dizzy for 3 s |
| `smoothie_glass` | Flamingo blender: Smoothie. One more glass is full. The jug holds twelve. | 12, step up | no | 0.9 s | -23.5 | 1 | 400 ms | - | By how full the jug is: 1 for the first glass, 12 when it's full. It climbs like water in a jug, so you hear how much you have |
| `smoothie_pour` **!** | Flamingo blender: Smoothie. All of it goes over the boss. Fruit, flip-flops and sunscreen. | 2 | no | 2.8 s | -15 | 1 | - | ±3% | When the jug pours over a boss, it hits him at 0.45 s |
| `foamparty_patch` | Nuclear ducks: Foam party. A patch of foam stays behind. | 6 | no | 0.8 s | -27 | 2 | 250 ms | ±7% | When a patch lands, after nuke_boom |
| `foamparty_wade_loop` | Nuclear ducks: Foam party. A crowd wades through a bubble bath. | 1 | yes | 5.0 s | -30 | 1 | - | - | In 3D on the closest patch with surfers in it |
| `foamparty_goes` **!** | Nuclear ducks: Foam party. Something heavy steps in, and one patch after the other goes up. | 8, step up | no | 0.8 s | -20.5 | 4 | 80 ms | - | One for each patch in a chain, 1 for the first, stay on 8 after that. The notes climb |
| `bobrun_catches` | Slip and slide: your own bobsleigh run. Somebody steps in, and off he goes in a coffin. | 6 | no | 1.1 s | -24.5 | 2 | 250 ms | ±7% | When the run catches somebody. Then slide_bob_loop on the coffin |
| `moat_loop` **!** | Shark-go-round: the tank has a moat. Fins cut through the grass, round and round. | 1 | yes | 8.0 s | -28 | 1 | - | - | In 3D on the tank while sharks are there. From 3 sharks volume 0.5, from 24 volume 1.0 |
| `moat_bite` | Shark-go-round: a shark jumps out of the lawn and bites. | 8 | no | 0.9 s | -24 | 3 | 120 ms | ±8% | On each bite, the jaws snap at 0.18 s |
| `moon_starts` **!** | Meteor shower: Moon gravity. Everybody's feet leave the ground. Slowly. | 1 | no | 2.5 s | -18 | 1 | - | - | 2D, every 30 s. Then moon_loop for 8 s |
| `moon_loop` **!** | Meteor shower: Moon gravity. Hop... hop... hop. | 1 | yes | 8.0 s | -24.5 | 1 | - | - | 2D for 8 s. It's one full round, so start it once and let it run out. Put a low-pass at 1500 Hz on the battle music meanwhile, if you can |
| `moon_ends` **!** | Meteor shower: Moon gravity is over. Plonk. All of them. | 1 | no | 0.9 s | -19.5 | 1 | - | - | 2D, 0.4 s before it ends |
| `drop_build_up` **!** | Dance floor: the Drop. Three seconds in which everybody knows what is coming. | 1 | no | 2.9 s | -16.5 | 1 | - | - | Exactly 3.0 s, two bars of the battle music: start it on a bar, with Star_BuildUp. Fade the battle music down by 9 dB over it. Then drop_drops on the next bar |
| `drop_drops` **!** | Dance floor: the Drop. Everything you own fires at once, and the whole map jumps. | 2 | no | 1.6 s | -12.5 | 1 | - | - | On the bar after drop_build_up, together with the hit of Bass_Drop. Instead of the sounds of all the towers and weapons that fire, or it's only noise. Battle music back to full right away |
| `ole_throw` **!** | Fire tornado: she spins your car round and throws it across the map. OLE! | 2 | no | 2.4 s | -15 | 1 | 1000 ms | ±2% | When she catches your car. She lets go at 0.72 s |
| `ole_lands` **!** | Fire tornado: your car lands in the middle of the crowd. Thank you, thank you. | 2 | no | 1.9 s | -15 | 1 | 1000 ms | ±3% | On the landing, instead of the car's own landing sound |
| `jackpot` **!** | Pinball: JACKPOT! The reels go wild, every bell rings, and a chest pops out in front of you. | 1 | no | 4.2 s | -14 | 1 | - | - | At 2,500 hits. The chest pops out at 2.4 s, that's chest_appear and included here. Turn the music down by 6 dB for 3 s |
| `drive_film_start` **!** | Drive-in: a cinema screen gets up behind the crowd. Three proud notes, and everybody sits down. | 2 | no | 1.3 s | -24 | 1 | 3000 ms | ±5% | When the screen appears, on frame 1 of Screen_Up. It has to be heard from 40 m away |
| `drive_film_loop` | Drive-in: the projector ticks, and the film has music. | 1 | yes | 4.0 s | -33 | 1 | - | - | As long as the film runs, at the screen. Fade in 0.1 s, out 0.1 s |
| `drive_the_end` **!** | Drive-in: THE END. All the popcorn of a cinema at once, and everybody is thrown out. | 3 | no | 1.1 s | -21.5 | 1 | 1500 ms | ±5% | On frame 1 of Screen_Down |
| `brigade_loop` | Fire brigade: a stream of water and a stream of fire that can't stand each other. | 1 | yes | 4.0 s | -32 | 1 | - | - | One loop for all jets. Fade in 0.08 s, out 0.15 s. It's on for most of the round, so it stays quiet |
| `brigade_steam` | Fire brigade: fire meets water. Pshhh. | 6 | no | 0.7 s | -30 | 2 | 250 ms | ±6% | On frame 1 of Steam_Puff, about twice a second |
| `brigade_bucket` | Fire brigade: a full bucket takes off, a bit too proud. | 4 | no | 0.8 s | -27.5 | 2 | 400 ms | ±5% | When the bucket appears |
| `brigade_fill` **!** | Fire brigade: a bucket goes into the tank. Glug, and a little ding. | 4 | no | 0.7 s | -26 | 2 | 400 ms | ±5% | When the bucket arrives |

### Loot

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `loot_drop` **!** | A loot box lands on the map. | 3 | no | 0.9 s | -21 | 2 | 200 ms | ±4% | On touchdown. Everyone may hear it, quieter from far away |
| `loot_idle` | The box clacks its teeth while it waits. For the closest box only. | 4 | no | 0.3 s | -30 | 1 | 1500 ms | ±5% | On frame 34 of Loot_Idle, every second time |
| `loot_open` **!** | The box shakes, bursts open and rolls its tongue out. Three bubbles rise. | 2 | no | 2.6 s | -17 | 1 | 300 ms | - | On frame 1 of Loot_Open. The burst comes after 1.08 s. Turn the battle music down by 8 dB until the choice is made |
| `loot_choose` | You take one of the three: the sticker grows and dives into its slot. | 3 | no | 1.2 s | -20 | 1 | 200 ms | - | 0.78 s to the slot. No sound of its own for the two signs that fall |
| `loot_rare` | A rare find among the three. | 1 | no | 1.4 s | -19 | 1 | - | - | When its sign flies out. Plays instead of the epic one, never both |
| `loot_epic` **!** | An epic find: everybody claps. | 1 | no | 2.6 s | -16.5 | 1 | - | - | When its sign flies out |
| `loot_merge` **!** | Two maxed weapons and the right effect become a super weapon. | 1 | no | 5.0 s | -13 | 1 | - | - | The three stickers meet after 0.9 s, the name lands at 1.15 s. Turn the music down by 10 dB for 4 s |
| `chest_appear` **!** | A chest has appeared somewhere: 'yoo-hoo'. | 3 | no | 1.0 s | -19 | 1 | 1000 ms | - | 2D, panned to its side. Together with loot_drop in 3D |
| `chest_hurry_loop` **!** | The chest is about to leave: its teeth tick like a clock. | 1 | yes | 1.0 s | -26 | 1 | - | - | For the closest chest, in its last 10 s. Pitch 1.0, then 1.3 in the last 4 s. 3D, but never below half volume while the arrow to it shows |
| `chest_gone` | Too late: the chest shuts and hops off. | 2 | no | 1.2 s | -21 | 1 | 500 ms | ±3% |  |

### Surfers

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `surfer_bonk` | Any hit on a surfer that doesn't beat them. | 10 | no | 0.2 s | -25 | 4 | 45 ms | ±10% | The most frequent sound of all. Above the limit, skip new ones instead of cutting old ones |
| `surfer_slide` | A surfer slips on soapy water or ice, or gets pushed back. | 6 | no | 0.5 s | -29 | 3 | 120 ms | ±10% |  |
| `surfer_wipeout` | A surfer is beaten: they go down with a splash. | 10 | no | 0.7 s | -23 | 5 | 50 ms | ±9% | In big crowds this is the main reward sound |
| `surfer_voice_hurt` | A short 'ow' or 'oof' on some hits. About 1 hit in 6. | 8 | no | 0.2 s | -26 | 2 | 220 ms | ±12% |  |
| `surfer_voice_wipeout` | A tumbling 'waaah' when a surfer is beaten. About 1 wipeout in 4. | 8 | no | 0.7 s | -25 | 2 | 300 ms | ±12% |  |
| `surfer_voice_cheer` | Surfers land from the ship, start an attack or hit something. Now and then. | 6 | no | 0.5 s | -28 | 2 | 600 ms | ±12% |  |
| `surfer_voice_cold` | A shivering 'brrr' when a surfer is slowed or frozen. About 1 in 5. | 4 | no | 0.6 s | -28 | 2 | 500 ms | ±10% |  |
| `crowd_far` | A crowd in the distance. Volume follows how many surfers are near the camera. | 1 | yes | 20.0 s | -34 | 1 | - | - | Fade in from 5 surfers, full at 40 |
| `crowd_big` | A big crowd close by. Fade it in on top of the far one. | 1 | yes | 16.0 s | -29 | 1 | - | - | Fade in from 40 surfers, full at 150 |
| `surfer_voice_hot` | Hot feet: 'hoo, hah, hee' on the burning road. About 1 surfer in 6. | 6 | no | 0.5 s | -27 | 2 | 350 ms | ±11% |  |

### Enemies

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `kite_fly_loop` | A kite surfer in the air: the ray flutters, the cords hum. | 1 | yes | 4.8 s | -28 | 3 | - | - | In 3D on the kite. For the 3 closest ones, the others are silent |
| `kite_voice` | A kite surfer whoops up in the sky, so you look up. | 5 | no | 1.0 s | -23 | 1 | 1800 ms | ±8% | When kites come near, then every 4 to 7 s while any are close |
| `kite_attack` | A kite surfer dives and kicks. | 4 | no | 0.8 s | -24 | 2 | 200 ms | ±6% | Start on frame 5 of Attack, the kick lands 0.4 s later |
| `kite_hit` | A kite surfer is hit and spins on the cords. | 5 | no | 0.4 s | -26 | 2 | 120 ms | ±9% |  |
| `kite_fall` | A kite surfer drops out of the sky, screaming happily. | 5 | no | 1.6 s | -23 | 2 | 250 ms | ±7% | When Fall begins. Stop it with a 0.05 s fade when they reach the ground and play kite_crash |
| `kite_crash` | Head first into the sand. Then the underpants snap back. | 4 | no | 1.7 s | -21 | 2 | 200 ms | ±5% | On frame 1 of Crash. The snap comes on frame 34 |
| `goose_honk` **!** | The furious goose is coming. This is the warning: you hear it before you see it. | 7 | no | 0.5 s | -18 | 2 | 350 ms | ±4% | Every 1.2 to 2 s from 60 m away, in 3D, from the side it comes from. Full volume up to 30 m. Every 0.6 s closer than 12 m |
| `goose_run_loop` **!** | Big wet feet, a rattling bucket and a panting goose. | 1 | yes | 2.4 s | -25 | 2 | - | - | In 3D on the goose, up to 45 m. Speed 1.0 is 13 m/s |
| `goose_bite` **!** | The goose bites the buggy. | 4 | no | 0.7 s | -21 | 2 | 200 ms | ±6% | Start on frame 5 of Attack, the beak closes 0.27 s later |
| `goose_hit` | The knight on the goose is hit: his bucket rings. | 5 | no | 0.2 s | -23 | 2 | 120 ms | ±7% |  |
| `goose_wipeout` **!** | The goose somersaults, the knight lands on his bucket, an egg comes out. | 2 | no | 2.6 s | -17.5 | 1 | 400 ms | ±4% | On frame 1 of Wipeout. The knight lands on frame 22, the egg on frame 46 |
| `carrier_walk_loop` | Nine kids in one coat pretend to be an adult. They mumble and shush each other. | 1 | yes | 4.8 s | -28 | 2 | - | - | In 3D, for the 2 closest ones |
| `carrier_attack` | The whole stack slams its sleeves down. | 3 | no | 1.0 s | -22 | 2 | 200 ms | ±6% | Start on frame 6 of Attack, the slam comes 0.5 s later |
| `carrier_hit` | The coat is hit: somebody inside says ow. | 6 | no | 0.3 s | -25 | 2 | 100 ms | ±8% |  |
| `carrier_burst` **!** | The coat swells, pops, and nine small surfers fly out. | 4 | no | 1.9 s | -18 | 2 | 250 ms | ±4% | On frame 1 of Burst, the pop is on frame 15 |
| `small_voice_hurt` | A small surfer is hit: a tiny 'eep'. About 1 hit in 6. | 8 | no | 0.2 s | -28 | 2 | 200 ms | ±10% |  |
| `small_voice_wipeout` | A small surfer is beaten: a tumbling squeal, then a giggle. About 1 in 5. | 7 | no | 0.8 s | -27 | 2 | 300 ms | ±10% |  |
| `small_voice_cheer` | Small surfers run in: 'yiii', 'yahoo', 'nanana'. | 7 | no | 0.4 s | -29 | 2 | 500 ms | ±10% |  |
| `small_run_loop` | Lots of little feet. One loop for all small surfers. | 1 | yes | 3.0 s | -35 | 1 | - | - | Fade in from 3 of them, full at 15 |
| `small_wipeout` | A small surfer lands on their bum, then their own board bonks them. | 7 | no | 0.7 s | -26 | 3 | 90 ms | ±9% | On frame 15 of Wipeout, the bonk comes 0.37 s later |
| `small_slap` | A small surfer slaps the ground with the board. | 5 | no | 0.1 s | -28 | 2 | 110 ms | ±8% | On frame 13 of Attack |
| `rubber_boing` | Rubber surfer: a small hit. It does nothing at all, and everybody can hear it. | 9 | no | 0.4 s | -26 | 3 | 80 ms | ±8% | On frame 1 of Rubber_Boing_A or _B, instead of surfer_bonk. So you hear that you need something stronger |
| `rubber_pop` | Rubber surfer: a strong hit. The plug pops, he gets thin, and plugs himself again. | 4 | no | 1.8 s | -23.5 | 2 | 300 ms | ±6% | On frame 1 of Rubber_Pop. The plug pops on frame 4, he is tight again on frame 45 |
| `rubber_pump` | Rubber surfer: three strokes with the air pump. He always leaks a bit. | 3 | no | 1.5 s | -29.5 | 1 | 1500 ms | ±6% | On frame 1 of Rubber_Pump, three strokes in 1.6 s |
| `rubber_deflate` **!** | Rubber surfer: somebody pulled the plug for good. He flies off like a balloon, and lies flat. | 5 | no | 2.2 s | -22 | 2 | 250 ms | ±6% | On frame 1 of Rubber_Deflate. He takes off on frame 9 and lies flat from frame 53 |
| `leader_loop` **!** | The leader: a general in a newspaper hat hums his own march. On his back the loot rattles. | 1 | yes | 6.0 s | -28.5 | 1 | - | - | In 3D on the closest leader, up to 90 m, so you can find him by ear. 6 s, four bars of the battle music. His steps fit if Leader_March plays at 0.8 speed, otherwise nobody will count |
| `leader_command` | The leader: there! There! And THERE! Nobody listens. | 5 | no | 1.7 s | -24 | 1 | 3000 ms | ±5% | On frame 1 of Leader_Command, he points on frames 14, 24 and 34 |
| `leader_beaten` **!** | The leader is beaten: his own chest pushes itself off, and he lands on his face. | 4 | no | 1.4 s | -21.5 | 1 | 600 ms | ±5% | On frame 1 of Leader_Beaten. The chest leaves on frame 6, he hits the ground on frame 21. Start leader_chest at the same time as Chest_Free |
| `leader_chest` **!** | The leader's chest is free! One somersault, a laugh, and on go the sunglasses. | 2 | no | 2.5 s | -19.5 | 1 | 1000 ms | ±3% | On frame 1 of Chest_Free, it lands on frame 25. Then it is the normal loot chest |
| `chain_link` **!** | The chain: everybody grabs a hand. Click, click, click. | 4 | no | 1.0 s | -23.5 | 1 | 600 ms | ±5% | On frame 1 of Chain_Link, the hands meet on frame 8 |
| `chain_cancan_loop` **!** | The chain: they have closed in, so there is time for a dance. The boards on their backs kick along. | 1 | yes | 6.0 s | -26 | 1 | - | - | In 3D on the closest one, while they play Chain_Kick or Chain_Sway. 6 s, four bars of the battle music: play the clips at 1.067 speed and every kick is on the beat |
| `chain_weak` **!** | The chain: the weakest link really needs the toilet. Drive through there! | 6 | no | 0.8 s | -25 | 1 | 1800 ms | ±5% | In 3D exactly on him, about every 3 s while the ring is closed. It's how you find the weak spot by ear |
| `chain_close` **!** | The chain: four small steps to the middle. It gets tight. | 3 | no | 1.4 s | -23.5 | 1 | 1000 ms | ±4% | On frame 1 of Chain_Close, one step every 0.4 s |
| `chain_look_up` | The chain: you jump over them, and nine heads follow. Ooooooh. | 3 | no | 1.9 s | -23.5 | 1 | 1500 ms | ±4% | On frame 1 of Chain_LookUp, you are right above them on frame 31 |
| `chain_torn` **!** | The chain tears: one spins round twice, and then looks for the hand he was holding. | 5 | no | 1.6 s | -21 | 1 | 500 ms | ±5% | On frame 1 of Chain_Torn_R or _L, for the one beside the car |
| `tough_hit` | A tough one, step 1: water wings and pool noodles take the hit. | 7 | no | 0.2 s | -26.5 | 3 | 80 ms | ±8% | Instead of surfer_bonk, as long as he wears step 1 |
| `tough_hit_pot` | A tough one, step 2: a hit on the cooking pot. BONG. | 8 | no | 0.4 s | -25 | 3 | 90 ms | ±7% | Instead of surfer_bonk, as long as he wears step 2. The more often you hear it, the more you should bring something bigger |
| `tough_off` **!** | A tough one loses his gear: pot, grate and noodles, all over the road. | 4 | no | 0.9 s | -22.5 | 2 | 250 ms | ±6% | When he drops from step 2 to 1. For step 1 to none use tough_off_small |
| `tough_off_small` | A tough one loses his water wings. Mother won't be happy. | 4 | no | 0.7 s | -24.5 | 2 | 250 ms | ±6% | When he drops from step 1 to none |
| `lullaby_song` **!** | The lullaby singer: three seconds of the softest song in the world. If he gets to the end, your tower is asleep. | 3 | no | 3.2 s | -18.5 | 1 | 1000 ms | - | 3.0 s until the tower sleeps, in 3D on him, up to 120 m: you have to hear this one. Start it together with Sing_Song from frame 26, and Sing_High 1.17 s later: then every strum fits, the high note begins at 1.75 s with his hand on his heart, and frame 56 of it is second 3.0. Stop it in 0.05 s when he's interrupted and play lullaby_broken |
| `lullaby_broken` **!** | The lullaby singer is interrupted. Twang. He has to start again. | 4 | no | 0.6 s | -21 | 1 | 600 ms | ±5% | When he's hit hard, stunned, frozen or pushed away while he sings |
| `lullaby_sleeps` **!** | A tower falls asleep. A nightcap, and a very big yawn. | 3 | no | 1.9 s | -18.5 | 1 | 800 ms | ±3% | In 3D on the tower and quietly for everybody, at second 3.0 of the song, when the cap lands: frame 56 of Sing_High and frame 13 of Cap_On. Then lullaby_snore_loop with Cap_Sleep |
| `lullaby_snore_loop` **!** | A tower is asleep and snores. Drive past to wake it up. | 1 | yes | 6.0 s | -24 | 2 | - | - | In 3D on the sleeping tower, up to 100 m, so you can find it. One breath is 3.0 s: start it on frame 1 of Cap_Sleep and the cap breathes along. Always at pitch 1.0. Stop it with lullaby_wakes |
| `lullaby_wakes` **!** | The tower is awake again. Hm? What? I wasn't asleep! | 3 | no | 1.2 s | -19 | 1 | 500 ms | ±4% | When you drive past, or after 12 s |
| `lullaby_down` | The lullaby singer is beaten. The line snaps, the moon falls on his hair, he catches it, and takes it to bed. | 2 | no | 3.0 s | -23 | 1 | 500 ms | ±5% | On frame 1 of Sing_Down. The line snaps on frame 7, the moon lands on 11, he has it on 26 and sleeps on it from 58 |
| `lullaby_bonk` | The lullaby singer hits something with a ukulele. It's out of tune now. | 3 | no | 1.4 s | -22 | 1 | 400 ms | ±6% | On frame 1 of Sing_Attack, it lands on frame 21 |
| `melon_throw` | The melon dad: one very long breath, and hup. | 4 | no | 1.4 s | -23 | 1 | 1000 ms | ±5% | In 3D on him, up to 90 m, on frame 1 of Dad_Throw. The melon leaves his hands after frame 27, then melon_flies |
| `melon_aims` | The melon dad licks his finger, twice, and holds it in the wind. Hmm. Yes. | 3 | no | 2.6 s | -28 | 1 | 2500 ms | ±5% | On frame 1 of Dad_Aim, he licks on frame 48 and 54. When he throws, melon_throw |
| `melon_flies` **!** | A melon is in the air, on its way to your tank. You have two seconds. | 3 | no | 2.0 s | -20 | 2 | 400 ms | - | 2.0 s from his hands to the tank, in 3D on the melon and also quietly for everybody. Then melon_tank, or melon_lands when it's thrown at you |
| `melon_tank` **!** | A melon hits the water tank. BONK, splosh. | 5 | no | 0.8 s | -17.5 | 1 | 150 ms | ±5% | Instead of tank_hit, for everybody. It's how you notice that somebody throws from far away |
| `melon_lands` | A melon lands where you just were. Splotch. | 5 | no | 0.6 s | -21 | 2 | 150 ms | ±7% | When it hits the ground. If it hits you, car_hit on top |
| `melon_cheer` | The melon dad: a perfect throw, again. He does the dance he does at every wedding, and sings it himself. | 3 | no | 3.0 s | -25.5 | 1 | 4000 ms | ±5% | On frame 1 of Dad_Cheer. Four disco poses 0.4 s apart, rolling arms, and the belly |
| `melon_down` | The melon dad is beaten. All his melons roll away, and he sits down on the last one. It holds for half a second. It's a good one, though. | 3 | no | 4.5 s | -21 | 1 | 500 ms | ±5% | On frame 1 of Dad_Down, 4.3 s. The basket lands on frame 21, he sits from 66, the melon bursts on 79, and he tastes it from 108. If he has to be gone sooner, fade it with him |
| `hitch_hey` **!** | The hitchhiker: hello! Are you going to the tank? | 5 | no | 0.7 s | -23 | 1 | 2500 ms | ±5% | In 3D on him when you come within 20 m and are slow enough. Faster than 13 m/s he can't get on |
| `hitch_on` **!** | The hitchhiker is on your car. Thank you so much! | 4 | no | 1.0 s | -19.5 | 1 | 300 ms | ±4% | 2D when he lands on the car. The pitch goes down with each one: 1.0, 0.94, 0.88 and 0.82 for the fourth, because the car gets heavier |
| `hitch_ride_loop` **!** | The hitchhikers enjoy the ride. A pan clatters, somebody hums. | 1 | yes | 6.0 s | -26.5 | 1 | - | - | 2D while at least one sits on the car. Volume 0.6 for one, 1.0 for four. A flip, a drift or a hard landing gets rid of them |
| `hitch_thanks` **!** | The hitchhiker: this is me. Thanks for the lift! And now he hits your tank. | 3 | no | 1.4 s | -19.5 | 1 | 500 ms | ±4% | When he hops off, 25 m from the tank. It should make you say 'oh no' |
| `hitch_off` **!** | The hitchhiker is thrown off, and his tent unfolds over him. | 5 | no | 1.2 s | -20.5 | 2 | 150 ms | ±6% | On a flip, a drift or a hard landing, once per hitchhiker |
| `twins_loop` | The get-along twins argue. You pushed me! No, YOU pushed ME! | 1 | yes | 6.0 s | -27.5 | 1 | - | - | In 3D on the closest pair |
| `twins_one_down` **!** | One twin is beaten. He hangs in the shirt. Four seconds, then the other one wakes him up! | 3 | no | 0.7 s | -20 | 1 | 300 ms | ±4% | When one of the two is beaten, then twins_waking starts right away |
| `twins_waking` **!** | The get-along twins: he drags his brother along, stops, shakes him, and SLAP. Awake again. | 2 | no | 6.0 s | -20 | 1 | 500 ms | - | A clock you can hear, 5.23 s until the slap: 4.0 s of Twin_Drag, then Twin_Wake, where the slap is on frame 38. Start it on frame 1 of the drag, one step per 0.5 s. In 3D on them, up to 80 m. If you beat the second one in time, stop it in 0.05 s and play twins_hug |
| `twins_attack` | The get-along twins hit something together. That was him! No, that was HIM! | 3 | no | 1.9 s | -22 | 1 | 400 ms | ±5% | On frame 1 of Twin_Attack. Both hit on frame 21, from 34 they blame each other |
| `twins_hug` **!** | Both twins are beaten. They sit there and look at each other. And hug. | 3 | no | 3.3 s | -20 | 1 | 400 ms | ±4% | On frame 1 of Twin_Down. They land on their seats on frame 21, look at each other from 46 and hug from 73. Leave the gap in between, it's the joke |
| `comber_loop` **!** | The beachcomber: bip... bip.. bip. His detector has found your XP. | 1 | yes | 4.0 s | -26.5 | 1 | - | - | In 3D on the closest one. Pitch 0.85 with an empty sack, up to 1.2 when it's almost full |
| `comber_scoop` | The beachcomber puts your XP into his sack. Yours! | 5 | no | 0.4 s | -24.5 | 1 | 350 ms | ±6% | Each time he picks something up. For you it should sound like a small loss |
| `comber_full` **!** | The beachcomber: the sack is full. He looks around. And runs. | 3 | no | 1.3 s | -20 | 1 | 800 ms | ±4% | When the sack is full and he turns round. In 3D and quietly for everybody: chase him! |
| `comber_flees_loop` **!** | The beachcomber runs home with everything you've earned. | 1 | yes | 3.6 s | -23.5 | 1 | - | - | In 3D on him, up to 120 m. He's gone after about 30 s |
| `comber_bursts` **!** | The beachcomber is caught. The sack bursts, and there's a bit more in it than he took. | 3 | no | 1.6 s | -17.5 | 1 | 500 ms | ±4% | When he's beaten with something in the sack. Then the normal xp sounds |
| `worrier_dresses` | The worried mum puts water wings on somebody. Nobody goes surfing without water wings! | 6 | no | 1.1 s | -23 | 1 | 600 ms | ±5% | When the gear appears, once for the group. Beat her first |
| `worrier_down` | The worried mum is beaten. The bag tips over her, and now she wears everything herself. | 2 | no | 2.5 s | -21.5 | 1 | 500 ms | ±5% | On frame 1 of Mum_Down. The bag is over her on frame 25, the tissue waves from frame 55 |
| `worrier_spits` | The worried mum spits on a tissue and wipes a surfer's face. Hold still! | 4 | no | 1.8 s | -25 | 1 | 900 ms | ±6% | On frame 1 of Mum_Spit. She wipes from frame 28 to 46 |
| `worrier_swings` | The worried mum hits you with the bag that says JUST IN CASE. | 3 | no | 1.3 s | -22 | 1 | 400 ms | ±6% | On frame 1 of Mum_Attack, she hits on frame 19 |
| `sneak_loop` **!** | The cardboard sneak: tip, toe, tip, toe. Trees don't do that. | 1 | yes | 6.0 s | -28.5 | 1 | - | - | In 3D on the closest one within 35 m, while he still has his cardboard. It's the only hint |
| `sneak_caught` **!** | The cardboard sneak is caught. The tree falls over, and there he stands in his underpants. | 4 | no | 1.3 s | -20 | 1 | 300 ms | ±5% | When the cardboard is knocked away. From now on towers see him |
| `builder_loop` **!** | The sandcastle builder digs. In eight seconds he opens a hotel. | 1 | yes | 4.0 s | -23.5 | 1 | - | - | In 3D on him for the 8 s, up to 90 m. Start it on frame 1 of Build_Dig and leave it at pitch 1.0: the sand flies on frames 12, 26 and 40, and he pats the wall on 49 and 57 |
| `builder_opens` **!** | The sandcastle builder's hotel is open. Ding! Five stars, minus four. | 2 | no | 2.6 s | -18 | 1 | 800 ms | ±3% | On frame 1 of Hotel_Rise, in 3D and quietly for everybody. The signs drop into place and the bell rings at 1.0 s. Then builder_guest for each guest until you drive through it |
| `builder_guest` | A guest checks out of the sandcastle. Straight away. | 5 | no | 0.5 s | -24 | 1 | 600 ms | ±6% | On each small surfer who comes out |
| `builder_breaks` **!** | You drive through the sandcastle. Checkout time. | 4 | no | 0.9 s | -17.5 | 1 | 400 ms | ±4% | When the car goes through it |
| `builder_cries` | The sandcastle builder sees his life's work break. He falls on his knees and sobs. | 3 | no | 3.0 s | -23.5 | 1 | 1500 ms | ±5% | On frame 1 of Build_Cry, together with builder_breaks. He's on his knees from frame 40, and sobs from 58, every 10 frames. If he goes on crying after that, let him do it quietly |
| `builder_swats` | The sandcastle builder hits you with his spade. Flat, like a fly. | 3 | no | 1.2 s | -22 | 1 | 400 ms | ±6% | On frame 1 of Build_Attack, the spade lands on frame 19 |
| `builder_down` | The sandcastle builder is beaten: his own spade comes back down on his bucket, and the bucket slips over his face. | 2 | no | 2.5 s | -21.5 | 1 | 500 ms | ±5% | On frame 1 of Build_Down. The spade hits the bucket on frame 28, he sits down on nothing on 62 |
| `balloon_pops` **!** | The balloon seller: one balloon less. | 8, step up | no | 0.3 s | -23.5 | 3 | 60 ms | - | By how many are gone: 1 for the first, 8 for the last. It climbs, so you hear how far he is |
| `balloon_loop` **!** | The balloon seller floats by. Balloons rub against each other, and he has regrets. | 1 | yes | 5.0 s | -28 | 1 | - | - | In 3D on the closest one |
| `balloon_falls` **!** | The balloon seller: no balloons left. He looks down. | 3 | no | 1.6 s | -20 | 1 | 500 ms | ±5% | After the last pop. From 4 m up he lands after 0.9 s: that's in here, together with the hat |
| `tire_loop` **!** | The tire roller: round and round and round, and he regrets every one. | 1 | yes | 4.6 s | -24 | 2 | - | - | In 3D on him, pitch with his speed. One turn is 1.15 s at 6.5 m/s. The second one at pitch 1.1 |
| `tire_rammed` **!** | You ram the tire roller. STRIKE, back through his friends. | 5 | no | 1.0 s | -17.5 | 1 | 300 ms | ±5% | When you hit him. For everybody he knocks over use strike_pin |
| `tire_falls` | The tire roller falls over, like a coin. He sees stars, and the inside of a tire. | 3 | no | 1.8 s | -22 | 1 | 400 ms | ±5% | With Tire_Wobble, then he's dizzy for 3 s and takes more damage |
| `tire_tank` **!** | The tire roller crashes into the water tank. | 3 | no | 0.8 s | -17.5 | 1 | 300 ms | ±5% | Instead of tank_hit |

### Tower breakers

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `breaker_step` | A tower breaker stomps along. | 8 | no | 0.4 s | -25 | 3 | 110 ms | ±6% | Every 0.33 s per breaker, on both steps of Run. For the 3 closest ones |
| `breaker_growl` **!** | A breaker has picked a tower: a cocky 'hrrm'. | 5 | no | 0.7 s | -21 | 1 | 1500 ms | ±6% | When one comes within 40 m of a tower, then about every 5 s |
| `breaker_smash` **!** | A breaker winds up and slams both fists into a tower. | 5 | no | 1.4 s | -18.5 | 2 | 180 ms | ±5% | On frame 1 of Attack, the hit comes on frame 25. Includes the tower's own crack, so don't add tower_hit |
| `breaker_hit` | A tower breaker is hit: solid muscle. | 6 | no | 0.3 s | -25 | 3 | 80 ms | ±7% |  |
| `breaker_voice_hurt` | 'Hey!' and 'oof' from a tower breaker. About 1 hit in 6. | 5 | no | 0.3 s | -23 | 1 | 400 ms | ±7% |  |
| `breaker_wipeout` **!** | A tower breaker is beaten: he flips over and lands like a piano. | 5 | no | 1.9 s | -19 | 2 | 150 ms | ±5% | On frame 1 of both wipeouts, he lands 0.87 s later |

### Boss: surf van

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `van_entrance` **!** | Party Wave jumps off a ramp, lands and honks. | 1 | no | 3.0 s | -14 | 1 | - | - | On frame 1 of Entrance, it lands on frame 13. Start music_battle_5_boss on the next bar |
| `van_horn` | The van honks now and then, about every 8 s. | 3 | no | 1.3 s | -21 | 1 | 4000 ms | - |  |
| `van_drive_loop` **!** | The van drives. In 3D on the van. | 1 | yes | 4.0 s | -26 | 1 | - | - | Pitch 0.85 when it stands still, 1.0 at 11 m/s, 1.35 when it rams |
| `van_doors_open` **!** | The van kneels, the hatches lift and the ramps drop: surfers are coming. | 1 | no | 1.4 s | -18 | 1 | - | - | On frame 1 of Doors_Open, the ramps hit the ground on frame 23 |
| `van_drop` | A surfer jumps off the ramp. | 5 | no | 0.5 s | -26 | 2 | 110 ms | ±8% | For each surfer that leaves |
| `van_doors_close` | The ramps and hatches slam shut. | 1 | no | 1.0 s | -20 | 1 | - | - | On frame 1 of Doors_Close |
| `van_ram` **!** | The van is about to ram you: engine up, hand to a fist, then it shoots forward. | 2 | no | 2.2 s | -15 | 1 | - | - | On frame 1 of Ram, it strikes on frame 38. The rising part is the warning to dodge |
| `van_ram_hit` **!** | The ram hits the buggy. | 2 | no | 0.8 s | -16 | 1 | 500 ms | ±5% |  |
| `van_hit` | A shot hits the van's armor. | 7 | no | 0.1 s | -26 | 3 | 90 ms | ±7% |  |
| `van_hit_weak` | A shot hits a weak spot: the engine or the open cabin. It should feel good. | 5 | no | 0.3 s | -23 | 3 | 90 ms | ±6% |  |
| `van_breakdown` **!** | The van is beaten: the ram drops, the wheels splay, everything falls off. | 1 | no | 5.2 s | -13 | 1 | - | - | On frame 1 of Breakdown, the body drops on frame 31 |

### Boss: board giant

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `tiny_entrance` **!** | Tiny plants his board, roars and shakes his fist. | 1 | no | 3.5 s | -13.5 | 1 | - | - | On frame 1 of Entrance, the board lands on frame 19. Start music_battle_5_boss on the next bar |
| `tiny_step` **!** | Tiny's flip-flops. | 6 | no | 0.8 s | -19.5 | 2 | 300 ms | ±5% | Every 0.8 s, on frames 1 and 25 of Walk. Shake the camera a little when he is closer than 25 m |
| `tiny_block` | A shot hits the NOPE board: no damage worth mentioning. | 7 | no | 0.3 s | -24 | 3 | 90 ms | ±7% |  |
| `tiny_hurt` | A shot hits his sunburn: 'ow!'. About 1 hit in 5, tiny_hit for the others. | 6 | no | 0.4 s | -20 | 1 | 500 ms | ±5% |  |
| `tiny_hit` | A shot hits Tiny himself. | 6 | no | 0.4 s | -24 | 3 | 90 ms | ±7% |  |
| `tiny_smash` **!** | The board goes overhead, then comes down up to 14 m in front of him. | 2 | no | 3.0 s | -13.5 | 1 | - | - | On frame 1 of Smash, the hit is on frame 47. The groan and the rising wind are the warning |
| `tiny_stunned_loop` **!** | Tiny sees stars: his front and back are open. | 1 | yes | 4.0 s | -24 | 1 | - | - | With Stunned. Two loops of the clip |
| `tiny_wipeout` **!** | Tiny slips, surfs his own board and belly-flops. The gull lands on him. | 1 | no | 5.3 s | -12.5 | 1 | - | - | On frame 1 of Wipeout, the belly flop is on frame 46 |

### Boss: shark rider

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `shark_rider_entrance` **!** | The ground swells, the shark breaks through and the rider waves a hat. | 1 | no | 3.8 s | -14 | 1 | - | - | He breaks through after 1.2 s. The boss layer of the music opens on the next bar. Timing to be checked with the model |
| `shark_rider_swim_loop` **!** | He swims through the sand: a hiss, a tail that beats, a creaking saddle and spurs. | 1 | yes | 4.0 s | -25 | 1 | - | - | In 3D on the shark while his fin is above the ground |
| `shark_rider_dive` **!** | He dives: a breath, and down he goes. | 3 | no | 1.8 s | -18 | 1 | 500 ms | ±4% | When he goes under, every 12 s. He is in after 0.35 s, then shark_rider_under_loop |
| `shark_rider_under_loop` **!** | He is under the ground and on his way to a tower. Follow the rumble. | 1 | yes | 3.0 s | -23 | 1 | - | - | 3 s, as long as he stays under. In 3D over the place where he is, up to 90 m. Raise pitch from 0.85 to 1.3 on the way, so it gets more urgent |
| `shark_rider_rise` **!** | He comes up next to a tower: a growl from below, then he breaks out and bites. | 3 | no | 2.6 s | -15 | 1 | 500 ms | ±3% | Start 1.0 s before he comes up: that second is the warning. Includes the crack of the tower. 2D, panned to his side, because a tower is in danger |
| `shark_rider_bite` **!** | The shark snaps at the buggy. | 4 | no | 0.8 s | -19 | 1 | 400 ms | ±5% | The teeth close after 0.25 s |
| `shark_rider_hit` | A shot hits the shark. | 7 | no | 0.3 s | -24.5 | 3 | 90 ms | ±7% |  |
| `shark_rider_hurt` | The rider holds on to their hat: 'whoa!'. About 1 hit in 6. | 5 | no | 0.4 s | -22 | 1 | 700 ms | ±6% |  |
| `shark_rider_beaten` **!** | The shark throws off the rider, spins and sticks in the sand, tail up. | 1 | no | 5.5 s | -13 | 1 | - | - | The rider lands after 1.5 s, the shark after 2.2 s. Timing to be checked with the model |

### Boss: kite captain

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `kite_captain_entrance` **!** | A sail opens in the sky, a pipe calls all hands, the captain laughs. | 1 | no | 3.8 s | -14 | 1 | - | - | The boss layer of the music opens on the next bar. Timing to be checked with the model |
| `kite_captain_fly_loop` **!** | The captain in the air: a huge sail, ropes under load. | 1 | yes | 4.0 s | -25 | 1 | - | - | In 3D on the kite, up to 90 m |
| `kite_captain_switch` **!** | He changes to another road: the pipe, and he sails over your head. | 3 | no | 2.1 s | -18 | 1 | 3000 ms | ±3% | Every 14 s, when he leaves. 2D, panned from the old road to the new one, so you know where he goes |
| `kite_captain_block` | A shot hits the sail: half the damage goes into the cloth. | 6 | no | 0.4 s | -25 | 3 | 90 ms | ±7% |  |
| `kite_captain_fall` **!** | A fan or a jump hits him: the sail folds up and he comes down. | 2 | no | 2.9 s | -16 | 1 | 2000 ms | ±3% | He hits the ground after 1.6 s. Stretch or cut the fall to fit, the crash is the part from 1.6 s. Timing to be checked with the model |
| `kite_captain_down_loop` **!** | He sits under his own sail and complains: now hit him. | 1 | yes | 7.0 s | -24 | 1 | - | - | 7 s, as long as he stays on the ground |
| `kite_captain_up` | The wind takes him up again. | 2 | no | 1.6 s | -19 | 1 | 2000 ms | ±4% | When he leaves the ground |
| `kite_captain_hit` | A shot hits the captain on the ground: full damage. | 6 | no | 0.4 s | -23.5 | 3 | 90 ms | ±7% |  |
| `kite_captain_hurt` | 'Oof', in the voice of an admiral. About 1 hit in 6. | 5 | no | 0.4 s | -21 | 1 | 700 ms | ±6% |  |
| `kite_captain_beaten` **!** | He goes down with his ship: the sail lands on him and the pipe plays its last note. | 1 | no | 5.5 s | -13 | 1 | - | - | He lands after 1.7 s, the mast after 2.6 s. Timing to be checked with the model |

### Boss: surfer king

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `king_entrance` **!** | Only a crown circles like a shark's fin. Then the wave shoots up, and he waves back at everybody. | 1 | no | 6.2 s | -12.5 | 1 | - | - | On frame 1 of Entrance, the wave shoots up on frame 57, he lands on frame 79. The boss layer of the music opens on the next bar. Turn the music down by 8 dB until then |
| `king_ride_loop` **!** | He rides the ultimate wave and hums to himself. | 1 | yes | 6.0 s | -24.5 | 1 | - | - | In 3D on the king, up to 100 m |
| `king_wave` **!** | He plunges three times, and on the third the big wave leaves. | 2 | no | 3.9 s | -14 | 1 | - | - | On frame 1 of Big_Wave, the wave leaves on frame 61. The two seconds before are the warning. Then king_wave_loop on the wave |
| `king_wave_loop` **!** | His wave rolls down the road, twelve metres a second. | 1 | yes | 3.0 s | -20 | 1 | - | - | In 3D on the wave, for about 3 s. End it with king_wave_break |
| `king_wave_break` | His wave tips over and sinks into the road. | 3 | no | 2.1 s | -18.5 | 1 | 500 ms | ±4% | On frame 1 of Break |
| `king_drop` **!** | He sends surfers off his wave with a flick of the hand, like staff. | 4 | no | 1.8 s | -20 | 1 | 800 ms | ±4% | On frame 1 of Drop, they jump on frame 22 |
| `king_attack` **!** | He swings the golden plunger while the wave surges. | 3 | no | 2.0 s | -17 | 1 | 600 ms | ±4% | On frame 1 of Attack, it hits on frame 27 |
| `king_hit` | A shot hits the king or his wave. | 7 | no | 0.3 s | -24 | 3 | 90 ms | ±7% |  |
| `king_plug` **!** | A hit on the pink plug at his back: twice the damage. It should feel wonderful. | 5 | no | 0.4 s | -21 | 2 | 130 ms | ±5% |  |
| `king_hurt` | 'How dare you!' About 1 hit in 6, always for the plug. | 6 | no | 0.5 s | -20 | 1 | 800 ms | ±5% |  |
| `king_tantrum` **!** | He loses a piece of his costume, and then his temper. | 2 | no | 2.6 s | -15 | 1 | - | - | On frame 1 of Tantrum, switch the damage step on frame 9 |
| `king_wipeout` **!** | He plunges once too often. The plug pops, he spins down his own drain, and the crown lands last. | 1 | no | 7.8 s | -13 | 1 | - | - | On frame 1 of Wipeout, the whole 7 s in one file. Stop the music at once, there is near silence from 0.9 to 1.5 s. Plug on frame 26, splash on 102, crown on 173. The last second is the shadow of the ultimate wave: its break at 7.0 s is another sound |
| `king_cheer_loop` **!** | He won. He jumps for joy, and lands four times per clip. | 1 | yes | 4.8 s | -19 | 1 | - | - | With Cheer. 4.8 s, three rounds of the clip. He lands every 0.4 s, from frame 1 |
| `king_puddle_loop` | He sits in his puddle and waves shyly. The crab in his wig waves, too. | 1 | yes | 7.2 s | -30 | 1 | - | - | With Puddle_Wave, 7.2 s, three rounds of the clip. In 3D, up to 40 m |
| `king_float_loop` **!** | He drifts past in his seahorse swim ring and pretends that was the plan. | 1 | yes | 8.0 s | -27 | 1 | - | - | With Float, 8 s, four rounds of the clip. In 3D on him |

### Boss: lord thermidor

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `thermidor_entrance` **!** | An orchestra tunes, the silver lid rises, and there he is. He puts in his monocle and rings for you. | 1 | no | 4.8 s | -14 | 1 | - | - | On frame 1 of Entrance, the lid lifts on frame 24 and lands on 54, the monocle sits on 58, he rings on 93, 97 and 101. The boss layer of the music opens on the next bar |
| `thermidor_roll_loop` **!** | He rolls along: a trolley full of silver and one wheel that squeaks. | 1 | yes | 4.8 s | -26 | 1 | - | - | In 3D on him while he drives, up to 90 m. 4.8 s, three turns of the wheels |
| `thermidor_slide` **!** | The trolley goes sideways, and so does the silver. He doesn't look at it. | 3 | no | 1.5 s | -18 | 1 | 400 ms | ±4% | When he starts to roll: a bump, a leaning deck, water or wind |
| `thermidor_clack` **!** | A warning: the big claw goes up and clacks. Twice, then it snaps. | 4 | no | 0.2 s | -21 | 2 | 120 ms | ±3% | On frames 14 and 26 of Snip. The snap comes on 40 |
| `thermidor_snip` **!** | SNAP. Ten metres in front of him nothing is in one piece. | 3 | no | 0.8 s | -15 | 1 | 200 ms | ±4% | On frame 40 of Snip |
| `thermidor_pour` **!** | A warning: he tips the gravy boat. Gluck, gluck, gluck. | 2 | no | 1.2 s | -20 | 1 | - | ±3% | On frame 1 of Butter. It lands on frame 36 |
| `thermidor_butter` **!** | Ten metres of melted butter. Now everything slides, and so does he. | 2 | no | 1.4 s | -17 | 1 | 300 ms | ±4% | On frame 36 of Butter |
| `thermidor_bell` **!** | He rings for service. Six waiters are already running. | 3 | no | 0.9 s | -20 | 2 | 80 ms | ±2% | On frames 12, 24 and 36 of Ring. Again, quieter and higher, when a waiter arrives |
| `thermidor_bump` | The trolley runs into something and stays on its wheels. | 3 | no | 0.5 s | -19 | 1 | 300 ms | ±5% |  |
| `thermidor_tip` **!** | The trolley tips over, and a tray of cutlery falls down the stairs. Now hit him. | 2 | no | 2.6 s | -14 | 1 | 500 ms | ±3% | On frame 1 of Tip, he is on his back on frame 18 |
| `thermidor_belly_loop` **!** | On his back. Ten small legs row through the air, and he explains that this is quite normal. | 1 | yes | 4.8 s | -23.5 | 1 | - | - | With Belly_Loop, 4.8 s. In 3D on him. His belly is open now |
| `thermidor_up` | He swings himself up again and straightens his bow tie. Nobody saw anything. | 2 | no | 1.4 s | -18 | 1 | - | ±3% | On frame 1 of Tip_Up |
| `thermidor_attack` **!** | He knocks on the tank with one claw. Politely at first. | 3 | no | 2.1 s | -16 | 1 | 600 ms | ±4% | On frame 1 of Attack, the hit is on frame 34. For the tank and for towers |
| `thermidor_hit` | A shot hits his shell or the trolley. He takes only half of it. | 7 | no | 0.2 s | -25 | 3 | 90 ms | ±7% |  |
| `thermidor_belly` **!** | A shot hits his pink belly: twice the damage. It should feel wonderful. | 5 | no | 0.4 s | -21.5 | 2 | 110 ms | ±6% |  |
| `thermidor_hurt` | 'I shall write to the captain!' Without words, but you can hear the letter. | 6 | no | 0.5 s | -21 | 1 | 900 ms | ±5% | Now and then while he lies on his back |
| `thermidor_beaten` **!** | The trolley leaves without him. He sails into his own platter, the lid falls: ding. It lifts again, and he has a tank of his own. | 1 | no | 7.0 s | -13 | 1 | - | - | On frame 1 of Wipeout. He lands on frame 58, the lid falls on 70 and lifts on 140 |

### Boss: big brenda

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `brenda_entrance` **!** | The longest and deepest cluck in the county. Then she stands up, and Keith tells everybody who she is. | 1 | no | 5.0 s | -14 | 1 | - | - | On frame 1 of Entrance, the head is up on frame 12, the rest of her on 76, Keith crows on 80. The boss layer of the music opens on the next bar |
| `brenda_step` **!** | A rubber boot, and her head snaps forward to catch up: bok. | 6 | no | 0.5 s | -21 | 2 | 250 ms | ±4% | Twice per round of Walk, every 0.67 s at normal speed |
| `brenda_sits` **!** | A warning: she sits down and wiggles. Something is on its way. | 2 | no | 1.4 s | -20 | 1 | - | ±3% | On frame 1 of Lay. The egg comes out on frame 46 |
| `brenda_lay` **!** | Pop! An egg as big as a door rolls into the corn, and nobody is more surprised than she is. | 3 | no | 1.1 s | -17.5 | 1 | 200 ms | ±4% | On frame 46 of Lay |
| `brenda_aims` **!** | A warning: her head goes up and one eye squints at you. Boooook? | 3 | no | 0.9 s | -20 | 1 | - | ±4% | On frame 1 of Peck. The three hits are on 32, 44 and 56 |
| `brenda_peck` **!** | The beak lands. Three times, and every time a bit farther. | 6 | no | 0.5 s | -17 | 2 | 100 ms | ±5% | On frames 32, 44 and 56 of Peck |
| `brenda_crow` **!** | A warning: Keith crows. Hold on to something. | 3 | no | 1.1 s | -20 | 1 | 500 ms | ±4% | On frame 1 of Flap. The wind starts on frame 37 |
| `brenda_flap` **!** | Two wings like barn doors. Everything small in front of her is on its way. | 2 | no | 2.3 s | -16 | 1 | - | ±3% | On frame 37 of Flap, the wind lasts until 96 |
| `brenda_stare` **!** | Bok? A straight line. She has never seen anything so beautiful. | 2 | no | 1.4 s | -18 | 1 | - | ±3% | On frame 1 of Stare_In. Then brenda_stare_loop. She takes 75% more damage now |
| `brenda_stare_loop` **!** | Everything is quiet, one long note. A drop falls from her beak, and Keith shouts at her for nothing. | 1 | yes | 6.0 s | -25 | 1 | - | - | With Stare_Loop, 6 s. In 3D on her |
| `brenda_wakes` | She shakes her head and looks around whether anybody saw that. | 2 | no | 0.9 s | -20 | 1 | - | ±4% | On frame 1 of Stare_Out |
| `brenda_lifted` **!** | The UFO comes, takes her by the feathers and lifts with all it has. | 1 | no | 2.1 s | -17 | 1 | - | ±2% | On frame 1 of Lifted. Her feet are off the ground from 20 to 60, it lets go on 64 |
| `brenda_drops` **!** | It gives up and drops her. The score card says 10. | 1 | no | 1.6 s | -14.5 | 1 | - | ±3% | On frame 64 of Lifted |
| `brenda_attack` **!** | She pecks at the tank as if there were a worm in it. | 3 | no | 1.9 s | -16 | 1 | 600 ms | ±4% | On frame 1 of Attack, the hit is on frame 32. For the tank and for towers |
| `brenda_hit` | A shot disappears in her feathers. | 7 | no | 0.3 s | -25 | 3 | 90 ms | ±7% |  |
| `brenda_behind` **!** | A shot hits her where the feathers are missing. It should feel wonderful. | 5 | no | 0.3 s | -22 | 2 | 110 ms | ±6% | From behind: 30% more damage |
| `brenda_hurt` | 'Bok bok BOGAWK!' She will remember that face. | 6 | no | 0.7 s | -20.5 | 1 | 900 ms | ±5% | About 1 hit in 6 |
| `brenda_beaten` **!** | The judge takes her rosette. A whole audience gasps, she faints in a cloud of feathers, and the last egg opens: it's Keith. | 1 | no | 7.0 s | -13 | 1 | - | - | On frame 1 of Wipeout. The rosette comes off on frame 33, she lands on 96, the egg rolls from 108 to 134 and opens on 150, Keith crows on 163 |
| `brenda_egg_wobble` | An egg in the corn wobbles. Find it before it opens. | 4 | no | 0.4 s | -25 | 2 | 250 ms | ±6% | In the last 3 s before it hatches, now and then |
| `brenda_egg_hatch` **!** | Crack! Six small surfers, and they already know where the tank is. | 3 | no | 0.8 s | -19 | 2 | 100 ms | ±4% |  |
| `brenda_egg_omelette` **!** | Splat. Breakfast is ready. | 4 | no | 1.2 s | -18.5 | 2 | 100 ms | ±5% | When the car drives over an egg |

### Boss: excess baggage

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `baggage_entrance` **!** | Bing, bong. An announcement nobody understands, and fifteen metres of luggage drop out of the ceiling. | 1 | no | 5.0 s | -14 | 1 | - | - | On frame 1 of Entrance, it lands on frame 12 and again on 20, opens an eye on 38, stands on 78, one corner on 99, the other on 107. The boss layer of the music opens on the next bar |
| `baggage_step` **!** | It walks like a wardrobe that two people are moving: one corner, then the other. | 6 | no | 0.5 s | -20.5 | 2 | 300 ms | ±4% | Twice per round of Walk, every 0.8 s at normal speed |
| `baggage_lid` **!** | A warning: two locks spring open and the lid goes up. A small suitcase climbs out. | 3 | no | 1.1 s | -19 | 1 | 300 ms | ±4% | On frame 1 of Check_In, the case flies on frame 42, or on 34 from the middle one. Also before it bursts |
| `baggage_pack` **!** | A suitcase flies to a tower, zips itself around it and clicks. That tower is luggage now. | 2 | no | 2.0 s | -16 | 2 | 300 ms | ±3% | When the case leaves. It arrives after 0.90 s, the lock clicks after 1.40 s. In 3D on the tower |
| `baggage_unpack` **!** | The case jumps open and the tower is free again. | 2 | no | 0.8 s | -18 | 2 | 200 ms | ±4% | After 15 s, or when the car bumps into it |
| `baggage_leans` **!** | A warning: it leans back, and farther back. Get out from in front of it. | 2 | no | 1.4 s | -18.5 | 1 | - | ±3% | On frame 1 of Timber. It lands on frame 44 |
| `baggage_timber` **!** | WHAM, flat on its face. Thirteen metres of road are now under it. | 2 | no | 1.8 s | -13.5 | 1 | - | ±3% | On frame 44 of Timber. The hatch in its back pops open on 48 |
| `baggage_down_loop` **!** | It lies there with its back open and its socks in the road. Ohhh. | 1 | yes | 4.5 s | -24 | 1 | - | - | With Timber_Loop, 4.5 s. In 3D on it. It takes half as much damage again |
| `baggage_up` | It gets up again, corner by corner, and shuts its back. | 2 | no | 1.4 s | -18 | 1 | - | ±3% | On frame 1 of Timber_Up |
| `baggage_attack` **!** | The big one hits the tank with both buckles. | 3 | no | 2.1 s | -15.5 | 1 | 600 ms | ±4% | On frame 1 of Attack, the hit is on frame 36. For the tank and for towers |
| `baggage_hit` | A shot hits leather. | 6 | no | 0.2 s | -25 | 3 | 90 ms | ±7% | For the big one |
| `baggage_hurt` | The big one groans. It has been through worse airports. | 5 | no | 0.7 s | -20.5 | 1 | 1000 ms | ±5% | About 1 hit in 6 |
| `baggage_burst` **!** | The big one bursts open like a curtain, and an angrier one jumps out over your head. | 1 | no | 2.5 s | -13.5 | 1 | - | ±3% | On frame 24 of Burst_1. The middle one lands on frame 49 |
| `baggage_burst_small` **!** | The middle one cracks, and the angriest of all jumps out. It is tiny. | 1 | no | 2.1 s | -14 | 1 | - | ±3% | On frame 24 of Burst_2. The small one lands on frame 49 |
| `baggage_wheels_loop` **!** | The middle one rolls. Four wheels, and each of them wants to go somewhere else. | 1 | yes | 3.2 s | -25 | 1 | - | - | In 3D on it while it drives, up to 90 m. 3.2 s, four rounds of Mid_Roll |
| `baggage_spins` **!** | A warning: the middle one spins around once. Laundry day. | 2 | no | 0.9 s | -19.5 | 1 | - | ±4% | On frame 1 of Mid_Laundry. The socks leave on frame 28 |
| `baggage_socks` **!** | Ten balls of socks in a fan. None of them match. | 2 | no | 0.7 s | -18 | 1 | 200 ms | ±4% | On frame 28 of Mid_Laundry |
| `baggage_sock_sticks` | A sock sticks to the car. It is not a clean one. | 5 | no | 0.2 s | -22 | 3 | 40 ms | ±6% | For each one that hits. Every sock makes the car a little slower for 5 s |
| `baggage_attack_middle` **!** | The middle one whips the tank with its handle. | 2 | no | 1.6 s | -17 | 1 | 500 ms | ±4% | On frame 1 of Mid_Attack, the hit is on frame 28 |
| `baggage_shell_hit` | A shot hits the hard shell, and the dent pops in and out. | 6 | no | 0.2 s | -25 | 3 | 90 ms | ±7% | For the middle one |
| `baggage_shell_hurt` | The middle one complains through its zipper. | 5 | no | 0.4 s | -21 | 1 | 900 ms | ±5% | About 1 hit in 6 |
| `baggage_run_loop` **!** | The small one runs: four tiny legs, a flapping lid and no patience. | 1 | yes | 2.8 s | -23.5 | 1 | - | - | In 3D on it, up to 90 m. 2.8 s, six rounds of Small_Run |
| `baggage_growl` **!** | A warning: it stops, shakes and growls. Grrrrr. | 2 | no | 0.6 s | -19.5 | 1 | - | ±4% | On frame 1 of Small_Bite. It bites on frame 19 |
| `baggage_bite` **!** | Snap! The tag says BITES. | 3 | no | 0.5 s | -18.5 | 1 | 200 ms | ±5% | On frame 19 of Small_Bite |
| `baggage_hang_loop` **!** | It hangs on your bumper by its teeth and has no plans to let go. Drift or jump. | 1 | yes | 2.0 s | -21 | 1 | - | - | With Small_Hang. 2.0 s, three rounds of the clip |
| `baggage_attack_small` **!** | The small one attacks the tank. The tank hasn't noticed. | 3 | no | 0.9 s | -20 | 1 | 400 ms | ±5% | On frame 1 of Small_Attack, the hit is on frame 14 |
| `baggage_yap` **!** | Yap! Yap yap! You have hit the smallest one, and now it's personal. | 7 | no | 0.2 s | -21.5 | 2 | 120 ms | ±6% | When it is hit, and when it lets go of the bumper |
| `baggage_beaten` **!** | It gives up and opens its lid one last time. An old lady looks at the tag. There you are! Awww. | 1 | no | 6.7 s | -14 | 1 | - | - | On frame 1 of Wipeout. The lid opens on frame 30, the old lady comes on 80 and waves on 105, the leash clicks on 122, and they leave from 126 |

### Boss: cuckoo klaus

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `klaus_entrance` **!** | Somewhere an alarm clock rings. Three hops, a yawn, two stamps of the boots and a yodel. He would have liked to sleep on. | 1 | no | 5.0 s | -14 | 1 | - | - | On frame 1 of Entrance, the alarm rings from frame 8 to 32, he stamps on 101 and 109. The boss layer of the music opens on the next bar |
| `klaus_tick` **!** | Tick. Louder and faster means: soon. | 4 | no | 0.1 s | -23.6 | 1 | 200 ms | ±2% | On every even second. The game makes the last ones louder. Always together with his step |
| `klaus_tock` **!** | Tock, a third lower. | 4 | no | 0.1 s | -23.4 | 1 | 200 ms | ±2% | On every odd second |
| `klaus_step` **!** | A boot lands. One step a second, never two. | 6 | no | 0.3 s | -21 | 2 | 300 ms | ±4% | 0.37 s after the tick, while he walks |
| `klaus_door` **!** | A warning: chains rattle, a spring winds up and the doors fly open. | 2 | no | 0.8 s | -18 | 1 | - | ±3% | On frame 1 of Door. The first punch comes after about 0.9 s |
| `klaus_cuckoo` **!** | Cuckoo! With a boxing glove. | 3 | no | 0.5 s | -15.5 | 2 | 200 ms | - | With every punch. The game raises the second and the third by 15% each, so don't change the pitch here |
| `klaus_punch` **!** | The glove hits something. Pow. | 4 | no | 0.4 s | -18.6 | 2 | 60 ms | ±4% | On the car and on towers |
| `klaus_door_shut` | The bird goes home, and the doors close. | 3 | no | 0.5 s | -22 | 1 | - | ±5% | On frame 1 of Door_Shut |
| `klaus_pendulum` **!** | You hit the pendulum. Dong... and somebody grabs it. The hand jumps back. | 3 | no | 0.7 s | -16 | 1 | 200 ms | - | When the car or a shot hits the pendulum |
| `klaus_backfire` **!** | Too late! The cuckoo leaves at the back, flies round the clock and comes in at the front. | 1 | no | 1.0 s | -17 | 1 | - | - | On frame 1 of Backfire. It hits his own head on frame 34 |
| `klaus_bonk` **!** | Bonk. His own bird, his own head. | 2 | no | 1.0 s | -14.5 | 1 | - | ±3% | On frame 34 of Backfire. After that he's dizzy for 4 s and takes more damage |
| `klaus_dizzy_loop` **!** | He's dizzy, and so are his hands. Now is the time. | 1 | yes | 4.0 s | -24 | 1 | - | - | With Stunned, 4 s. In 3D on him |
| `klaus_lifts_boot` **!** | A warning: you're too close, and one boot goes up. | 2 | no | 1.1 s | -19 | 1 | - | ±3% | On frame 1 of Boot. It comes down on frame 34 |
| `klaus_boot` **!** | STAMP. The snow slides off his roof. | 3 | no | 1.1 s | -14.5 | 1 | - | ±4% | On frame 34 of Boot |
| `klaus_breath` **!** | A warning: he takes a very deep breath, and all his wheels start to turn. It's almost midnight. | 1 | no | 2.0 s | -18.5 | 1 | - | - | On frame 1 of Midnight. The big strike is on frame 62 |
| `klaus_midnight` **!** | DONG! It's midnight, all towers around him have to be quiet, and ten surfers dance out of the doors. | 1 | no | 3.4 s | -13 | 1 | - | - | On frame 62 of Midnight. The doors open 0.43 s later |
| `klaus_stopped` **!** | Somebody has stopped the clock. Tick, to... | 1 | no | 1.5 s | -19 | 1 | - | - | When a tower stops him |
| `klaus_stopped_loop` **!** | Nothing ticks. He whistles a little song, and hopes that nobody winds him up again. | 1 | yes | 6.0 s | -24 | 1 | - | - | With Stopped. 6.0 s, in 3D on him |
| `klaus_attack` **!** | He hits the tank with his roof. It's the only part of him that is awake. | 3 | no | 1.9 s | -15.5 | 1 | 600 ms | ±4% | On frame 1 of Attack, the hit is on frame 32. For the tank and for towers |
| `klaus_hit` | A shot hits old wood. | 7 | no | 0.2 s | -25 | 3 | 90 ms | ±6% |  |
| `klaus_hurt` | Klaus groans. Can't this wait until morning? | 5 | no | 0.6 s | -21 | 1 | 1000 ms | ±5% | About 1 hit in 6 |
| `klaus_beaten` **!** | He strikes thirteen, his roof comes off, and he falls apart into a neat pile of boards. A white flag. Cuckoo? | 1 | no | 6.5 s | -13 | 1 | - | - | On frame 1 of Wipeout. The roof opens on frame 45, he's a pile on 96, the flag comes on 140 and the cuckoo on 172 |

### Boss: planet gouda

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `gouda_entrance` **!** | A new planet rises behind the road. It has ears. It burps. | 1 | no | 5.0 s | -14 | 1 | - | - | On frame 1 of Entrance, the eyes open on frame 67, the ears pop out on 73, the burp comes on 99. The boss layer of the music opens on the next bar |
| `gouda_feet_loop` **!** | Tiny feet, very fast, under very much mouse. | 1 | yes | 2.7 s | -25.5 | 1 | - | - | In 3D on her while she walks, up to 90 m. 2.667 s, two rounds of Walk |
| `gouda_step` **!** | She comes down softly. The rest of her follows a little later. | 5 | no | 0.8 s | -21.5 | 2 | 400 ms | ±5% | Every 1.33 s at normal speed, while she walks |
| `gouda_inhale` **!** | A warning: she takes a small breath before the big one. | 2 | no | 1.2 s | -19 | 1 | - | ±3% | On frame 1 of Inhale_In. She starts to pull after 1.2 s |
| `gouda_inhale_loop` **!** | Everything that isn't bolted down goes towards her mouth. So do you. | 1 | yes | 3.0 s | -21 | 1 | - | - | With Inhale_Loop. 3.0 s, in 3D on her |
| `gouda_swing` **!** | A bit of speed to the side, and she swings you around her like a comet. Wheee. | 2 | no | 1.0 s | -16 | 1 | 300 ms | ±4% | In 3D on the car. It's 40% faster for 2 s |
| `gouda_swallow` **!** | Gulp. She tasted you, she didn't like it, and out you go. | 2 | no | 1.1 s | -15.5 | 1 | 300 ms | ±4% | In 3D on her, when the car gets into her mouth |
| `gouda_catches` **!** | One of her own surfers got too close. He's part of the ring now. | 3 | no | 0.7 s | -20 | 2 | 150 ms | ±4% | In 3D on her. The hole in the ring is closed again |
| `gouda_full` **!** | A warning: full. One finger goes up. Wait for it... | 2 | no | 1.1 s | -19 | 1 | - | ±3% | On frame 1 of Burp. The burp comes on frame 35 |
| `gouda_burp` **!** | BUUURP. Everybody who was close isn't any more. | 2 | no | 1.9 s | -12.5 | 1 | - | ±3% | On frame 35 of Burp. The wave reaches 30 m |
| `gouda_ring` **!** | One piece of the ring breaks: a clear note. The next one is higher. | 4 | no | 0.5 s | -17 | 3 | 50 ms | - | In 3D on the piece. The game raises every further piece by 8%, so all versions have the same pitch. Don't change it here |
| `gouda_ring_back` **!** | Her ring is back: a whole row of glasses, from low to high. | 1 | no | 1.7 s | -18 | 1 | - | - | At the end of the big breath, when the ring is full again |
| `gouda_flat` **!** | A warning: she makes herself flat, flatter than you'd think. | 2 | no | 1.2 s | -18.5 | 1 | - | ±3% | On frame 1 of Flat. She leaves the ground on frame 40 |
| `gouda_bounce` **!** | Boing! Eleven tons of mouse are in the air for three and a half seconds. | 2 | no | 1.8 s | -14.5 | 1 | - | ±3% | On frame 40 of Flat |
| `gouda_land` **!** | She's back. The road is a little lower here now. | 2 | no | 1.6 s | -12.5 | 1 | - | ±3% | On frame 1 of Land. Get out of her shadow |
| `gouda_sits` **!** | She sits down, holds her belly and has regrets. Hit it! | 2 | no | 1.2 s | -18 | 1 | - | ±3% | On frame 1 of Belly_In, when most of the ring is gone |
| `gouda_hiccup` **!** | Hic! | 5 | no | 0.6 s | -20 | 1 | 250 ms | ±5% | On frames 15 and 44 of every round of Belly_Loop |
| `gouda_float_loop` **!** | No gravity. She floats, and it is the best day of her life. | 1 | yes | 4.0 s | -23 | 1 | - | - | While she floats, 4 s. In 3D on her. Her belly takes more damage then |
| `gouda_attack` **!** | She licks the tank first. Then she bites. | 3 | no | 2.0 s | -15.5 | 1 | 600 ms | ±4% | On frame 1 of Attack, she bites on frame 38. For the tank and for towers |
| `gouda_block` | The ring takes the hit for her. Break it first. | 5 | no | 0.3 s | -24 | 3 | 90 ms | ±5% | Instead of gouda_hit while the ring holds |
| `gouda_hit` | A shot hits the space suit. | 7 | no | 0.3 s | -25 | 3 | 90 ms | ±7% |  |
| `gouda_belly` | A hit on the belly while she holds it: the whole planet wobbles. | 5 | no | 0.8 s | -22 | 3 | 90 ms | ±5% | Her weak spot, 50% more damage |
| `gouda_hurt` | She squeaks. For somebody this size it's a surprisingly small squeak. | 5 | no | 0.3 s | -21 | 1 | 1000 ms | ±6% | About 1 hit in 6 |
| `gouda_beaten` **!** | One hiccup too many. She lets go of all of it, flies loops around the sky, and what lands is a very small mouse with a piece of cheese. | 1 | no | 13.1 s | -13.5 | 1 | - | - | On frame 1 of Wipeout. The hiccup is on frame 20, she leaves the ground on 64 and has flown out by 270, the empty suit lands after 9.4 s, then she nibbles until about 13 s |

### Max Volume

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `max_talks` | Max Volume believes in somebody. No words, but you feel better. | 8 | no | 1.3 s | -23 | 1 | 3500 ms | ±4% | When something changes: he is built, upgraded, or a tower near him gets better. And once when you drive past within 20 m, at most every 12 s. Otherwise he only moves his mouth |
| `max_points` | Max Volume points at a tower. YOU! And it gets a sweatband. | 5 | no | 0.8 s | -21.5 | 1 | 1500 ms | ±4% | On frame 1 of Point. max_band goes on the tower itself |
| `max_band` | A tower puts on its sweatband. Snap. | 5 | no | 0.3 s | -24 | 3 | 120 ms | ±6% | In 3D on each tower that gets the band, and when its boost goes up for a while |
| `max_flips` | Max Volume turns a sheet on his flip chart. The next one is even truer. | 4 | no | 0.4 s | -28 | 1 | 800 ms | ±6% | On frame 1 of Flip |
| `max_tape_throw` | Max Volume throws you a cassette. Motivation, volume 1. Click, clack. | 4 | no | 1.1 s | -23.5 | 1 | 1000 ms | ±5% | On frame 1 of TapeThrow, it leaves his hand at 0.5 s |
| `max_tape_lands` **!** | The cassette lands on your roof. The deck shuts, and the reels turn. | 4 | no | 1.1 s | -21 | 1 | 800 ms | ±4% | When the tape is on the car, 2D. For the box set play it once, not three times |
| `max_tape_plays` | A tower listens to your tape. It has never heard anything so true. | 4 | no | 1.0 s | -24 | 2 | 300 ms | ±5% | In 3D on the tower that gets the tape, then max_band |
| `max_podcast` | Max Volume speaks very softly, for once, very close to the microphone. | 4 | no | 1.1 s | -27 | 1 | 4000 ms | ±4% | Every 10 s from Podcast on, when he sends a tape by himself |
| `max_keynote` **!** | Maximum Volume! He leans back, breathes in, and turns himself all the way up. | 1 | no | 6.1 s | -15 | 1 | - | - | On frame 1 of Keynote, 6 s. The needle hits MAX at 1.15 s, that's when the boost starts. Turn the music down by 4 dB |
| `max_on_air` **!** | Live on Air: finger on his ear, the sign lights up, and every tower on the map hears him. | 2 | no | 1.9 s | -17 | 1 | 1000 ms | ±3% | On frame 1 of OnAir, when you drive past. Then max_tape_plays on the two closest towers only |
| `max_knocked` **!** | Max Volume is knocked out. His battery runs down in the middle of a word. You... can... d... | 1 | no | 4.0 s | -16.5 | 1 | - | - | On frame 1 of KnockedOut, 4 s |
| `max_revives` **!** | Max Volume jumps up and finishes the word. ...IT! | 1 | no | 1.0 s | -17 | 1 | - | - | On frame 1 of Revive, 1.2 s, together with tower_repair_done |
| `max_baby` | Roof tower: Max's baby is a baby monitor with a tie. It tells your weapons that they're wonderful. | 5 | no | 1.0 s | -28.5 | 1 | 6000 ms | ±5% | Now and then while it sits on the car. At level 5 play two of them 0.15 s apart, the second at pitch 1.12 |

### Speed Trap

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `speedtrap_attack` **!** | NO RUNNING! He whistles, she takes the photo, he writes the ticket, and pins them to the wall of shame. | 2 | no | 5.0 s | -17.5 | 1 | - | ±2% | On frame 1 of SpeedTrap_Attack, the whole 5 s in one file. The flash is on frame 18, that's when everybody stops: play speedtrap_caught on the closest ones |
| `speedtrap_caught` | Caught. A surfer digs in his heels, hides his board, and looks guilty. | 7 | no | 0.8 s | -26 | 3 | 90 ms | ±7% | On frame 1 of Surfer_Caught, 0 to 5 frames after the flash |
| `speedtrap_knocked` **!** | The Speed Trap is knocked out. She blinks, for the first time since 1887. | 1 | no | 2.0 s | -16 | 1 | - | - | On frame 1 of SpeedTrap_KnockedOut. Her counter drops to zero on frame 24 |

### Flume of Doom

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `flume_ride` **!** | She yanks the chain, he opens wide, and eight surfers go up his tongue, once round the tower and out of her megaphone. That was a six. | 2 | no | 5.0 s | -16.5 | 1 | - | ±2% | On frame 1 of Ride, the whole 4.8 s in one file. He sucks from 0.55 s, the first one flies out at 2.05 s, the last one at 3.17 s |
| `flume_knocked` **!** | The Flume of Doom is knocked out. Both faint, one of them politely. | 1 | no | 3.4 s | -16 | 1 | - | - | On frame 1 of KnockedOut. For everything else use the whirlpool_ and ramp_ sounds of the two, on the same clips |

### Slushie Machine

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `slushie_attack` **!** | He drinks too fast, his brain freezes, he lets go of the lever, and a whole road turns blue. | 2 | no | 5.3 s | -15.5 | 1 | - | ±2% | On frame 1 of Slushie_Attack, the whole 5.5 s in one file. The blast is from frame 36 to 100 |
| `slushie_stuck` | A surfer is stuck in blue slush up to the waist. He tastes it. Bad idea. | 7 | no | 0.7 s | -26 | 3 | 200 ms | ±7% | On Surfer_SlushCaught, and now and then during Surfer_SlushStuck |
| `slushie_road_loop` | A road full of slush. It crackles, and it's blue, you can hear that. | 1 | yes | 5.0 s | -29 | 1 | - | - | In 3D on the closest stretch while it's there, 4 s. Out over 0.5 s |
| `slushie_drinks` | The penguin drinks. One day he will learn. Not today. | 4 | no | 0.9 s | -29.5 | 1 | 5000 ms | ±6% | Now and then, with Slushie_Idle |
| `slushie_knocked` **!** | The Slushie Machine is knocked out. Out of order, staff has brain freeze. | 1 | no | 2.6 s | -16 | 1 | - | - | On frame 1 of Slushie_KnockedOut. The sign falls on frame 24 |

### Frankenfridge

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `frankenfridge_attack` **!** | Lightning strikes, both eyes open, the door flies open, and three snowmen jump out to hug people. It's alive! | 2 | no | 5.0 s | -15.5 | 1 | - | ±2% | On frame 1 of Attack, the whole 4.6 s in one file. The lightning is at 0.55 s, the snowmen jump at 1.35, 1.62 and 1.89 and land at 2.30, 2.57 and 2.84 |
| `frankenfridge_march_loop` **!** | The snowmen march down the road with their arms out. Huuug. | 1 | yes | 6.0 s | -26 | 2 | - | - | In 3D on a snowman, for the two closest. Two steps per second, like Snowman_March. The second one at pitch 1.12 |
| `frankenfridge_hug` | A snowman hugs a surfer. It is meant well, and very cold. | 7 | no | 1.6 s | -24.5 | 3 | 200 ms | ±7% | On frame 1 of Snowman_Hug, he grabs on frame 13 and lets go on frame 40 |
| `frankenfridge_melt` | A snowman is done, and melts. Boots, nose and hat stay behind. | 4 | no | 1.3 s | -26 | 2 | 300 ms | ±6% | When a snowman is finished |
| `frankenfridge_bump` | Please do not bump. They just fell asleep. | 3 | no | 1.4 s | -22.5 | 1 | 1500 ms | ±4% | On frame 1 of Bump, the door swings open at 0.30 s |
| `frankenfridge_knocked` **!** | Frankenfridge is knocked out. Now both halves are asleep. | 1 | no | 2.7 s | -16 | 1 | - | - | On frame 1 of KnockedOut. For his own two attacks use the bolt_ sounds with Zap and freezer_breath with Chill |

### Snow Globe

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `globe_attack` **!** | Gusto blows ten tourists into the globe, and for the first time ever the penguin is wide awake. It shakes. It throws. It pours. | 2 | no | 6.7 s | -16.5 | 1 | - | ±2% | On frame 1 of SnowGlobe_Attack, the whole 6.5 s in one file. Gusto blows from frame 18, the five shakes start on frame 87, they fall out from frame 145 |
| `globe_trapped` | A surfer in a snow globe of his own knocks on the glass. | 6 | no | 0.8 s | -26 | 3 | 200 ms | ±7% | With Surfer_Trapped, for a few of them. When the globe pops use globe_pops |
| `globe_pops` | The small globe pops. A bit of snow, and off he goes. | 5 | no | 0.5 s | -25 | 3 | 100 ms | ±8% | When his time in the globe is up |
| `globe_jiggle` | The penguin holds the globe like a job it hates, and gives it a little jiggle. | 3 | no | 1.1 s | -29 | 1 | 4000 ms | ±5% | On frame 60 of SnowGlobe_Idle, now and then |
| `globe_knocked` **!** | The Snow Globe is knocked out. Hat off, eyes closed. | 1 | no | 2.5 s | -16 | 1 | - | - | On frame 1 of SnowGlobe_KnockedOut |

### Car Wash

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `carwash_attack` **!** | A slap on Riptide's head, water marsch, and the big brush leaves for the road. Everybody gets the full program. | 2 | no | 5.2 s | -16.5 | 1 | - | ±2% | On frame 1 of CarWash_Attack, the whole 5 s in one file. The brush leaves on frame 24: start carwash_brush_loop on it |
| `carwash_wash` **!** | You drive through: shower, brushes, dryer, free wax, and a full boost. | 3 | no | 2.6 s | -17 | 1 | 1500 ms | ±2% | On frame 1 of CarWash_Wash. The boost fills on frame 30: the three notes are for it, so skip boost_full |
| `carwash_brush_loop` **!** | The big brush rolls down the road and takes everybody back to the beach. | 1 | yes | 5.0 s | -23 | 1 | - | - | In 3D on the brush. One turn per second, like Sweeper_Roll. Out over 0.5 s |
| `carwash_scrubbed` | A surfer rides backwards on his board, washes his hair, and sings. | 7 | no | 1.1 s | -26.5 | 3 | 250 ms | ±7% | With Surfer_Scrubbed, for a few of them |
| `carwash_knocked` **!** | The Car Wash is knocked out. The foam collapses, the moustache droops. | 1 | no | 2.5 s | -16 | 1 | - | - | On frame 1 of CarWash_KnockedOut |

### Eel of Fortune

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `eel_spin` **!** | Spin the wheel! It ticks, it slows down, it stands on TOASTER... and slips to SHOCK. | 2 | no | 6.0 s | -16.5 | 1 | - | - | On frame 1 of EelOfFortune_Spin, the whole 6 s in one file. The shock is on frame 120. For the wet surfers use link_zap |
| `eel_host` | Livewire talks to the audience. He has waited for this his whole life. | 5 | no | 1.5 s | -27 | 1 | 5000 ms | ±5% | Now and then, with EelOfFortune_Idle |
| `eel_knocked` **!** | The Eel of Fortune is knocked out. The show is cancelled. | 1 | no | 2.4 s | -16 | 1 | - | - | On frame 1 of EelOfFortune_KnockedOut, the wheel rolls to a stop |

### Bad Hair Day

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `hairday_attack` **!** | The switch slides from COOL to OOPS. Full wind, the hair stands on end, BOOM, and both of them laugh. | 2 | no | 5.0 s | -16.5 | 1 | - | ±2% | On frame 1 of BadHairDay_Attack, the whole 5 s in one file. The boom is on frame 41 |
| `hairday_cling` | Five surfers stick together and zap each other. Three times a second. | 6 | no | 0.7 s | -24.5 | 3 | 160 ms | ±6% | On frame 1 of Surfer_Cling, one for each clump |
| `hairday_knocked` **!** | Bad Hair Day is knocked out. No power, no volume. | 1 | no | 2.4 s | -16 | 1 | - | - | On frame 1 of BadHairDay_KnockedOut |

### Dunk Tank

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `dunk_attack` **!** | A ball hits the target, the seat drops, he runs on nothing, and falls. SPLASH. He stays dry. You don't. | 2 | no | 5.7 s | -16 | 1 | - | ±2% | On frame 1 of Dunk_Attack, the whole 5.5 s in one file. The ball hits on frame 20, he lands in the water on frame 52: that's when the wave leaves and everybody gets wet |
| `dunk_bag` | The handbag jumps out of the tank, dripping. | 3 | no | 1.6 s | -21.5 | 1 | 1500 ms | ±4% | On frame 1 of Dunk_Bag, it's on its way after 0.70 s. Then bag_flies |
| `dunk_wet` | A surfer lands on his backside and shakes himself like a wet dog. That was not the deal. | 6 | no | 1.4 s | -25.5 | 3 | 150 ms | ±7% | On frame 1 of Surfer_Dunked, he shakes himself from frame 25 |
| `dunk_knocked` **!** | The Dunk Tank is knocked out. The ring loses its air, and down he goes. HIM 1. | 1 | no | 3.2 s | -16 | 1 | - | - | On frame 1 of Dunk_KnockedOut, 3 s |

### Wacky Walter

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `walter_loop` **!** | Wacky Walter dances. Everything must go! Nobody can look away. | 1 | yes | 4.0 s | -26 | 1 | - | - | In 3D on the closest one, up to 80 m. 4 s like Walter_Idle: he folds up at 2.05 s and shoots up again |
| `walter_slaps` **!** | Wacky Walter winds up, takes a very deep breath, and slaps a whole crowd into the sea. | 3 | no | 4.7 s | -16 | 1 | - | ±2% | On frame 1 of Walter_Attack. The hand hits the ground on frame 44 and sweeps until 50 |
| `walter_bag` **!** | Wacky Walter throws the handbag from thirty-seven metres up. Free delivery! | 2 | no | 2.2 s | -20.5 | 1 | 1500 ms | ±3% | On frame 1 of Walter_Throw, he lets go on frame 31. Then bag_flies |
| `walter_look` | A surfer looks up. And up. And starts to dance like him. | 6 | no | 1.0 s | -26.5 | 2 | 250 ms | ±7% | On frame 1 of Surfer_Look, for a few of them |
| `walter_knocked` **!** | Wacky Walter is knocked out. Thirty-eight metres of him come down, one after the other. | 1 | no | 2.9 s | -16 | 1 | - | - | On frame 1 of Walter_KnockedOut |

### Bug Zapper

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `zapper_loop` **!** | The Bug Zapper: a violet light with a heartbeat. Ooh, pretty. | 1 | yes | 4.0 s | -27 | 1 | - | - | In 3D on the lamp, up to 80 m. 4 s like BugZapper_Idle. It should sound like something you want to go to |
| `zapper_lured` | A surfer has seen the light. Ooooh. | 7 | no | 0.9 s | -26.5 | 2 | 250 ms | ±7% | On frame 1 of Surfer_LightWalk, for a few of them |
| `zapper_attack` **!** | Big Phony can't resist. He reaches out, he touches the lamp. BZZZZT. For everybody. | 2 | no | 5.5 s | -15.5 | 1 | - | ±2% | On frame 1 of BugZapper_Attack, the whole 5.5 s in one file. He touches it on frame 33, the zap is from 36 to 78 |
| `zapper_bag` | The lid flips open, and the handbag shoots out of the lamp, glowing. | 3 | no | 1.4 s | -21.5 | 1 | 1500 ms | ±4% | On frame 1 of BugZapper_BagThrow, it's off on frame 14. Then bag_flies |
| `zapper_knocked` **!** | The Bug Zapper is knocked out. The light flickers and goes out. His second opera death today. | 1 | no | 3.0 s | -16 | 1 | - | - | On frame 1 of BugZapper_KnockedOut, the sign falls on frame 28 |

### Free Samples

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `samples_attack` **!** | Free samples! Everybody has a lick. The penguin pulls the cord without looking up, and there they hang by their tongues. | 2 | no | 7.0 s | -16.5 | 1 | - | ±2% | On frame 1 of FreeSamples_Attack, the whole 6.8 s in one file. They're frozen on frame 36, the ice lets go on frame 186 |
| `samples_lick` | A surfer has a free lick. Mmh! | 6 | no | 0.7 s | -27 | 2 | 180 ms | ±7% | With Surfer_Lick, for a few of them |
| `samples_stuck` | A surfer hangs by his tongue. Hepp! Hepp me! | 7 | no | 0.9 s | -25.5 | 3 | 250 ms | ±7% | With Surfer_LickStuck, now and then. When it comes off use samples_free |
| `samples_free` | Thwip! The tongue is back. It has a new length. | 6 | no | 0.4 s | -25 | 4 | 60 ms | ±8% | On frame 1 of Surfer_LickFree |
| `samples_bag` | The freezer door swings open, and the drawer kicks a frozen handbag out. | 3 | no | 1.6 s | -21.5 | 1 | 1500 ms | ±4% | On frame 1 of FreeSamples_BagThrow, it's off on frame 16. For FreeSamples_BagReady nothing. Then bag_flies |
| `samples_knocked` **!** | Free Samples is knocked out. The wig melts, he faints with a hand on his forehead. Sold out. | 1 | no | 3.3 s | -16 | 1 | - | - | On frame 1 of FreeSamples_KnockedOut, the sign falls on frame 28 |

### Go With the Flow

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `flow_attack` **!** | Shhh. Gurgle sighs, and a calm whirlpool opens. Nobody has ever been attacked so gently. | 2 | no | 4.5 s | -20 | 1 | - | ±3% | On frame 1 of Flow, the whole 4.4 s in one file. The whirlpool opens at 0.65 s, the bamboo knocks at 1.06, 1.51 and 1.96 s, thumbs up at 3.40 s. whirlpool_loop goes on with the water |
| `flow_caught` | A surfer sits down in his ring, closes his eyes and gives up all his plans. Aaah. | 6 | no | 1.1 s | -26 | 3 | 200 ms | ±6% | With Surfer_Drift, once when the whirlpool opens and now and then for one who only stands there and relaxes |
| `flow_knocked` **!** | Go With the Flow is knocked out. So relaxed that nothing works any more. | 1 | no | 5.0 s | -17 | 1 | - | - | On frame 1 of KnockedOut, 5.0 s |
| `flow_revives` **!** | Wide awake again! And very sorry about the noise. | 1 | no | 1.6 s | -18.5 | 1 | - | - | On frame 1 of Revive, awake at 0.30 s. Together with tower_repair_done |
| `flow_idle` | Max whispers something true into the microphone. The bamboo agrees. | 5 | no | 2.2 s | -29 | 1 | 5000 ms | ±3% | Starts 2.0 s into Idle, now and then. The bamboo knocks at 2.26 and 3.06 s of the clip |

### Good Coach, Bad Coach

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `coach_attack` **!** | LEFT! RIGHT! Both at the same time. The band stretches, the band lets go, and two heads learn something. | 3 | no | 3.4 s | -17 | 1 | - | ±3% | On frame 1 of Orders, the whole 3.2 s in one file. They shout at 0.55 s, their heads meet at 2.00 s, and the pile flies back at 2.15 s. For the crash of the crowd play surfer_bonk on the road |
| `coach_caught` | Left? Right? Which way? A surfer turns around three times and has no idea. | 7 | no | 0.7 s | -25.5 | 3 | 180 ms | ±7% | With Surfer_WhichWay or when he is hit, for a few of them |
| `coach_knocked` **!** | Good Coach, Bad Coach is knocked out. Head against head, and the kid throws in the towel. | 1 | no | 4.8 s | -16 | 1 | - | - | On frame 1 of KnockedOut, 5.0 s. Their heads meet at 1.60 s, the towel flies at 2.31 s |
| `coach_revives` **!** | AGAIN! says she. AGAIN! says he. For the first time they agree. | 1 | no | 1.5 s | -17.5 | 1 | - | - | On frame 1 of Revive, the shout at 0.34 s. Together with tower_repair_done |
| `coach_idle` | That was a six, says she. That was perfect, says he. | 5 | no | 1.9 s | -26 | 1 | 5000 ms | ±4% | Starts 2.0 s into Idle, now and then. She finishes her sentence, and he talks from 2.90 s of the clip |

### Auntie Ouch

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `ouch_talks` | 'Mind your feet, dears.' Too late, as always. | 8 | no | 1.4 s | -24 | 1 | 3500 ms | ±4% | About every 14 s while somebody is near her. In 3D, 9 m up |
| `ouch_kiss` | A kiss on the head, and off to bed. In the middle of the road. | 5 | no | 1.4 s | -23 | 2 | 600 ms | ±5% | On frame 1 of send. The kiss lands at 0.50 s, the child walks off at 0.90 s |
| `ouch_oops` | 'Oh dear!' Somebody stepped on one. She's terribly sorry, and she counts again. | 4 | no | 0.7 s | -24 | 1 | 2500 ms | ±5% | On frame 1 of oops |
| `ouch_step` | Plink, and AU! A surfer hops away on one foot. The child never even woke up. | 8 | no | 0.3 s | -22.5 | 4 | 90 ms | ±6% | In 3D on the urchin, at most every 0.12 s |
| `ouch_bell` **!** | Recess! The school bell swings, once per ring. | 3 | no | 0.7 s | -20 | 3 | 100 ms | ±2% | Three times per bell: at 0.32, 0.80 and 1.22 s, a different one each time |
| `ouch_lift` **!** | Three children climb onto your bumper and buckle up. Are we there yet? | 3 | no | 1.2 s | -19 | 1 | 800 ms | ±4% | When you drive past her, at most every 12 s |
| `ouch_sister` **!** | Big Sister sits down where they walk. She's in a mood already. | 2 | no | 1.1 s | -18 | 1 | 500 ms | ±4% | In 3D on her |
| `ouch_sister_step` **!** | Somebody stepped on Big Sister. She takes it personally. | 5 | no | 0.5 s | -19.5 | 2 | 200 ms | ±5% | For each of her steps. Every one hurts more than the last |
| `ouch_school` **!** | School's out! The doors fly open, and forty children roll through the middle of the crowd. | 1 | no | 2.4 s | -14.5 | 1 | - | - | In 3D on the crowd. The bell rings at the same time, from ouch_bell |
| `ouch_beanbag` **!** | 'Please sit down, dear.' Something soft and enormous comes up right under the strongest one. | 2 | no | 0.7 s | -18 | 1 | 500 ms | ±4% | In 3D on him. It pops after 0.45 s |
| `ouch_beanbag_pops` **!** | It was not a beanbag. | 2 | no | 1.1 s | -13.5 | 1 | 300 ms | ±4% | 0.45 s after ouch_beanbag. In 3D on it |
| `ouch_knocked` **!** | Auntie Ouch is knocked out. The chair tips over, the slippers stick up, and all her spines go limp. Everybody be good. | 1 | no | 1.6 s | -17 | 1 | - | - | On frame 1 of knocked_out. The spines go limp at 0.25 s |
| `ouch_revives` **!** | One slipper twitches, the spines pop back, and nothing has happened. | 1 | no | 1.4 s | -18.5 | 1 | - | - | On frame 1 of revive. The spines are back at 0.42 s |

### Sublet

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `sublet_talks` | 'Location, location, location.' He says it about every spot he stands on. | 8 | no | 1.3 s | -24 | 1 | 3500 ms | ±4% | About every 16 s while he's away from his square. In 3D, 9 m up |
| `sublet_rises` **!** | He stands up with his whole house: three feet first, and then the other three. | 2 | no | 1.4 s | -20 | 1 | 400 ms | ±4% | On frame 1 of rise, 1.5 s |
| `sublet_settles` | Home again. He sits down, and all the cups find their places. | 2 | no | 1.4 s | -21 | 1 | 400 ms | ±4% | On frame 1 of settle, 1.5 s |
| `sublet_step` | Six feet and a house: tick, tack, and something in the kitchen clinks. | 7 | no | 0.2 s | -26 | 2 | 90 ms | ±5% | Every 0.12 to 0.6 s while he walks, not in the camper van |
| `sublet_drive_loop` | The camper van: a tiny engine, a big house, and everything on board swings. | 1 | yes | 3.2 s | -25 | 2 | - | - | In 3D on him while he drives, up to 90 m. 3.2 s |
| `sublet_slam` **!** | The big claw comes down flat. Sold! | 5 | no | 0.5 s | -18.5 | 2 | 250 ms | ±5% | On the hit of slam, at 0.42 s |
| `sublet_sits` **!** | He sits down on them with a whole villa. Very central. | 3 | no | 0.8 s | -16.5 | 1 | 300 ms | ±4% | On the hit of sit, at 0.72 s |
| `sublet_burnt` | Housewarming: the coals hiss. | 4 | no | 0.7 s | -25 | 2 | 200 ms | ±6% | With his hits as soon as they set people on fire |
| `sublet_keys` **!** | You drove under him. Keys jingle: 'Follow me!' And then he follows you. | 3 | no | 1.1 s | -18.5 | 1 | 800 ms | ±3% | When he starts following the car |
| `sublet_runs_over` | The camper van runs somebody over. He apologizes with a brochure. | 5 | no | 0.2 s | -21 | 3 | 150 ms | ±6% | At most every 0.2 s |
| `sublet_pot` | The neighbors throw a flowerpot. It was a nice geranium. | 6 | no | 0.3 s | -21.5 | 3 | 120 ms | ±6% | When it lands |
| `sublet_hotel` **!** | Check-in at the Grand Hotel. The bell, the revolving door, thirty guests, full cheeks, and check-out through the laundry chute. | 1 | no | 4.1 s | -16 | 1 | - | - | On frame 1 of check_in. In from 0.5 s, full at 2.0 s, out at 3.5 s. sublet_chute goes with each guest |
| `sublet_chute` | A guest leaves through the laundry chute, without the towels. | 6 | no | 0.4 s | -22 | 4 | 80 ms | ±6% | In 3D on each one, at most every 0.12 s |
| `sublet_pinch` | A flatmate pinches somebody: a teapot, a boot or a bucket. Tik! | 5 | no | 0.2 s | -22.5 | 3 | 120 ms | ±7% | At 0.23 s of Flatmate_Pinch |
| `sublet_posts` **!** | Worldwide shipping. He tapes his own mouth shut and drills himself into the ground. | 1 | no | 1.5 s | -18 | 1 | - | ±3% | On frame 1 of ship. Tape at 0.30 s, the drill runs from 0.70 to 1.50 |
| `sublet_digs` **!** | Something is coming up under them. It's insured. | 1 | no | 0.5 s | -20 | 1 | - | ±3% | In 3D where he comes out, 0.5 s before he does |
| `sublet_delivered` **!** | BAM! A parcel for everybody within fourteen metres. No signature required. | 2 | no | 1.9 s | -15.5 | 1 | - | ±3% | On burst of ship. He lands 0.58 s later |
| `sublet_knocked` **!** | Sublet is knocked out. He slips inside, the house drops, and the shutter comes down: NO VACANCY. | 1 | no | 1.9 s | -16.5 | 1 | - | - | On frame 1 of knocked_out. The house lands at 0.62 s, the shutter shuts at 0.90 s |
| `sublet_revives` **!** | The shutter goes up. Under new management, and it's him again. | 1 | no | 1.7 s | -18 | 1 | - | - | On frame 1 of revive. The shutter is open at 0.40 s |

### Tank Topps

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `topps_talks` | 'Free shirt! One size fits nobody.' The echo is his favourite part. | 8 | no | 1.8 s | -23.5 | 1 | 3500 ms | ±4% | When he has something to say. In 3D on him |
| `topps_fires` | THOOMP! A rolled-up shirt leaves his snout. | 7 | no | 0.3 s | -23 | 4 | 50 ms | ±6% | When a shirt leaves the snout, 0.5 s after frame 1 of Fire. Many quickly after each other are fine |
| `topps_shirt_on` | FWAP. It's over his head, it's over his knees, and now he plays for us. | 6 | no | 0.8 s | -22 | 3 | 120 ms | ±6% | In 3D on the one who gets it |
| `topps_captain` **!** | The captain's armband. He grows ten centimetres, and the trumpets know it. | 2 | no | 1.4 s | -18 | 1 | 600 ms | ±3% | Instead of topps_shirt_on, for the first one in the team |
| `topps_hits` | Our team tackles their team. All of it is legal, he wrote the rules. | 7 | no | 0.2 s | -24 | 3 | 90 ms | ±7% | At most every 0.1 s, for all shirts together |
| `topps_goal` | GOAL! He has no idea which sport, but it counts. | 4 | no | 1.8 s | -20.5 | 1 | 1500 ms | ±4% | When the team beats somebody, at most every 4 s |
| `topps_shrinks` | The shirt shrinks to the size of a sock. Substitution! | 5 | no | 0.4 s | -22 | 3 | 120 ms | ±6% | When his time in the shirt is over |
| `topps_final_whistle` **!** | The final whistle: short, short, long. Everybody gives back their shirt. | 2 | no | 1.5 s | -19 | 1 | 1500 ms | ±2% | When the wave is over and the whole team shrinks at once |
| `topps_home_game` **!** | Home Game! Boom, boom, clap, and then everybody does the wave, whether they want to or not. | 1 | no | 3.8 s | -14.5 | 1 | - | - | On frame 1 of Wave, 3 s. The music steps back for it |
| `topps_signs` **!** | He signs a shirt as big as a sail with the golden pen. A line, a loop, a dot, and the fist goes up. | 1 | no | 2.1 s | -18 | 1 | - | ±3% | On frame 1 of Sign. He writes from 0.50 to 1.35 s, the dot is at 1.56, the fist at 1.85 |
| `topps_boss_shirt` **!** | The boss is wearing it. It says STAFF. | 2 | no | 1.6 s | -16.5 | 1 | 500 ms | ±3% | When the signed shirt lands on the boss |
| `topps_boss_swings` | The boss in the shirt swings at his own fans. | 4 | no | 0.3 s | -21.5 | 2 | 200 ms | ±5% | Every 0.5 s while he wears it, 6 s long |
| `topps_knocked` **!** | Tank Topps is knocked out. He folds his shirt first, properly, and his hits counter drops to zero. | 1 | no | 2.8 s | -17 | 1 | - | - | On frame 1 of KnockedOut. He folds from 0.75 to 1.25 s, the counter falls at 1.95 s |
| `topps_revives` **!** | He's back, he's up, and he acts as if that was the half-time show. | 1 | no | 2.0 s | -18 | 1 | - | - | On frame 1 of Revive. He is up at 0.82 s |

### Norbert

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `norbert_talks` | 'Trust me. It's left.' He explains the way to the beach to people who are standing on it. | 8 | no | 1.8 s | -23.5 | 1 | 3500 ms | ±4% | On frame 1 of Explain, about every 14 s. He talks from 0.30 to 2.45 s |
| `norbert_points` | The arrow creaks round to somewhere else, and off they go. In one line, with their luggage. | 5 | no | 0.9 s | -20.5 | 2 | 400 ms | ±5% | When he sends a group away. In 3D on them |
| `norbert_shows_you` | You drive past fast, and he shows you the way. This one is even right. | 3 | no | 0.8 s | -21 | 1 | 800 ms | ±5% | When the car makes him point |
| `norbert_sign_falls` | CLANG. An old sign lands on somebody. It said DANGER, FALLING SIGNS. | 6 | no | 0.4 s | -20.5 | 3 | 120 ms | ±6% | When a sign lands, at most every 0.15 s |
| `norbert_junction` **!** | Spaghetti Junction: all roads knot themselves, and everybody on them walks in circles. | 1 | no | 2.4 s | -15 | 1 | - | - | When it starts. In 3D on him |
| `norbert_bus` **!** | The number 9 leaves. It honks, because it's early for the first time. | 3 | no | 2.3 s | -17 | 1 | 500 ms | ±3% | On frame 1 of Hail. The bus leaves at 0.55 s |
| `norbert_stop` **!** | Request stop. Ding! They queue up nicely in the middle of the road. | 3 | no | 0.7 s | -20 | 1 | 500 ms | ±3% | In 3D where they wait |
| `norbert_bus_hits` | 'Mind the doors.' The number 9 doesn't stop for people without a ticket. | 6 | no | 0.3 s | -20.5 | 3 | 80 ms | ±6% | For each one it runs over, at most every 0.1 s |
| `norbert_rush_hour` **!** | Rush hour: six buses from six directions, all of them the number 9, and one roundabout too few. | 1 | no | 3.3 s | -13.5 | 1 | - | - | In 3D in the middle of them. They leave one after the other, 0.18 s apart |
| `norbert_knocked` **!** | Norbert is knocked out. He creaks over to the left, of course, and the last sign pops up: SORRY, WE'RE LOST. | 1 | no | 2.0 s | -17 | 1 | - | - | On frame 1 of KnockedOut. He hits the ground at 1.05 s, the sign pops up at 1.30 s |
| `norbert_nods_off` **!** | With a merry-go-round on his back he can't fall over, so Norbert nods off standing up. | 1 | no | 2.0 s | -18 | 1 | - | - | On frame 1 of KnockedOut_Big. His head drops at 0.80 s, the sign pops up at 1.20 s |
| `norbert_revives` **!** | He's upright again, and he knows exactly where he is. Left. | 1 | no | 1.9 s | -18.5 | 1 | - | - | On frame 1 of Revive and Revive_Big |

### Clamantha

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `clam_talks` | 'Sorry, we're clammed.' She sings it, so nobody minds. | 8 | no | 1.5 s | -24 | 1 | 3500 ms | ±4% | When she has something to say. In 3D on her |
| `clam_saves` | Stars drop into the shell, and white gloves count them. One, two, one for me. | 5 | no | 1.1 s | -23 | 2 | 400 ms | ±5% | On frame 1 of Collect, at most every 1.2 s. The stars drop in at 0.45 s |
| `clam_snaps` | SNAP. The shell slams shut on whoever stands too close to the counter. | 6 | no | 0.5 s | -18 | 2 | 200 ms | ±5% | When the shell shuts, 0.22 s after frame 1 of Snap |
| `clam_pays` **!** | She pays out. A deep sigh, a glove that won't let go, and a sack full of XP. | 3 | no | 1.9 s | -18 | 1 | 800 ms | ±3% | On frame 1 of PayOut. The sack leaves her hand at 0.95 s |
| `clam_dividend` **!** | The dividend! The star wheel spins, and one tower gets an upgrade for free. | 1 | no | 2.6 s | -15.5 | 1 | - | - | Once per wave, when a tower gets its free upgrade |
| `clam_rainy_day` **!** | Savings for a rainy day: she pays the repair of another tower. Drip, ka-ching, umbrella. | 2 | no | 1.5 s | -18 | 1 | - | ±3% | In 3D on the tower she repairs, once per wave |
| `clam_shark` **!** | Mr. Please, the loan shark, straightens his tie. 'Please.' | 3 | no | 1.2 s | -19 | 1 | 500 ms | ±4% | When he appears next to her |
| `clam_briefcase` **!** | The briefcase bites. CHOMP. It was in the small print. | 4 | no | 0.5 s | -20 | 2 | 200 ms | ±5% | When it bites, 0.7 s after he gets there |
| `clam_repo` | The men with the hand truck take back boards, hats and dignity. | 2 | no | 1.2 s | -20 | 1 | 400 ms | ±4% | With clam_briefcase, once she sends the men |
| `clam_takeover` **!** | Hostile takeover! A contract as big as a door lands on the strongest one, and it's already signed. | 1 | no | 1.8 s | -14.5 | 1 | - | - | When the contract lands. In 3D on him |
| `clam_knocked` **!** | Clamantha is knocked out. The shell drops, the padlock clicks, and a sign swings: CLOSED FOR LUNCH. | 1 | no | 2.1 s | -16.5 | 1 | - | - | On frame 1 of KnockedOut. Shut at 0.75 s, the padlock at 0.95 s, the sign at 1.30 s |
| `clam_revives` **!** | The padlock springs off, the shell opens, and the counter is open again. Next, please! | 1 | no | 1.9 s | -18 | 1 | - | - | On frame 1 of Revive. The padlock is gone at 0.45 s, the shell is open at 0.70 s |

### Storm tide

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `tide_ooh` **!** | Storm tide: the moon stands up. OOOOOH. Even if you look the other way, you know that something is happening. | 1 | no | 3.7 s | -15 | 1 | - | - | Second 0, right after wave 10. 2D, from the north-east. Let the gulls fly up at the same time |
| `tide_rises` **!** | Storm tide: the sea comes up six metres, because the moon wants a better seat. | 1 | no | 14.6 s | -20.5 | 1 | - | - | Seconds 0 to 14, slowly at first. 2D. At second 14 he sits down, that's at the end of this file |
| `tide_wave_loop` **!** | Storm tide: a big wave with sixteen surfers on it. They have waited all their lives, and they're terrible. | 1 | yes | 6.0 s | -21 | 2 | - | - | In 3D on the wave, for the two closest, 9 s until it lands. The second one at pitch 1.08. Then tide_wave_breaks |
| `tide_wave_breaks` **!** | Storm tide: the wave breaks, and sixteen surfers land on the grass. | 4 | no | 2.4 s | -17.5 | 2 | 400 ms | ±5% | When it reaches the shore, 3.5 s apart |
| `tide_sweep` **!** | Storm tide: you sweep a surfer off his wave. He was just getting good. | 6 | no | 0.8 s | -20.5 | 3 | 120 ms | ±7% | For each one you sweep off at 9 m/s or more |
| `tide_munch` | Storm tide: far away the moon eats popcorn. Loudly. | 4 | no | 2.4 s | -28 | 1 | 6000 ms | ±5% | During wave 11, about every 10 s, from the north-east |
| `tide_score` **!** | Storm tide: the moon holds up a card with your score. 3 to 10 points. | 8, by points | no | 1.7 s | -17.5 | 1 | - | - | Second 0 when wave 11 is beaten. Version 1 is 3 points, version 8 is 10 points. Then tide_laughs at 1.5 s |
| `tide_laughs` **!** | Storm tide: the moon laughs so hard that his popcorn flies all over the island. | 2 | no | 3.9 s | -15 | 1 | - | - | 1.5 s after tide_score. The popcorn rains from second 0.3 of it: popcorn_lands for each piece |
| `popcorn_lands` | Storm tide: a giant piece of popcorn lands. It's worth XP. | 7 | no | 0.4 s | -24 | 4 | 70 ms | ±8% | For each piece that lands. In water at pitch 0.8 |
| `tide_falls` **!** | Storm tide: the moon shuffles back, and the sea goes with him. | 1 | no | 10.7 s | -21 | 1 | - | - | Seconds 3 to 13 after wave 11 is beaten. 2D |
| `barry_puffs` | Barry the puffer fish is the island's barometer. He puffs up a little more. BREEZY, UH-OH, BATH TIME. | 3, step up | no | 1.1 s | -23 | 1 | - | - | After waves 4, 7 and 10, in 3D on him in front of the garage |
| `barry_deflates` **!** | Barry lets out all his air. Fine weather again. | 1 | no | 2.4 s | -20.5 | 1 | - | - | When the sea is down again, second 13, in 3D on him |

### The Drop

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `flood_wobbles` | The Drop: the fat drop on the giant tap wobbles. Not yet. | 3 | no | 1.3 s | -26 | 1 | 1500 ms | ±4% | In wave 8, each time the boss lands a hit. In 3D on the tap, up to 200 m |
| `flood_plip` **!** | The Drop: after 115 years it falls. Plip. And then: nothing. | 1 | no | 3.9 s | -15.5 | 1 | - | - | Second 0, when the drop lets go. It lands at 1.7 s, that's frame 1 of Drop_Crown, and the last small droplet falls back at 3.17 s. Fade all music out before, and keep everything quiet until second 3: the silence belongs to it |
| `flood_rises` **!** | The Drop: it was a very concentrated drop. The ground rumbles, and then the whole desert goes under. | 1 | no | 15.0 s | -19 | 1 | - | - | Seconds 3 to 17. 2D. The river fills in the last 3 s. regatta_wakes comes at second 15, regatta_starts at 18 |
| `regatta_wakes` **!** | The Drop: eight skeletons sit up in their boats, look left, look right, stretch, and grab their oars. | 1 | no | 3.0 s | -20 | 1 | - | - | Second 15, on frame 1 of Rower_Sit_Up, once for all eight. They take the oars at 2.9 s, right before the pistol |
| `regatta_starts` **!** | The Drop: the starting pistol. Click. ...Click. They go anyway. | 1 | no | 1.9 s | -17.5 | 1 | - | - | Second 18, when the flag says NOW! |
| `regatta_loop` **!** | The Drop: a skeleton rows by. Clack, splash, creak. He couldn't be happier. | 1 | yes | 6.0 s | -21.5 | 3 | - | - | In 3D on a boat, for the three closest, always at pitch 1.0. Five strokes of 1.2 s, exactly like Rower_Row: start it on frame 1 of the move, the blades go in on frame 3. If a crew rows at half the rate, leave it out |
| `regatta_knocks` | The Drop: a boat goes through the surfers in the river. Sorry! We have waited 115 years! | 6 | no | 0.8 s | -21.5 | 3 | 200 ms | ±7% | When a boat pushes surfers aside, once per group |
| `regatta_head` **!** | The Drop: you bump into a boat, and its rower loses his head. He catches it, puts it on the wrong way round, and turns it. | 5 | no | 2.1 s | -20.5 | 2 | 300 ms | ±5% | On frame 1 of Rower_Bonk. The head flies off on frame 5, he catches it on frame 32 and turns it from 48, the hat lands on 51 |
| `regatta_chest` **!** | The Drop: you catch up with a boat, and the rower throws you his chest. | 3 | no | 2.1 s | -18 | 1 | 400 ms | ±4% | On frame 1 of Rower_Toss, within 4 m of a boat with a chest. It leaves his hands on frame 20. Let it land in your car 0.5 s later, at 1.13 s, then the normal chest sounds |
| `regatta_jump` **!** | The Drop: you drive up a boat's wave and fly over it. Eight skulls look up. | 3 | no | 0.9 s | -21 | 1 | 800 ms | ±4% | When you take off behind a boat |
| `river_splash` | The Drop: surfers have come to a desert for water, and here it is. They splash like children. | 6 | no | 1.1 s | -25 | 2 | 350 ms | ±7% | When a group reaches the river and stops for 3 s |
| `flood_slurps` **!** | The Drop: the tap wants its water back. All of it, through a straw. | 1 | no | 11.7 s | -17 | 1 | - | - | Seconds 0 to 11 when wave 9 is beaten. The last bit goes in with a pop at 11.0 s, then flood_hiccup |
| `flood_hiccup` **!** | The Drop: the tap hiccups. Next drop: tomorrow. | 1 | no | 1.3 s | -18.5 | 1 | - | - | Second 11.5. One tiny new drop hangs there |

### Giant dam

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `dam_horn` **!** | The dam's horn: a foghorn as big as a truck. The lake is about to fall. A gull lives in it, with ear protection. | 1 | no | 6.4 s | -13 | 1 | - | - | Second 0 of a falling lake, for everybody, like a 2D sound. One big honk. It also fits the button in the F1 menu |
| `king_sip` **!** | Far away the king takes a sip of your lake. Through a straw. | 3 | no | 3.1 s | -19 | 1 | - | ±3% | Second 1 of a falling lake, and second 2.5 if he wins. In 2D from the north |
| `lake_falls` **!** | The lake falls five metres in twelve seconds. Where does it all go? He knows. | 1 | no | 12.3 s | -20 | 1 | - | - | Seconds 2 to 14 of a falling lake, fastest in the middle, like the water. Switch to the next far_wave loop over the same 12 s |
| `king_burp` **!** | And a burp, from far away. He is not even sorry. | 4, step up | no | 2.4 s | -21 | 1 | - | - | Second 14 of a falling lake, after road_open. 1 to 3 for the three falls, 4 after his last sip if he wins |
| `far_wave_1_loop` **!** | The king's wave at the horizon, 14 metres high. It breathes. | 1 | yes | 18.0 s | -37 | 1 | - | - | From the start. 2D, quieter in the building view. Cross over 12 s |
| `far_wave_2_loop` **!** | The king's wave at the horizon, 28 metres high. It breathes. | 1 | yes | 18.0 s | -35 | 1 | - | - | After the lake has fallen once. 2D, quieter in the building view. Cross over 12 s |
| `far_wave_3_loop` **!** | The king's wave at the horizon, 46 metres high. It breathes. | 1 | yes | 18.0 s | -33 | 1 | - | - | After the lake has fallen twice. 2D, quieter in the building view. Cross over 12 s |
| `far_wave_4_loop` **!** | The king's wave at the horizon, 66 metres high. It breathes. | 1 | yes | 18.0 s | -31 | 1 | - | - | After the lake has fallen three times. 2D, quieter in the building view. Cross over 12 s |
| `far_wave_5_loop` **!** | The king's wave at the horizon, 90 metres high. It breathes. | 1 | yes | 18.0 s | -28 | 1 | - | - | After the lake has fallen completely, in wave 15. 2D, quieter in the building view. Cross over 12 s |
| `far_wave_crumbles` | The king is losing: pieces of his wave's crest fall off. | 4 | no | 2.6 s | -24 | 1 | 3000 ms | ±5% | Below 66% health, every 6 to 10 s |
| `far_wave_leans` **!** | The king is almost beaten: the ultimate wave leans over the lake, and groans with each of his plunges. | 3 | no | 3.1 s | -21 | 1 | 1500 ms | ±4% | Below 33% health, on each hit of Big_Wave, that is 0.67, 1.1 and 2.0 s |
| `lake_flood_in` **!** | One plunge too many: the big wave slops over, and the lake is back. | 2 | no | 4.1 s | -15 | 1 | - | - | When the king falls below 66% and 33%. The water rises for 2.0 s and stays for 8 |
| `lake_flood_out` **!** | And it runs off again, as if nothing had happened. | 2 | no | 3.2 s | -20 | 1 | - | - | 8 s after the flood, the water runs off in 2.0 s |
| `king_rides_down` **!** | Wave 15. The music is gone, one note is left. The king tips over the edge, rides down his own wave, dives, and nothing. | 1 | no | 5.0 s | -15.5 | 1 | - | - | Second 0 of wave 15, when the battle music drops out. He dives in at 4.0 s. king_entrance starts at 5.0 s |
| `far_cheer` | The tank is lost before wave 15: far away somebody is very happy about it. | 2 | no | 3.0 s | -25 | 1 | - | - | When his wave jumps to its next height |

### The last ride

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `ultimate_wave_breaks` **!** | The ultimate wave tips over, comes closer, and breaks over everything. The loudest sound in the game. | 1 | no | 7.7 s | -10.8 | 1 | - | - | From second 2.4 of the finale, under king_wipeout. It breaks at 4.6 s, that is second 7.0, when foam fills the picture. music_ride starts 0.6 s after that |
| `ultimate_wave_swallows` **!** | If the king wins: the wave rolls over the lake, the roads and you. | 1 | no | 3.6 s | -11.7 | 1 | - | - | From second 4.7 of the losing scene, it breaks 0.8 s later. music_lose at 7.5 s |
| `king_fanfare` **!** | If the king wins: a fanfare for himself, played by surfers. Badly. | 1 | no | 2.5 s | -15 | 1 | - | - | Second 4 of the losing scene, his arms go up |
| `ride_board_loop` **!** | Your car on a golden surfboard with a red carpet, thirty metres a second. | 1 | yes | 6.0 s | -26 | 1 | - | - | From second 7.6 to 38.6, in 2D. In 0.5 s, out 0.1 s. Pitch up to 1.1 while sliding to a side |
| `plughole_loop` **!** | The Plughole swallows the lake. All of it. | 1 | yes | 8.0 s | -20 | 1 | - | - | In 3D on the Plughole, up to 160 m: seconds 9 to 24, and again from 43 to 57 behind the results |
| `ride_cheer` | All the surfers ride with you. They finally got their wave. | 5 | no | 1.6 s | -22.5 | 2 | 700 ms | ±5% | Seconds 12 to 21, from the left and right, every 1 to 2 s, with tsunami_ride in between |
| `ride_awning` | Over the roofs of the sunken town: a striped awning slaps by. | 6 | no | 0.3 s | -23 | 2 | 90 ms | ±9% | Seconds 27 to 29, one for each awning you pass, left or right |
| `tank_happy` **!** | The tank has its goggles up and cheers: glug, glug, GLUG! | 2 | no | 1.9 s | -17.5 | 1 | - | - | Second 31, as you ride past the tank |
| `ride_ring` **!** | Through one of the king's secret spare swim rings. | 6, step up | no | 1.0 s | -17.5 | 2 | 100 ms | - | On frame 1 of Ring_Collect, it pops on frame 19. One for each ring you got, 6 is the last one. The notes fit music_ride |
| `ride_ring_appears` | A swim ring pops up out of the water, with water wings, because it can't swim either. | 3 | no | 0.8 s | -23 | 1 | 300 ms | ±5% | On frame 1 of Ring_Appear |
| `ride_lift_call` | Somebody on a floating sofa would like a lift. | 6, by lift | no | 1.1 s | -22 | 1 | 500 ms | - | About 2 s before you reach them, with Lift_Wait. 1 jetty, 2 sofa with the cat, 3 bathtub, 4 fridge with the fish that has a cold, 5 washing machine with the goldfish, 6 roof with the duck |
| `ride_lift_jump` **!** | A hitchhiker jumps onto your board. The thumb is made of foam. | 6, by lift | no | 1.6 s | -18 | 1 | 200 ms | - | On frame 1 of Lift_Jump, he leaves the float on frame 9 and lands on frame 24. 1 jetty, 2 sofa with the cat, 3 bathtub, 4 fridge with the fish that has a cold, 5 washing machine with the goldfish, 6 roof with the duck |
| `dam_cracks` **!** | Cracks run along the wall, water shoots out, and a sticking plaster from 1974 lets go. | 1 | no | 3.8 s | -15 | 1 | - | - | Second 35.0 of the finale, on frame 1 of DamLeak_Run. The first jet is on frame 14, the plaster rips off on frame 82. It ends where dam_bursts starts |
| `dam_bursts` **!** | Behind you the dam bursts. The guard comes out with his bed and doesn't wake up. | 1 | no | 5.2 s | -12 | 1 | - | - | Second 38.6 of the finale, on frame 1 of DamBurst_Break. Cut it off within 0.03 s with camera_click at second 39.6: the picture is frozen, so is the sound. Only let it run if the picture does |
| `dam_pours_loop` **!** | The lake runs over what used to be a dam. | 1 | yes | 6.0 s | -21 | 1 | - | - | With DamBurst_Pour, only if the picture isn't frozen, for example from the F1 menu. In 3D on the dam |
| `guard_snore` | The guard of the dam. He is asleep, the sign says so. | 3 | no | 1.6 s | -24 | 1 | 1500 ms | ±4% | In 3D on his hut during the whole round, every 4 s while a car is within 25 m. And once at second 39.0, while the music holds its breath |
| `camera_click` **!** | A camera from the king's youth takes the postcard. | 1 | no | 0.5 s | -20 | 1 | - | - | Second 39.6 of the finale, the last chord of music_ride comes 0.01 s later. Also second 9 of the losing scene |

### Road items

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `board_out` | The springboard folds out of the side of the car. | 3 | no | 0.3 s | -27 | 1 | 150 ms | ±5% | On frame 1 of Board_Out, 0.25 s |
| `board_bends_loop` | The springboard is bent all the way back and trembles. Let go! | 1 | yes | 3.2 s | -28 | 1 | - | - | While you hold the button. Pitch 0.8 for a short throw to 1.2 for the longest one |
| `board_fling` **!** | The springboard lets go: BOING. | 5 | no | 1.3 s | -20.5 | 1 | 200 ms | ±5% | On frame 1 of Board_Fling, the item leaves on frame 4 |
| `board_flick` | A quick tap: the springboard flicks something out behind the car. | 4 | no | 0.5 s | -24 | 1 | 150 ms | ±6% | On frame 1 of Board_Flick |
| `board_away` | The springboard folds away again. | 3 | no | 0.5 s | -29 | 1 | 150 ms | ±5% | On frame 1 of Board_Away, 0.5 s |
| `grandpa_sleeps_loop` **!** | Grandpa's Nap: he snores. In the air, too. | 1 | yes | 6.4 s | -24 | 1 | - | - | From the moment he leaves the board until he wakes up, with Grandpa_Sleep, 3.2 s. If nobody is near he just goes on |
| `grandpa_lands` **!** | Grandpa's Nap: he lands in the crowd, chair, parasol and all, and sleeps through it. | 3 | no | 1.1 s | -21 | 1 | 400 ms | ±4% | On frame 11 of Grandpa_Drop, that is when he hits the ground |
| `grandpa_wakes` **!** | Grandpa's Nap: hm? WHAT? | 3 | no | 0.7 s | -22 | 1 | 400 ms | ±4% | On frame 1 of Grandpa_Wake, 0.8 s |
| `grandpa_shouts` **!** | Grandpa's Nap: he takes a very deep breath. QUIET!! | 3 | no | 2.6 s | -14 | 1 | 1000 ms | ±2% | On frame 1 of Grandpa_Shout, the shout starts on frame 21 and throws everybody back. Turn the music down by 6 dB for 1 s |
| `grandpa_folds` | Grandpa's Nap: he folds his chair and catches his finger, as always. | 3 | no | 1.3 s | -24 | 1 | 800 ms | ±4% | On frame 1 of Grandpa_Fold, 1.3 s |
| `grandpa_stomps_loop` **!** | Grandpa's Nap: he stomps off with everything under his arm. In his day... | 1 | yes | 6.4 s | -25 | 1 | - | - | With Grandpa_Stomp, two steps per 0.8 s. Fade out over 1 s as he leaves |
| `goat_waits_loop` | The angry goat: he sits on the springboard, chews on a beach towel, and doesn't suspect a thing. | 1 | yes | 3.2 s | -29.5 | 1 | - | - | While you aim, with Goat_Hold, on top of board_bends_loop |
| `goat_flies` **!** | The angry goat: now he suspects something. | 3 | no | 1.5 s | -23.5 | 1 | 500 ms | ±4% | From frame 4 of Board_Fling until he lands |
| `goat_lands` **!** | The angry goat lands on four feet, shakes himself, and is furious. | 3 | no | 1.0 s | -20.5 | 1 | 500 ms | ±4% | On frame 4 of Goat_Land, when all four feet touch the ground |
| `goat_run_loop` **!** | The angry goat gallops. Somebody is going to be sorry. | 1 | yes | 3.2 s | -25.5 | 1 | - | - | In 3D on him, with Goat_Run, 0.533 s per jump at 14 m/s |
| `goat_butts` **!** | The angry goat: BONK, and back where you came from. | 9 | no | 1.1 s | -21 | 2 | 200 ms | ±7% | On frame 1 of Goat_Butt, he hits on frame 6 |
| `goat_mad` | The angry goat: nobody there? He scrapes the ground and looks around. | 4 | no | 1.3 s | -24 | 1 | 1500 ms | ±5% | With Goat_Mad, now and then |
| `goat_leaves` | The angry goat: one last look at everybody. He spits out a thread and trots off. | 2 | no | 1.6 s | -23 | 1 | 1500 ms | ±4% | On frame 1 of Goat_Leave, 1.5 s, then he pops away |

### Things to find

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `duck_quack_loop` **!** | The Golden Duck: she quacks as long as she sits on your roof. She never stops. | 1 | yes | 12.0 s | -25 | 1 | - | - | 12 s. A whole speech with pauses for breath, so it is bearable on the way to the pond. 2D |
| `duck_offended` | The Golden Duck: you hit a bump. The crown hops, and she is insulted. | 6 | no | 0.9 s | -20 | 1 | 1200 ms | ±4% | On frame 1 of Offended. The quacking stops for it |
| `duck_beam` | The Golden Duck: she sees her pond. | 2 | no | 1.5 s | -20 | 1 | 3000 ms | ±3% | From about 60 m, with Beam, once |
| `duck_leap` **!** | The Golden Duck: she leaps into her pond, the fountains greet her. Loot! | 1 | no | 4.5 s | -15 | 1 | - | - | On frame 1 of Leap, she lands after 1.0 s. Turn the music down by 6 dB for 3 s |
| `wheel_invite` | Wheel of Misfortune: 'Step right up!' | 5 | no | 1.4 s | -22 | 1 | 3500 ms | ±4% | With Invite, when a car is within 40 m, about every 5 s |
| `wheel_tick` | Wheel of Misfortune: the finger rattles over a peg. | 5 | no | 0.1 s | -27 | 2 | 18 ms | ±3% | Once for each of the 12 pegs that passes. The game turns the wheel, so the rattle always fits. Pitch 0.85 for the last three |
| `wheel_music_loop` **!** | Wheel of Misfortune: a barrel organ with bad intentions, while it spins. | 1 | yes | 6.0 s | -25 | 1 | - | - | 6 s, four bars of the battle music. Fade out 0.3 s when the wheel stops |
| `wheel_cheat` **!** | Wheel of Misfortune: he looks at the sky and whistles. His glove shoves the wheel. | 1 | no | 2.6 s | -18.5 | 1 | - | - | On frame 1 of Cheat, the shove is from 1.12 to 1.55 s. The spin music has stopped before it |
| `wheel_curse` **!** | Wheel of Misfortune: a curse. He laughs, and his hat hops. | 2 | no | 1.8 s | -17 | 1 | - | - | On frame 1 of Curse. For the effect itself, two waves long |
| `wheel_blessing` **!** | Wheel of Misfortune: a blessing. He hates it when you win. | 2 | no | 2.1 s | -17.5 | 1 | - | - | On frame 1 of Blessing |
| `castle_start` **!** | King of the Sandcastle: you are on top. 30 seconds, and everybody comes. | 1 | no | 2.2 s | -17 | 1 | - | - | When the car reaches the top |
| `castle_flag` | King of the Sandcastle: another flag is up. A quarter of the time is done. | 4, step up | no | 1.0 s | -20 | 1 | 500 ms | - | Every 7.5 s. 4 is the last one, right before castle_win |
| `castle_squash` | King of the Sandcastle: a tower is flattened, and pops up again. | 5 | no | 1.2 s | -24 | 2 | 150 ms | ±7% | On frame 1 of Squash, up again from 0.5 s. Small towers: pitch 1.3 |
| `castle_lost` | King of the Sandcastle: pushed off. The flags slide down. | 2 | no | 1.1 s | -19 | 1 | 800 ms | ±3% |  |
| `castle_win` **!** | King of the Sandcastle: long live the king. A free upgrade. | 1 | no | 3.5 s | -15 | 1 | - | - | With Win on the crown. Turn the music down by 6 dB for 3 s |
| `leap_hoop` **!** | Leap of Shame: through a hoop. | 5, step up | no | 0.9 s | -18.5 | 1 | 100 ms | - | One for each hoop in a row, 5 is the last one. With Hit |
| `leap_touch` | Leap of Shame: you touched the ring. Two gulls strain and complain. | 4 | no | 0.7 s | -22 | 1 | 300 ms | ±6% | With Strain on both gulls |
| `leap_laugh` **!** | Leap of Shame: you missed. Every single seagull laughs at you. | 3 | no | 3.0 s | -17 | 1 | 1500 ms | ±3% | With Laugh on all gulls and the jury |
| `leap_score` | Leap of Shame: the jury holds up its cards. 1, minus 7, and LOL. | 1 | no | 2.2 s | -19 | 1 | - | - | On frame 1 of Score, cards at 0.18, 0.40 and 0.62 s |
| `leap_win` **!** | Leap of Shame: all five. The gulls cheer, and don't quite know how. | 1 | no | 3.5 s | -15 | 1 | - | - | After the fifth hoop, with Cheer. Turn the music down by 6 dB for 3 s |
| `gnorman_too_small` **!** | Gnorman catches a boss, measures him and throws him back. Too small. | 1 | no | 13.7 s | -16 | 1 | - | - | On second 0 of TooSmall, the whole 12.4 s in one file. The silences belong to it. Fade the music out from 5.0 to 5.6 s and in again at 12.0 s, and keep everything else quiet from 5.6 to 10.2 s |
| `cart_wheel` **!** | The shopping cart: you found one of its four wheels. | 4, step up | no | 1.4 s | -18 | 1 | 500 ms | - | 1 for the first wheel, 4 for the last. After 4 play unlock_new |

### Water cannon

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `cannon_shot` | The tower fires. All tiers of Flood, and Pressure before tier 3. | 8 | no | 0.6 s | -24 | 4 | 60 ms | ±7% | Twin barrels: play two versions 90 ms apart. Monster waves: pitch 0.85 |
| `cannon_splash` | The shot lands on the road. | 8 | no | 0.8 s | -25 | 4 | 60 ms | ±9% |  |
| `cannon_wave` | A rolling wave runs down the road (Flood tiers 4 and 5). | 5 | no | 1.8 s | -22 | 3 | 150 ms | ±7% | Tier 5: pitch 0.85 |
| `cannon_jet` | One cutting shot through a line (Pressure tiers 3 to 5). | 6 | no | 0.6 s | -23 | 3 | 80 ms | ±6% |  |
| `cannon_beam_start` | The Boss Melter's beam opens. Start the loop with it, 0.15 s fade in. | 1 | no | 0.7 s | -21 | 2 | - | - |  |
| `cannon_beam_loop` | The beam while it hits. | 1 | yes | 4.0 s | -27 | 2 | - | - | It hits harder over time: raise pitch from 1.0 to 1.25 |
| `cannon_beam_end` | The beam stops. Fade the loop out over 0.1 s. | 1 | no | 0.9 s | -26 | 2 | - | - |  |
| `cannon_flood` **!** | The Tsunami Machine floods the whole road, every 16 s. | 2 | no | 6.0 s | -16 | 1 | - | - | Turn the music down by 4 dB for 3 s |

### Freezer

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `freezer_breath` | The penguin breathes out cold air: its normal attack. | 6 | no | 0.8 s | -25.5 | 3 | 80 ms | ±7% |  |
| `freezer_freeze` | A surfer or group freezes solid. | 6 | no | 0.6 s | -25 | 3 | 90 ms | ±9% |  |
| `freezer_shatter` | Frozen surfers break free or burst into ice. | 6 | no | 0.7 s | -23 | 3 | 80 ms | ±9% |  |
| `freezer_snowball_throw` | The penguin throws its giant snowball (Blizzard tier 3). | 3 | no | 0.7 s | -23 | 2 | 150 ms | ±7% |  |
| `freezer_snowball_loop` | The snowball rolls down the road. | 1 | yes | 4.0 s | -26 | 2 | - | - |  |
| `freezer_snowball_hit` | The snowball bursts. | 4 | no | 0.7 s | -21 | 2 | 120 ms | ±8% |  |
| `freezer_ice_age` **!** | Ice Age: the whole map freezes (Blizzard tier 6). | 1 | no | 3.1 s | -16 | 1 | - | - | Turn the music down by 4 dB for 3 s |

### Giant fan

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `fan_gust` | Gusto blows: his normal shot. | 6 | no | 1.0 s | -23 | 2 | 120 ms | ±6% | Every 2 s. From Hurricane 2: pitch 0.85 |
| `fan_blades_loop` | The blades turn. For the closest fan only. | 1 | yes | 3.0 s | -37 | 1 | - | - | Hurricane 6: pitch 0.75 |
| `fan_lift` | Small surfers are lifted, then dropped (Hurricane 3 to 5). | 4 | no | 1.6 s | -24 | 2 | 200 ms | ±6% | They hit the ground after 1.2 s |
| `fan_tornado_start` | A tornado leaves the top of his head (Hurricane 4 and up). | 2 | no | 1.3 s | -22 | 2 | 200 ms | ±5% | Every 9 s |
| `fan_tornado_loop` | Gusto's tornadoes chase the crowd. Deeper and wider than the one from the buggy. | 1 | yes | 4.0 s | -27 | 2 | - | - | In 3D on the tornado, for 10 s. Fade in 0.3 s, fade out 0.6 s |
| `fan_category6` **!** | Category 6: a whole road of surfers flies into the sea. | 1 | no | 6.6 s | -14 | 1 | - | - | Every 18 s. Turn the music down by 4 dB for 4 s |
| `fan_boost` | Tailwind 1: driving past fills your boost. | 3 | no | 0.8 s | -21 | 1 | 500 ms | ±3% |  |
| `fan_jump` | Tailwind 2: the springs throw you much higher. | 3 | no | 0.9 s | -20 | 1 | 300 ms | ±4% |  |
| `fan_pull` | Tailwind 3: the big horn sucks a flyer out of the sky. | 4 | no | 1.4 s | -23 | 2 | 200 ms | ±6% | Ends with the kite in the horn, after 0.95 s |
| `fan_launch` **!** | Tailwind 4: the wind tunnel shoots the buggy across the map. | 2 | no | 2.4 s | -15.5 | 1 | 1000 ms | ±3% | The shot comes after 0.5 s |
| `fan_circus_start` **!** | Tailwind 6: Flying Circus, the buggy takes off. | 1 | no | 2.3 s | -16 | 1 | - | - | Then fan_circus_loop for 9 s |
| `fan_circus_loop` **!** | The carousel organ plays while you fly. | 1 | yes | 6.0 s | -25 | 1 | - | - | 6 s, four bars of the battle music. Start it on a bar if you can. Turn the music down by 3 dB |

### Lightning tower

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `bolt_zap` | Livewire's normal shot. | 8 | no | 0.3 s | -24 | 3 | 80 ms | ±6% | Every 1.4 to 2 s |
| `bolt_jump` | The spark hops on to the next surfer. | 6 | no | 0.1 s | -30 | 3 | 55 ms | ±5% | 70 ms after the zap, one per hop. Each hop 6% higher |
| `bolt_wet` | Storm 3: a wet surfer shocks everyone nearby. | 4 | no | 0.4 s | -25 | 2 | 110 ms | ±6% |  |
| `bolt_big` **!** | Overcharge 3 and up: one huge bolt from the horns. | 5 | no | 0.8 s | -19 | 2 | 200 ms | ±5% | Overcharge 5 and 6: pitch 0.9 |
| `bolt_stun` | Overcharge 2: the surfers it hits see stars. | 4 | no | 0.8 s | -28 | 2 | 180 ms | ±5% |  |
| `bolt_idle_loop` | The coil hums and Livewire's teeth chatter. For the closest one only. | 1 | yes | 3.0 s | -38 | 1 | - | - |  |
| `bolt_cloud_loop` | Storm 4 and up: rain falls from the clouds. One loop for all clouds. | 1 | yes | 6.0 s | -34 | 1 | - | - |  |
| `bolt_cloud` | Storm 4 and up: a cloud strikes the road. | 6 | no | 0.4 s | -25 | 2 | 150 ms | ±7% | Every 1.2 s per cloud |
| `bolt_big_bang` **!** | Big Bang: one strike hits every surfer on the map. | 1 | no | 5.8 s | -13.5 | 1 | - | - | Every 22 s, the strike comes after 1.1 s. Turn the music down by 6 dB for 3 s |
| `bolt_charge_car` | Overcharge 5: the boom plugs in and your weapons fire faster. | 2 | no | 1.1 s | -19 | 1 | 1000 ms | ±3% |  |
| `bolt_battery_loop` | Overcharge 6: the Mega Battery fills up all wave long. | 1 | yes | 4.0 s | -36 | 1 | - | - | Raise pitch from 0.7 when empty to 1.4 when full |
| `bolt_battery_fire` **!** | The Mega Battery lets everything out at once. | 1 | no | 4.2 s | -14 | 1 | - | - | Turn the music down by 6 dB for 2.5 s |

### Decoy

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `decoy_wave` | Big Phony calls his fans: 'yoo-hoo, over here!' | 6 | no | 1.3 s | -24 | 1 | 4000 ms | ±4% | With Wave, when surfers come into reach |
| `decoy_throw` | Big Phony throws a tomato back. | 5 | no | 1.1 s | -26 | 2 | 200 ms | ±6% | On second 0 of Throw, it leaves his hand at 0.62 s |
| `decoy_tomato` | A tomato lands: splat. | 7 | no | 0.4 s | -25.5 | 3 | 90 ms | ±9% |  |
| `decoy_sweat` | Somebody pokes him: nervous giggles and wobbling plywood. | 5 | no | 0.7 s | -25 | 1 | 900 ms | ±6% | With Sweat, about every second poke |
| `decoy_punch` | Stuntman 1: both boxing gloves, left and right. | 5 | no | 0.8 s | -23 | 2 | 200 ms | ±5% | On second 0 of Punch, hits at 0.16 and 0.34 s |
| `decoy_topple` **!** | Stuntman 3: he topples onto the crowd and bounces back up. | 4 | no | 3.5 s | -18.5 | 1 | 800 ms | ±4% | On second 0 of Topple, he hits the ground at 0.72 s and comes up from 1.95 s |
| `decoy_flash` | Superstar 3: the paparazzi. Flashes pop on all sides. | 5 | no | 0.8 s | -24 | 1 | 500 ms | ±4% | Every 3 s |
| `decoy_premiere` **!** | Superstar 6: World Premiere. Lights, trumpets, and a whole road walks off to see it. | 1 | no | 6.0 s | -14.5 | 1 | - | - | Every 20 s, the show lasts 7 s. Turn the music down by 5 dB for 5 s |
| `decoy_rocket` **!** | Stuntman 6: the fuse burns, he regrets it, he flies. | 1 | no | 3.6 s | -14.5 | 1 | - | - | On second 0 of BlastLaunch, ignites at 0.45 s, leaves the pad at 1.35 s |
| `decoy_rocket_land` **!** | Stuntman 6: he lands on the X, on the biggest crowd on the map. | 2 | no | 3.2 s | -13.5 | 1 | - | - | On second 0 of BlastLand, up again from 1.23 s. The fall before it: mortar_fall at pitch 0.7 |
| `decoy_fireworks` | Stuntman 5: the rockets in his shorts go off. | 4 | no | 1.0 s | -22 | 2 | 300 ms | ±6% | On every landing |
| `decoy_death` **!** | Big Phony is knocked out. He dies like in an opera, and checks if you are watching. | 1 | no | 6.7 s | -14.5 | 1 | - | - | Instead of tower_knocked, 2D. On second 0 of KnockedOut, he falls at 4.65 s. Turn the music down by 6 dB for 5 s |
| `decoy_bag_take` | Big Phony has something behind his back. Tadaa: a handbag that isn't his. | 4 | no | 0.9 s | -25 | 1 | 2000 ms | ±4% | On frame 1 of PurseTake or BagTake |
| `decoy_bag_throw` | Big Phony swings the bag by its handles, once, twice, and lets go. | 3 | no | 1.9 s | -23.5 | 1 | 1500 ms | ±4% | On frame 1 of BagThrow, the bag is off after 1.40 s. For the purse use decoy_purse_throw |
| `decoy_purse_throw` | Big Phony throws the purse, like one of his tomatoes. | 3 | no | 1.1 s | -25 | 1 | 1500 ms | ±5% | On frame 1 of PurseThrow, it is off after 0.63 s |
| `decoy_bag_punch` | Big Phony tosses the bag up with one boxing glove and punches it away with the other. | 3 | no | 1.6 s | -22.5 | 1 | 1500 ms | ±4% | On frame 1 of BagPunch, the hit is at 1.07 s |
| `decoy_bag_shop` | The souvenir shop fires a handbag. Ka-ching. | 2 | no | 1.5 s | -22.5 | 1 | 1500 ms | ±4% | On frame 1 of BagShop, the bag shoots out at 0.80 s |
| `bag_flies` | Nana's Handbag turns somersaults in the air, and everybody looks up. | 3 | no | 1.6 s | -27 | 2 | 300 ms | ±5% | From the moment he lets go, 1.6 s long. If the bag flies longer, stretch the pitch |
| `bag_lands` **!** | Nana's Handbag lands. Silence. Then everybody wants it. | 3, by bag | no | 1.0 s | -21.5 | 2 | 300 ms | - | On frame 1 of the bag's Land clip. 1 the big handbag, 2 the smaller one, 3 the purse |
| `bag_fight_loop` **!** | They fight over Nana's Handbag. Mine! No, mine! | 1 | yes | 6.4 s | -26 | 2 | - | - | In 3D on the bag, while it plays its Tug clip. The more surfers, the louder: 8 people 0.7, 15 people 1.0 |
| `bag_strains_loop` **!** | Nana's Handbag is about to burst. | 1 | yes | 3.2 s | -26 | 2 | - | - | Instead of bag_fight_loop when little of this bag's health is left, with its Strain clip |
| `bag_bursts` **!** | Nana's Handbag bursts. Inside is another one. | 3, by bag | no | 1.6 s | -19.5 | 2 | 300 ms | - | On frame 1 of the bag's Burst clip, it goes off on frame 9. 1 the big handbag, 2 the smaller one, 3 the purse |
| `bag_pops_out` | A smaller bag jumps out of the bag. | 2, by bag | no | 0.7 s | -24 | 1 | 300 ms | - | On frame 1 of PopOut, which starts on frame 9 of the burst before. 1 the smaller handbag, 2 the purse |
| `bag_teeth_out` **!** | In the very last purse are only Nana's false teeth. Clack. | 2 | no | 1.0 s | -22.5 | 1 | 500 ms | ±4% | On frame 1 of Teeth_PopOut |
| `bag_teeth_loop` **!** | Nana's false teeth run after them in little trainers, and snap. | 1 | yes | 3.2 s | -27 | 1 | - | - | With Teeth_Chatter, 0.4 s per round. Also for the World Premiere, when the teeth chase the crowd |
| `bag_teeth_gone` | One last bite, one last jump, and the teeth are gone. | 2 | no | 0.8 s | -25 | 1 | 500 ms | ±4% | On frame 1 of Teeth_Gone |

### Ramp tower

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `ramp_coach` | Kicker shouts through her megaphone: 'Faster! Again! That was a six!' | 7 | no | 0.7 s | -23 | 1 | 4000 ms | ±4% | When you drive towards the ramp, about every 8 s |
| `ramp_shoot` | The kid in the pouch shoots a coconut. | 7 | no | 0.8 s | -26 | 2 | 100 ms | ±6% | On second 0 of shoot, it leaves at 0.10 s. Kickboxer 2 and up: pitch 0.8 |
| `ramp_coconut` | The coconut hits. | 6 | no | 0.2 s | -26 | 3 | 90 ms | ±8% |  |
| `ramp_launch` **!** | Your car flies off the ramp. | 5 | no | 0.9 s | -19 | 1 | 400 ms | ±4% | When the wheels leave the ramp. Stunt show 1 and up: pitch 0.92 |
| `ramp_score` | Stunt show 2: a flip counts. The judges hold up their cards. | 4, by score | no | 1.6 s | -20.5 | 1 | 600 ms | - | 1 one flip, 2 two, 3 three, 4 more. On second 0 of score, the card shows at 0.22 s |
| `ramp_cover_eyes` | Kicker can't look: that landing was a disgrace. One careful peek. | 4 | no | 1.8 s | -23 | 1 | 1500 ms | ±4% | After a bad landing. On second 0 of cover_eyes, she peeks at 1.55 s |
| `ramp_ooh` | Stunt show 4: the grandstand on her back goes 'Ooooh!' | 3 | no | 1.6 s | -21 | 1 | 1500 ms | ±4% | While you fly over surfers |
| `ramp_hoop` **!** | Stunt show 3: through the ring of fire. | 4 | no | 0.9 s | -20 | 1 | 300 ms | ±5% |  |
| `ramp_fire_land` **!** | Stunt show 3: a landing with a fiery blast. | 4 | no | 1.6 s | -18 | 1 | 300 ms | ±4% | After the car's own landing. Perfect Ten: louder by 1 dB for every flip, up to 5 |
| `ramp_team` | Stunt show 5: three little stunt buggies jump along. | 3 | no | 1.6 s | -21 | 1 | 800 ms | ±5% |  |
| `ramp_perfect` **!** | Stunt show 6: a Perfect Ten. She has never said that before. | 1 | no | 4.0 s | -14.5 | 1 | - | - | After a landing through all three hoops, or with 3 flips. Turn the music down by 6 dB for 3 s |
| `ramp_kick` | Kickboxer 3: a surfer is kicked into everybody behind him. Strike. | 6 | no | 1.4 s | -21 | 2 | 250 ms | ±5% | On second 0 of kick, hits at 0.34 s |
| `ramp_one_two` | Kickboxer 4: one, two. | 4 | no | 1.6 s | -20.5 | 1 | 400 ms | ±5% | On second 0 of one_two, hits at 0.34 and 0.60 s. Then coach and team are proud |
| `ramp_golden` **!** | Kickboxer 6: the Golden Boot. The strongest one flies down the whole road. | 2 | no | 3.0 s | -15.5 | 1 | - | - | Every 12 s, hits at 0.55 s. Turn the music down by 3 dB for 1.5 s |
| `ramp_knocked` **!** | Kicker is knocked out: the megaphone dies first. | 1 | no | 2.8 s | -15.5 | 1 | - | - | Instead of tower_knocked, 2D. On second 0 of knocked_out |

### Whirlpool

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `whirlpool_flush` | Gurgle pulls his own chain, and a whirlpool opens on the road. | 5 | no | 2.2 s | -21 | 2 | 400 ms | ±4% | On second 0 of Flush, the pool opens at 0.45 s |
| `whirlpool_loop` | His whirlpool turns and pulls. One loop per pool. | 1 | yes | 4.0 s | -27 | 2 | - | - | In 3D on the pool, 3 s. The bigger the pool, the lower: pitch 1.0 at 5 m, 0.7 at 18 m. Stirred by your drifting: up to 1.35 |
| `whirlpool_close` | The whirlpool runs dry. | 4 | no | 1.0 s | -25 | 2 | 300 ms | ±5% | On second 0 of WhirlClose |
| `whirlpool_dab` | Gurgle dabs his mouth: 'mm-hm'. After every flush. | 5 | no | 1.2 s | -27 | 1 | 2500 ms | ±4% | On second 0 of Dab |
| `whirlpool_swallow` | Plughole 3: a surfer goes down in the finest way. | 5 | no | 1.2 s | -23 | 2 | 300 ms | ±6% | On second 0 of Swallow, gone at 0.6 s |
| `whirlpool_burp` | One small burp. He is terribly sorry. | 4 | no | 1.8 s | -23.5 | 1 | 5000 ms | ±4% | On second 0 of Burp, the burp is at 0.34 s. About 1 meal in 4 |
| `whirlpool_offended` | Somebody hit him. 'Hmpf!' The lid shuts. | 5 | no | 0.6 s | -22.5 | 1 | 1200 ms | ±5% | On second 0 of Offended |
| `whirlpool_gulp` **!** | Plughole 4: he swallows the strongest one. Whole. | 3 | no | 1.6 s | -19.5 | 1 | 800 ms | ±4% | On second 0 of Gulp, bites at 0.5 s |
| `whirlpool_laugh` | Gurgle laughs, and his lid claps. | 4 | no | 1.0 s | -24 | 1 | 3000 ms | ±4% | With Laugh, when the pool is full |
| `whirlpool_geyser` | Plughole 5: everybody who went down comes back up. | 4 | no | 1.7 s | -19.5 | 2 | 300 ms | ±6% |  |
| `whirlpool_maelstrom` **!** | Spin cycle 6: the Maelstrom. The sea comes to him. | 1 | no | 6.9 s | -15 | 1 | - | - | Every 16 s, lasts 6 s. Turn the music down by 4 dB for 4 s |
| `whirlpool_royal` **!** | Plughole 6: the Royal Flush. Even a boss goes back to the start. | 2 | no | 4.0 s | -14.5 | 1 | - | - | On second 0 of RoyalFlush, he pulls twice and the flush leaves at 1.0 s. Turn the music down by 4 dB for 3 s |
| `whirlpool_knocked` **!** | Gurgle faints, peeks, and waves the paper as a white flag. | 1 | no | 5.2 s | -15.5 | 1 | - | - | Instead of tower_knocked, 2D. On second 0 of KnockedOut |

### Lighthouse

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `lighthouse_voice` | Glare saw that. 'Mm-hm.' | 5 | no | 0.8 s | -24.5 | 1 | 6000 ms | ±4% | Now and then, when the beam finds you |
| `lighthouse_sweep_loop` | The lamp turns. For the closest lighthouse only. | 1 | yes | 6.0 s | -35 | 1 | - | - | 6 s, one turn |
| `lighthouse_burn` | The beam sets somebody on fire: a hiss, smoke, and flapping hands. | 6 | no | 0.7 s | -25.5 | 3 | 130 ms | ±7% |  |
| `lighthouse_spot_loop` | Searchlight 3: the hot spot under the magnifying glass. | 1 | yes | 4.0 s | -28 | 1 | - | - | In 3D on the spot. Second eye: a second one at pitch 1.1 |
| `lighthouse_lit` | Lookout 3: caught in the light. Clunk. | 5 | no | 0.7 s | -24.5 | 2 | 250 ms | ±4% |  |
| `lighthouse_horn` **!** | Lookout 5: the foghorn. Every tower nearby jumps and shoots. | 4 | no | 1.9 s | -20.5 | 1 | 1500 ms | - | Every 7 s, so it is short and round. No random pitch, the notes fit the music |
| `lighthouse_noon` **!** | Searchlight 6: High Noon. She opens her eye all the way. | 1 | no | 6.5 s | -15 | 1 | - | - | Every 16 s, lasts 6 s. Turn the music down by 5 dB for 4 s |
| `lighthouse_knocked` **!** | Glare is knocked out. She blinked first. | 1 | no | 3.5 s | -15.5 | 1 | - | - | Instead of tower_knocked, 2D |

### Lifeguard post

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `lifeguard_whistle` | Whistler blows his whistle. No running! | 6 | no | 0.8 s | -25 | 1 | 1800 ms | ±3% | At 0.42 s of whistle. Every shot has one, but not more often than every 1.8 s |
| `lifeguard_voice` | Whistler reminds everybody of the rules. | 5 | no | 0.6 s | -22.5 | 1 | 5000 ms | ±4% | With point, now and then |
| `lifeguard_guard` | A sea lion in red shorts comes down the slide: ork! | 6 | no | 1.4 s | -23 | 2 | 250 ms | ±6% | When a lifeguard leaves the tower, he lands after 0.75 s |
| `lifeguard_slowmo` | The lifeguards run in slow motion. The world follows. | 3 | no | 2.5 s | -25 | 1 | 5000 ms | ±3% | When a lifeguard starts to run, about 1 in 3 |
| `lifeguard_flop` **!** | Beach patrol 4: he arrives with a belly flop. | 4 | no | 1.6 s | -19 | 2 | 300 ms | ±5% | On second 0 of board_bounce, he lands after 0.7 s. In the game cut or delay it to the flight |
| `lifeguard_ring` | Whistler throws a life ring. | 5 | no | 0.6 s | -26 | 2 | 150 ms | ±6% | At 0.36 s of throw_ring. Pit stop: pitch 0.75 |
| `lifeguard_ring_hit` | A life ring lands around somebody: boing, stuck. | 6 | no | 0.4 s | -25.5 | 3 | 100 ms | ±7% |  |
| `lifeguard_repair` | Tape, a hammer and a plaster: a tower or your car is patched up. | 4 | no | 1.6 s | -20.5 | 1 | 500 ms | ±4% | On second 0 of pit_stop, fixed at 0.75 s. Same sound for towers |
| `lifeguard_taxi` | Rescue 2: two lifeguards hop onto your car. | 3 | no | 1.1 s | -21 | 1 | 1500 ms | ±4% |  |
| `lifeguard_helicopter_loop` **!** | Rescue 5: a round little helicopter. | 1 | yes | 3.0 s | -28 | 1 | - | - | In 3D on the helicopter |
| `lifeguard_hunk` **!** | Beach patrol 6: the Big Hunk stands up. The road is closed. | 1 | no | 4.1 s | -14.5 | 1 | - | - | Every 14 s. Turn the music down by 5 dB for 3 s |
| `lifeguard_rescue` **!** | Rescue 6: nobody gets left behind. The helicopter brings you back. | 1 | no | 4.5 s | -15 | 1 | - | - | Instead of car_wrecked's end, while the car hangs on the rope. It lands after 3.6 s |
| `lifeguard_knocked` **!** | Whistler is knocked out. The whistle goes down with him. | 1 | no | 3.2 s | -15.5 | 1 | - | - | Instead of tower_knocked, 2D. On second 0 of knocked_out |

### Building

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `tower_build` | A new tower drops onto its square. | 3 | no | 0.7 s | -18.5 | 1 | 100 ms | ±3% |  |
| `tower_upgrade` | A normal upgrade: tiers 1, 2, 4 and 5. | 3 | no | 1.1 s | -18.5 | 1 | 100 ms | ±3% |  |
| `tower_transform_3` **!** | The big change at tier 3. | 1 | no | 2.8 s | -16 | 1 | - | - |  |
| `tower_transform_6` **!** | The final form at tier 6. Fits the full-screen moment. | 1 | no | 4.2 s | -13.5 | 1 | - | - | Turn the music down by 8 dB for 3.5 s |
| `towers_merge` **!** | Two towers become one. They have been waiting for this. | 1 | no | 2.8 s | -15.5 | 1 | - | - | Once, when two linked towers merge. The new tower should be complete at 0.95 s |

### Tower trouble

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `tower_alarm` **!** | A tower is being smashed. Heard everywhere on the map. | 2 | no | 1.1 s | -17.5 | 1 | 2500 ms | - | 2D at full volume, only panned to the side where the tower is. On the first smash, then every 6 s per tower while it goes on |
| `tower_hit` | Other surfers hit a tower. | 6 | no | 0.2 s | -24 | 2 | 160 ms | ±7% |  |
| `tower_knocked` **!** | A tower is knocked out: it groans, sags and switches off. | 4, by tower | no | 3.0 s | -15.5 | 1 | 300 ms | - | 1 water cannon, 2 freezer, 3 giant fan, 4 lightning tower. The decoy, ramp tower, whirlpool, lighthouse and lifeguard post have their own _knocked sound. 2D like tower_alarm, turn the music down by 3 dB for 1.5 s |
| `tower_down_loop` | A knocked-out tower drips, creaks and lets off steam, so you can find it. | 1 | yes | 4.0 s | -27.5 | 2 | - | - | In 3D on the tower, up to 60 m |
| `tower_repair_park` **!** | You park next to a broken tower: the free repair. Exactly 3 s, the last second counts up. | 1 | no | 3.1 s | -20 | 1 | - | - | Start when the buggy stands still. If you leave, fade out in 0.15 s. At 3 s play tower_repair_done |
| `tower_repair_done` **!** | The tower works again. | 2 | no | 1.6 s | -17.5 | 1 | 200 ms | - |  |
| `tower_repair_paid` | You pay XP: the repair happens at once. | 2 | no | 2.0 s | -17.5 | 1 | 200 ms | - | On the click. The tower is fixed after 0.5 s |

### Water tank

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `tank_hit` **!** | Surfers hit the tank. | 6 | no | 0.9 s | -20 | 2 | 180 ms | ±6% |  |
| `tank_crack` **!** | A new crack: once at 70% health and again at 35%. | 2 | no | 1.6 s | -17 | 1 | - | - |  |
| `tank_alarm_loop` **!** | The tank is leaking badly (35% or less) and a wave is running. | 1 | yes | 3.0 s | -24 | 1 | - | - | One loop is 3 s: two sobbing horn calls and a bell. After 9 s turn it down by 6 dB |
| `tank_burst` **!** | The tank bursts and the round is lost. | 1 | no | 6.5 s | -12.5 | 1 | - | - | Stop the battle music with a 0.3 s fade and start music_lose 2.5 s later |

### XP and waves

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `xp_small` | Picking up a small drop. | 5, step up | no | 0.2 s | -30 | 3 | 35 ms | ±2% | Versions are 5 notes going up. In a row of pickups play 1, 2, 3, 4, 5 and stay on 5. Start again after 0.6 s |
| `xp_large` | Picking up a big drop. | 3 | no | 0.9 s | -23 | 2 | 120 ms | ±2% |  |
| `wave_start` **!** | The start signal: the sign drops and the ships land. | 1 | no | 3.3 s | -16 | 1 | - | - | 2.9 s, as long as the sign hangs |
| `round_start` **!** | A round begins: here we go, and first we build. | 1 | no | 4.0 s | -17 | 1 | - | - | For the game's event RoundStart, 2D. Exactly 3.0 s, four beats of music_build: start that 3.0 s after it |
| `wave_last_rush` **!** | LAST RUSH! drops in during the final wave. | 1 | no | 3.0 s | -15.5 | 1 | - | - |  |
| `road_open` **!** | A new road opens. Play it at the new landing, and quieter for everyone. | 1 | no | 2.7 s | -17 | 1 | - | - |  |
| `wave_clear` **!** | All clear: the wave is beaten. | 1 | no | 3.5 s | -16 | 1 | - | - | The battle music goes back to its first layer |

### Road Trip: weapons

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_goose_peck` | Angry goose: she pecks somebody. Short, dry, and a little remark. | 6 | no | 0.1 s | -25.5 | 2 | 90 ms | ±5% | Every 0.15 to 0.6 s. The code lifts the pitch with her anger |
| `trip_goose_cross` | Angry goose: the same from half anger on. Now she says what she thinks of them. | 6 | no | 0.2 s | -25 | 2 | 110 ms | ±5% | Instead of trip_goose_peck when her anger is over a half |
| `trip_goose_honk` **!** | Angry goose: enough! The honk that blows everybody over. | 3 | no | 1.2 s | -17.5 | 2 | 400 ms | ±3% | When her anger is full |
| `trip_goose_charge_loop` | Angry goose, Traffic Control: she charges. Flat feet, very fast, and a lot of swearing. | 1 | yes | 2.4 s | -25 | 1 | - | - | On her while she rages |
| `trip_phone_ring_loop` | Hold the line: it rings. Somebody should pick up. | 1 | yes | 2.0 s | -25 | 2 | - | - | On the box, louder the closer the cord is to its end |
| `trip_phone_lands` | Hold the line: a telephone box is put down. Glass, a door, and the bell says ding. | 3 | no | 0.5 s | -23 | 2 | 150 ms | ±4% | When the box stands, and a bit higher when it is back |
| `trip_phone_cord` | Hold the line: the cord goes through somebody's legs. Twang. | 5 | no | 0.4 s | -26.5 | 2 | 130 ms | ±7% | At most one in 0.13 s |
| `trip_phone_hangs_up` **!** | Hold the line: he hangs up, and not gently. Clack, and the bell shivers. | 3 | no | 0.5 s | -19.5 | 2 | 250 ms | ±3% | When the call ends and the ring hits everybody around |
| `trip_shark_signs` | Loan shark: sign here. A pen on paper, and a stamp. | 4 | no | 0.6 s | -25 | 1 | 250 ms | ±4% | Once for all contracts of a shot |
| `trip_shark_collects` | Loan shark: he collects. Snap goes the briefcase, ka-ching goes the till. | 4 | no | 0.5 s | -21 | 2 | 160 ms | ±4% | For every debt that is due |
| `trip_move_falls` | Moving day: something heavy is on its way, and it whistles. | 4 | no | 1.0 s | -25 | 1 | 400 ms | ±4% | 0.95 s, the time from the shadow to the crash |
| `trip_move_fridge` **!** | Moving day: the fridge lands. Everything that was in the door isn't any more. | 3 | no | 0.9 s | -20 | 1 | 150 ms | ±5% | Instead of runaway_piano_land when the piece is a fridge |
| `trip_move_tub` **!** | Moving day: the bathtub lands. Cast iron, and it has perfect pitch. | 3 | no | 0.8 s | -19 | 1 | 150 ms | ±5% | Instead of runaway_piano_land when the piece is a bathtub |
| `trip_move_sofa` **!** | Moving day: the sofa lands. All springs at once. | 3 | no | 0.6 s | -19.5 | 1 | 150 ms | ±5% | Instead of runaway_piano_land when the piece is a sofa |
| `trip_couch_hit` | Couch surfing: the couch picks somebody up at the knees. Poomf, and a spring. | 8 | no | 0.2 s | -25 | 2 | 110 ms | ±7% | Louder the faster it swings |
| `trip_couch_whee` | Couch surfing, Full House: everybody flies off the couch. Wheee! | 5 | no | 0.8 s | -23.5 | 2 | 300 ms | ±5% | When the guests are thrown off |
| `trip_tub_in` | Bathtub express: one more in the tub. Plop. | 6 | no | 0.3 s | -25 | 2 | 120 ms | ±6% | Every time the tub picks somebody up |
| `trip_tub_slide` | Bathtub express: off it goes. Iron on a wet road, and nobody can steer. | 3 | no | 1.0 s | -23 | 2 | 250 ms | ±4% | When the tub leaves the car |
| `trip_tub_tips` | Bathtub express: the tub tips over, the plug comes out, and it says so. | 4 | no | 1.1 s | -20 | 2 | 200 ms | ±4% | Where the slide ends |
| `trip_bus_horn` **!** | Bus line: the number 9 is coming, and it isn't going to stop. Heard from far. | 3 | no | 1.3 s | -21 | 1 | 400 ms | ±3% | 0.45 s before it drives. Deeper for the double-decker |
| `trip_bus_passes` | Bus line: and there it goes. Forty years of diesel at 220 km/h. | 2 | no | 1.2 s | -20 | 2 | 250 ms | ±3% | When the bus starts on its lane. It's next to you after 0.5 s |
| `trip_bus_brakes` **!** | Bus line, Last Stop: a double-decker stands on the brakes. Psssh, and everybody gets out. | 3 | no | 0.9 s | -18.5 | 2 | 400 ms | ±3% | At the end of its lane, with the blast |
| `trip_mice_dig` | Crater mice: small paws, much earth, no permit. | 5 | no | 0.5 s | -25.5 | 1 | 250 ms | ±6% | 0.45 s, as long as the hole takes |
| `trip_mice_bonk` | Crater mice: a hard hat from below. Bonk, and a proud little squeak. | 9 | no | 0.2 s | -25 | 3 | 70 ms | ±8% | Every time one comes up. With the last trick a whole row, 0.07 s apart |
| `trip_mice_all` | Crater mice, Whack a Human: the foreman blows his tiny whistle, and up they all come. | 2 | no | 0.5 s | -24 | 1 | 800 ms | ±3% | Before a chain |
| `trip_lost_rummage` | Lost property: a hand in a box full of everything, and out comes something. | 6 | no | 0.4 s | -27.5 | 1 | 160 ms | ±6% | Once for each shot |
| `trip_lost_jackpot` **!** | Lost property: somebody lost a treasure chest. A jingle, once. | 2 | no | 1.3 s | -18.5 | 1 | 1500 ms | - | When the chest lands. About one throw in many |
| `trip_lost_sale` | Lost property, Everything Must Go: the whole office empties itself. A roller door and a landslide. | 2 | no | 1.1 s | -21 | 1 | 1000 ms | ±3% | Every 7 s with the last trick |
| `trip_corn_throw` | Pass the corn: a hot cob leaves the car. Toonk, and it sizzles. | 4 | no | 0.3 s | -26 | 2 | 120 ms | ±6% | Once for each shot. Couch potato uses it too |
| `trip_corn_ouch` | Pass the corn: hot, hot, hot! Somebody has it in their hands, and not for long. | 8 | no | 0.2 s | -25.5 | 2 | 100 ms | ±3% | Every 0.24 s. The code lifts the pitch with every pass |
| `trip_corn_pop` | Pass the corn: the cob has had enough and goes off. All kernels at once. | 5 | no | 0.5 s | -22 | 2 | 110 ms | ±5% | Deeper and louder the more hands it went through |

### Road Trip: merges

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_finale_lands` **!** | Grand finale: the piano lands, on its feet for once. | 1 | no | 1.2 s | -19.5 | 1 | 300 ms | ±3% | 0.7 s after it was called |
| `trip_finale_beat` | Grand finale: a beat of the concert. One chord with both hands, and everybody jumps. | 1 | no | 0.6 s | -22 | 3 | 120 ms | - | Every 0.375 s. The code plays the riff with the pitch |
| `trip_finale_end` **!** | Grand finale, Bring the House Down: the last chord, and the disco ball falls on it. | 2 | no | 1.5 s | -15.5 | 1 | 500 ms | - | Instead of DiscoEnd |
| `trip_night_horn` **!** | Night bus: its horn. It sounded like this in 1963, and it hasn't stopped since. | 3 | no | 2.0 s | -22.5 | 1 | 500 ms | ±3% | When the route starts |
| `trip_night_loop` | Night bus: an engine that isn't there, and somebody hums along. | 1 | yes | 4.0 s | -27.5 | 1 | - | - | On the bus while it drives |
| `trip_night_stop` | Night bus: ding. Somebody pressed the button, and everybody gets off. | 4 | no | 0.7 s | -23 | 2 | 180 ms | - | At every stop |
| `trip_scheme_up` | Pyramid scheme: two more are in. Plink plink. | 1 | no | 0.3 s | -23.5 | 2 | 90 ms | - | For every new row, 0.24 s apart. The code climbs with the pitch |
| `trip_scheme_down` | Pyramid scheme: a whole row finds out. | 4 | no | 0.3 s | -22.5 | 2 | 80 ms | ±3% | From the bottom up, 0.13 s apart. The code falls with the pitch |
| `trip_scheme_pays` **!** | Pyramid scheme, The Top Pays: ka-ching, and this time for everybody below as well. | 2 | no | 1.0 s | -18 | 1 | 250 ms | ±2% | When the row at the top falls |
| `trip_call_rings` | Conference call: five telephones, and every one of them is in a hurry. | 4 | no | 0.5 s | -25 | 2 | 200 ms | ±3% | Every 0.42 s. The code lifts the pitch from ring to ring |
| `trip_call_ends` **!** | Conference call, Bad Connection: all five hang up. Clack-clack-clack-clack-CLACK, and the line is dead. | 1 | no | 1.2 s | -17 | 1 | 400 ms | ±2% | At the end, with the blast |
| `trip_cob_lands` **!** | Blockbuster: a corn cob as tall as a house lands in the crowd. | 2 | no | 0.8 s | -18.5 | 1 | 300 ms | ±3% | 0.8 s after the shot |
| `trip_cob_pops` | Blockbuster: fat kernels go off, one after the other, until nobody can count them. | 10 | no | 0.1 s | -26.5 | 4 | 45 ms | ±9% | One for each kernel, few at first and then all of them |
| `trip_cob_blast` **!** | Blockbuster, The Big Finish: the whole cob goes up. | 2 | no | 1.5 s | -16 | 1 | 400 ms | ±2% | At the end |
| `trip_pawn_chomp` | Pawn shop: the old chest swallows whoever stands there. Chomp, gulp. | 7 | no | 0.2 s | -26 | 2 | 110 ms | ±7% | Every time a chest lands, 0.38 s apart for each of them |
| `trip_pawn_burp` **!** | Pawn shop, No Returns: it's full. Everything comes back, with a burp nobody will forget. | 3 | no | 1.0 s | -17.5 | 1 | 350 ms | ±3% | With the blast |
| `trip_regatta_starts` **!** | Bathtub regatta: bang! The starter's pistol, the wave, and five captains. | 3 | no | 1.3 s | -19 | 1 | 300 ms | ±3% | When the wave starts |
| `trip_regatta_ends` **!** | Bathtub regatta, Photo Finish: five tubs tip over in a row, and somebody takes the picture. | 2 | no | 1.5 s | -17.5 | 1 | 400 ms | ±2% | Where the race ends |
| `trip_sale_loop` | Garage sale: a whirlwind with somebody's whole garage in it. | 1 | yes | 4.0 s | -24 | 1 | - | - | On the whirlwind |
| `trip_sale_lands` | Garage sale: something from the whirlwind comes down on somebody. Could be a pot, a bell or a boot. | 8 | no | 0.3 s | -23.5 | 2 | 80 ms | ±8% | Twelve of them within half a second when the wind lets go |
| `trip_sale_clears` | Garage sale, Clearance: the wind lets go. For a moment it's very quiet, and then it isn't. | 1 | no | 0.9 s | -20 | 1 | 400 ms | ±3% | When the whirlwind ends. Its things land 0.55 s later |
| `trip_cheese_opens` | Swiss cheese: the road turns into cheese. Blop, blop, blop, one hole after the other. | 2 | no | 0.8 s | -22 | 1 | 300 ms | ±4% | When the holes open |
| `trip_cheese_pop` | Swiss cheese: in at one hole and out of another. Shlup... pop! | 8 | no | 0.3 s | -24 | 2 | 110 ms | ±7% | When somebody falls in, at most one in 0.11 s |
| `trip_geese_honk` | Wild goose chase: nine geese, and all of them know the way. | 4 | no | 1.0 s | -22 | 1 | 600 ms | ±4% | When the flock comes and at every turn, about every 2 s |
| `trip_geese_loop` | Wild goose chase: eighteen wings just above the road. | 1 | yes | 2.4 s | -25 | 1 | - | - | On the flock |
| `trip_house_loop` | Moving house: the chair ride at the fair. An organ that has been going round for a hundred years. | 1 | yes | 12.0 s | -26 | 1 | - | - | On the car while the furniture flies around it. A waltz in G, 12 s |
| `trip_tv_laughs` | Couch potato: whatever is on TV, the audience loves it. | 5 | no | 1.9 s | -24.5 | 1 | 4000 ms | ±4% | Now and then, at most every 6 s |

### Road Trip: Rigged Rita

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_rita_comes` **!** | Rigged Rita arrives: her lights go on, her tune plays, heavy dancing shoes, and she finds all of it very funny. | 1 | no | 3.1 s | -15.5 | 1 | 1500 ms | - | When she appears. Carries far |
| `trip_rita_runs` **!** | She has seen your car and comes running. Sparks, a motor that goes up, and two fast heels. | 2 | no | 1.2 s | -17 | 1 | 1500 ms | - | Before a charge or a slam |
| `trip_rita_tilt` **!** | TILT. She is angry now: a buzzer, her bell, and a laugh that isn't one any more. | 1 | no | 1.9 s | -16 | 1 | 2000 ms | - | When she changes her moves |
| `trip_rita_falls` **!** | Rita is beaten: her tune runs down, the glass door opens, and sixty years of prizes fall out. One bear squeaks. | 1 | no | 3.7 s | -15 | 1 | 3000 ms | - | When she falls |
| `trip_claw_hunts` **!** | The big claw hangs over you and comes along. The motor whirs, the chain ticks, and every beep is a bit sooner than the last. | 3 | no | 1.4 s | -17.5 | 1 | 600 ms | - | 1.5 s, while the circle follows. Then it stops dead: that is when to turn away |
| `trip_claw_drops` **!** | The claw has stopped: clack. Then it falls, and it whistles on the way down. | 3 | no | 0.7 s | -16 | 1 | 600 ms | - | .7 s between the stop and the ground |
| `trip_claw_lands` **!** | The claw hits the ground and snaps shut around whatever was there. | 3 | no | 0.6 s | -14.5 | 1 | 400 ms | - | When the circle goes off |
| `trip_claw_bear` | Up it goes again with what it got. It's a bear. It's always a bear. | 4 | no | 1.3 s | -19.5 | 1 | 600 ms | - | Half a second after trip_claw_lands |
| `trip_rita_shaken` **!** | Somebody rams Rita's machine in the side. Everything in it falls over, and a coin comes out. | 3 | no | 1.0 s | -17 | 1 | 300 ms | ±2% | Three times in her second half: left, right, left. Version 3 is the last |
| `trip_rita_prizes` **!** | TILT. The machine gives up and gives everything back: three prizes, and one of them squeaks. | 1 | no | 2.2 s | -16 | 1 | 2000 ms | - | When her three sides have been rammed |

### Road Trip: kite captain

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_kite_gust` **!** | The kite captain turns on his own wind: the propeller winds up, then it blows for three seconds and everything that is tied down flaps. | 2 | no | 4.2 s | -18 | 1 | 2000 ms | - | 1.3 s of warning, 2.9 s of wind |
| `trip_kite_hook` **!** | He swings his hook over his head: faster, faster, and there it goes. | 3 | no | 1.6 s | -17 | 1 | 1500 ms | - | 1.15 s of warning, then the throw |
| `trip_kite_hooked` **!** | The hook has your car. Clank, and the rope goes tight: boost! | 2 | no | 1.0 s | -16.5 | 1 | 1000 ms | - | When the hook catches |
| `trip_kite_up` **!** | The captain pegs his kite to the ground and goes up, up and away. He has thought of everything except you. | 1 | no | 2.0 s | -16.5 | 1 | 2000 ms | - | His second half begins |
| `trip_kite_peg` **!** | One of his pegs is out of the ground, and the line sings. | 3 | no | 0.7 s | -17 | 1 | 300 ms | ±2% | Three times in his second half |

### Road Trip: Red Light Fred

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_fred_comes` **!** | Red Light Fred is on duty: a whistle, three relays, heavy boots, and his bell. | 1 | no | 2.9 s | -15.5 | 1 | 1500 ms | - | When he appears. Carries far |
| `trip_fred_runs` **!** | He crosses the street himself, and he doesn't look left or right. | 2 | no | 1.2 s | -17 | 1 | 1500 ms | - | Before a charge |
| `trip_fred_red` **!** | RED. Two hard knocks that mean stop, and then a clock that is in no hurry. At the end it turns green. | 2 | no | 2.5 s | -17 | 1 | 800 ms | - | 2.1 s until he looks. The two knocks are the brake. The bell is the green light |
| `trip_fred_blinks` **!** | He has had enough of this street: all three lights at once, and his bell doesn't stop. | 1 | no | 1.6 s | -16 | 1 | 2000 ms | - | When he changes his moves |
| `trip_fred_falls` **!** | Fred is beaten: his bulbs pop one after the other, he falls over like a lamp post, and behind him everybody starts to drive. | 1 | no | 3.5 s | -15 | 1 | 3000 ms | - | When he falls |
| `trip_fred_exam` **!** | Fred takes the driving test himself: a clipboard, a pen that clicks, and a throat that is cleared for a long time. | 1 | no | 2.2 s | -16.5 | 1 | 2000 ms | - | His second half begins |
| `trip_fred_fail` **!** | That was red. He writes it down, and he enjoys it. | 3 | no | 1.2 s | -17 | 1 | 800 ms | - | Whoever still drives when the exam's red light ends |
| `trip_fred_green_wave` **!** | Green, green, green, green: one after the other down the whole street. Fred has to sit down. | 1 | no | 2.5 s | -16 | 1 | 2000 ms | - | When the exam is passed |

### Road Trip: Lefty

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_lefty_comes` **!** | Lefty hops in: a wet sock on a wooden floor, and a whimper for the other one. | 1 | no | 3.4 s | -15.5 | 1 | 1500 ms | - | When he appears. Carries far |
| `trip_lefty_leaps` **!** | He coils up and jumps. Somebody in there is enjoying it. | 2 | no | 1.1 s | -17 | 1 | 1500 ms | - | Before a leap or a charge |
| `trip_lefty_snap` **!** | He holds on with his toe and stretches ... and stretches ... and lets go. SNAP! | 3 | no | 2.2 s | -16.5 | 1 | 800 ms | - | 1.7 s of stretching, then it snaps |
| `trip_lefty_hole` **!** | He has found a hole in himself, and somebody is going to pay for it. | 1 | no | 1.9 s | -16 | 1 | 2000 ms | - | When he changes his moves |
| `trip_lefty_falls` **!** | Lefty is beaten. A thread comes loose, he gets shorter and shorter, and at the end there is a ball of wool and, very far away, the other sock. | 1 | no | 4.2 s | -15 | 1 | 3000 ms | - | When he falls |
| `trip_lefty_thread` **!** | A loose thread. Lefty hasn't noticed, and now he has. | 1 | no | 1.9 s | -16.5 | 1 | 2000 ms | - | His second half begins |
| `trip_lefty_caught` **!** | The end of the thread is on your bumper. It goes tight. | 2 | no | 0.9 s | -17 | 1 | 1000 ms | - | When the car has caught the thread |
| `trip_lefty_row` | One more row of Lefty is gone: prrrp. | 6 | no | 0.4 s | -23 | 1 | 90 ms | ±2% | Every nine metres with the thread on the car, so it stays small |
| `trip_lefty_undone` **!** | Completely unravelled. It gets faster and faster, and at the end there is only the toe. | 1 | no | 2.2 s | -16 | 1 | 2000 ms | - | When the whole thread is off |

### Road Trip: what the new lands do

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_wheel_loose` **!** | The Ferris wheel comes off its stand: a bolt, a long creak, and then it rolls with everybody still on it. | 1 | no | 6.3 s | -16.5 | 1 | 4000 ms | - | 2D with its sign. 2.8 s later it starts to roll |
| `trip_light_green` **!** | The light is green for the first time since 1987. Ding, a second of disbelief, and then all of them at once. | 1 | no | 6.3 s | -16.5 | 1 | 4000 ms | - | 2D with its sign. They come 3 s later |
| `trip_sweeper` **!** | The street sweeper is here, once a year: a horn, a diesel and two very large brushes. | 1 | no | 6.3 s | -16.5 | 1 | 4000 ms | - | 2D with its sign. It comes 2.8 s later |
| `trip_roll_over` **!** | Somebody turns over: a snore that gets stuck, the springs of the largest bed there is, and a blanket the size of a field. | 1 | no | 5.9 s | -16.5 | 1 | 4000 ms | - | 2D with its sign. The wave comes 3 s later |
| `trip_cat_bed` **!** | The cat is on the bed. It purrs, it has seen you, and it is a big one. | 1 | no | 4.2 s | -17 | 1 | 4000 ms | - | 2D with its sign. The first paw comes 1.7 s later |
| `trip_cat_paw` | A paw comes down on the blanket. Soft, and far too large. | 5 | no | 0.5 s | -17.5 | 1 | 150 ms | ±4% | Up to 16 of them, one after the other |

### Road Trip: things in the new lands

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_toy_coins` | A parking meter falls over and gives everything back. | 5 | no | 0.6 s | -21.5 | 1 | 100 ms | ±3% | CityMeter |
| `trip_toy_paper` | A mailbox or a stack of newspapers bursts. Nobody was waiting for any of it. | 5 | no | 0.6 s | -22 | 1 | 100 ms | ±3% | CityMail, CityNews |
| `trip_toy_pole` | A bus stop goes down. It has waited long enough. | 4 | no | 0.6 s | -21 | 1 | 100 ms | ±3% | CityStop |
| `trip_toy_spout` | A hydrant opens: pshhh, and up with everybody. | 4 | no | 1.3 s | -20.5 | 1 | 200 ms | ±2% | CityHydrant |
| `trip_toy_pigeon` | Pigeons take off, and they have something to say about it. | 5 | no | 0.8 s | -22 | 1 | 200 ms | ±2% | CityPigeon |
| `trip_toy_soft` | A cushion, a sock or a night light: pff. | 6 | no | 0.3 s | -22.5 | 1 | 80 ms | ±4% | NapSock, NapCushion, NapLight |
| `trip_toy_wood` | A pin, a crayon, a spool or a thimble rolls away over the blanket. | 7 | no | 0.5 s | -22.5 | 1 | 80 ms | ±4% | NapPin, NapCrayon, NapSpool, NapThimble, NapFelt, NapPom, CityPot |

### Road Trip: vacations

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_stop_sign` **!** | The next stop: a turn signal, the handbrake, and a postcard of a tune. | 4 | no | 1.6 s | -18.5 | 1 | 1500 ms | - | When a stop was driven and won, instead of a won trip |
| `trip_keepsake` **!** | A keepsake goes into the trunk: pop, wrapping paper, and the trunk shuts. Nearly. | 5 | no | 1.1 s | -20 | 1 | 300 ms | - | When you choose or buy one |
| `trip_stamp` **!** | The stamp in your passport: a breath on the rubber, THUMP, and the small bell of the desk. | 2 | no | 1.9 s | -16.5 | 1 | 1500 ms | - | A vacation is over and was won |
| `trip_tow_truck` **!** | No spare days left. The tow truck backs up, beeping, and a tuba is sorry for you. | 1 | no | 2.3 s | -18 | 1 | 2000 ms | - | A vacation was lost |
| `trip_meeting` | Somebody stands at the roadside and waves. Hello! | 5 | no | 0.9 s | -20 | 1 | 300 ms | - | When the page of a meeting opens |

### Road Trip: moments

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `trip_level_open` **!** | A new level: three cards are dealt. Frrrt, and a small chord that wants to know which one. | 6 | no | 1.0 s | -20.5 | 1 | 200 ms | - | Every ten seconds in the first minutes, so it's short and never the same twice. A chest keeps loot_open |
| `trip_card_take` **!** | You take a card: a swoosh, a slap, and two notes that say good choice. | 6 | no | 0.9 s | -20.5 | 1 | 200 ms | - | After trip_level_open. It answers in the same key |
| `trip_goal` **!** | Something is open for the next trip. A padlock, and a few notes of pride. | 5 | no | 1.1 s | -18.5 | 1 | 1500 ms | - | Instead of unlock_new, which cheers for four seconds and would do that twice a minute |
| `trip_chest_calls` **!** | A chest has appeared: it whistles after you. Every chest has a tune of its own. | 7 | no | 0.8 s | -20 | 1 | 1000 ms | - | Instead of chest_appear |
| `trip_chest_opens` **!** | A chest at the roadside opens: the lid, a pop, and what was in there is glad to be out. | 7 | no | 1.2 s | -19 | 1 | 300 ms | - | Instead of loot_open, which shakes and squats for a second first. On a trip there are three chests a minute |
| `trip_coin` | A coin on the road is yours now. | 5 | no | 0.1 s | -25 | 3 | 60 ms | ±3% | Money. The boss drops 16 at once, so it is short and quiet |
| `trip_land_clean` | All four wheels at once, and the springs say thank you. | 5 | no | 0.7 s | -19.5 | 1 | 250 ms | ±2% | Clean landing. Higher with every one in a row |
| `trip_gang` **!** | A whole gang has an idea: one of them whistles, all of them shout, and then there are a lot of feet. | 4 | no | 1.9 s | -17.5 | 1 | 1500 ms | ±2% | A wave that crosses, a human wall, a ring around you, two packs, hands in hands, a flood of kids |
| `trip_tough` **!** | Somebody large is here, in a costume that was larger in the catalog: two steps, and he clears his throat. | 3 | no | 1.4 s | -17 | 1 | 1500 ms | ±2% | An elite appears |
| `trip_charge` **!** | He scrapes his foot, he snorts, and he means you. | 4 | no | 0.9 s | -17.5 | 2 | 700 ms | ±3% | While the lane lights up: bulls and tire rollers. .9 s later he runs |
| `trip_new_land` **!** | Welcome. Four tires over the cattle grid, and a sign that has seen better days. | 2 | no | 2.0 s | -19 | 1 | 4000 ms | - | With the name of the land |
| `trip_minute` **!** | Somebody else comes to the road: the car radio hops to the next station, and eight different jingles know who it is. | 8 | no | 1.3 s | -17.5 | 1 | 5000 ms | - | Instead of wave_start, whenever the crowd changes: about once a minute |
| `trip_card_rare` **!** | There is something good among the cards: paper, a small gasp, and a chord that looks twice. | 4 | no | 1.4 s | -18 | 1 | 1500 ms | - | Instead of LootRare when the cards open |
| `trip_card_gold` **!** | Gold among the cards. The horn on the roof plays it before anybody can read it. | 3 | no | 1.6 s | -16.5 | 1 | 2000 ms | - | Instead of LootEpic when the cards open |

### Race

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `race_item_box` | Driving through an item box. | 3 | no | 0.6 s | -20 | 2 | 80 ms | ±4% |  |
| `race_balloon_throw` | Throwing the water balloon. | 3 | no | 0.6 s | -23 | 2 | 80 ms | ±7% |  |
| `race_balloon_burst` | The water balloon bursts on a racer or the road. | 5 | no | 0.8 s | -20 | 3 | 60 ms | ±8% |  |
| `race_banana_drop` | A banana board lands on the road. | 3 | no | 0.4 s | -23 | 2 | 80 ms | ±6% |  |
| `race_banana_slip` | Someone slips on the banana board and spins. | 4 | no | 1.1 s | -20 | 2 | 120 ms | ±6% |  |
| `race_wave_roll` | A mini wave races down the track. | 3 | no | 1.5 s | -22 | 2 | 150 ms | ±6% |  |
| `race_wave_hit` | The mini wave carries a racer off. | 3 | no | 1.0 s | -20 | 2 | 120 ms | ±7% |  |
| `race_gull_call` **!** | The seagull thief is on its way: a warning for whoever is hunted. | 3 | no | 1.0 s | -20 | 1 | 400 ms | ±4% |  |
| `race_gull_grab` **!** | The seagull swoops in and steals the item. | 3 | no | 1.0 s | -20 | 1 | 200 ms | ±6% |  |
| `race_gull_laugh` | The gull got away with it: heh heh heh. | 2 | no | 1.2 s | -22 | 1 | 600 ms | ±5% |  |
| `race_countdown` **!** | 3, 2, 1, GO! It leads straight into the race music. | 1 | no | 4.8 s | -14.5 | 1 | - | - | 3, 2, 1 and GO are exactly 1.0 s apart, that is 3 beats of the music. Start music_race on the same sample as GO, 3.0 s in. The screen still counts every 0.9 s, change that to 1.0 s |
| `bridge_creak` **!** | A bridge is about to drop: the warning. | 2 | no | 1.7 s | -17 | 1 | 400 ms | - | From the moment it's released until it falls, about 1.6 s. In 3D from 80 m, never below half volume for whoever is under it |
| `bridge_fall` | The bridge comes down. | 2 | no | 1.1 s | -18 | 1 | 400 ms | ±4% | 0.9 s. Stop it when it lands and play bridge_crash |
| `bridge_crash` **!** | The bridge lands on the road, and on whoever is below. | 2 | no | 2.9 s | -13.5 | 1 | 400 ms | - | With at least one racer under it add bridge_flat. Turn the music down by 3 dB for 1 s |
| `bridge_flat` | Racers get flattened under a bridge. | 3 | no | 1.1 s | -20 | 1 | 400 ms | ±6% | 0.1 s after bridge_crash |
| `race_overtake` | You gain a place. | 4, 1 to 3 random, 4 first place | no | 0.7 s | -21 | 1 | 350 ms | - | 2D. Several places at once: play it once. Use 4 when you take the lead |
| `race_overtaken` | Somebody passes you. | 3 | no | 0.6 s | -22 | 1 | 350 ms | - | 2D. Not more often than every 0.35 s |
| `race_final` **!** | The last meters start. | 1 | no | 2.9 s | -16.5 | 1 | - | - | 300 m before the finish, on the next bar of music_race (every 1.333 s). race_final_loop starts 2.667 s later |
| `race_final_loop` **!** | Drums and claps on top of the race music until the finish. | 1 | yes | 2.7 s | -21 | 1 | - | - | Two bars, 2.667 s, in time with music_race. Give it the same pitch as the music. Stop at the finish line |
| `race_finish_win` **!** | You cross the finish line first. | 1 | no | 4.0 s | -13.5 | 1 | - | - | Stop music_race in 0.06 s and play it on the line. 4 s later start music_title for the result |
| `race_finish_lose` **!** | You cross the finish line, but not first. | 1 | no | 3.9 s | -16.5 | 1 | - | - | Stop music_race in 0.3 s. No shame in it, so it stays friendly |
| `race_crowd_loop` | The surfers at the start and the finish: chatter, clapping, whistling. | 1 | yes | 16.0 s | -27 | 1 | - | - | In 3D at the start gate and the finish. Heard from 90 m, full at 25 m |
| `race_crowd_cheer` | The crowd goes wild: at GO and when anyone wins. | 3 | no | 2.3 s | -19 | 1 | 1500 ms | ±4% | In 3D at the start or finish. When you win, play it too: even they are impressed |
| `race_crowd_ooh` | The crowd goes 'ooooh' at a big hit or a falling bridge near them. | 2 | no | 1.5 s | -21 | 1 | 2500 ms | ±4% | Only within 90 m of the start or finish |

### Race: rivals

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `dart_engine_loop` **!** | Rocket surfboard: thin and whiny. In 3D on the vehicle. | 1 | yes | 4.0 s | -25 | 3 | - | - | From 45 m away. Behind the camera 4 dB louder than in front, so you hear who is coming. Pitch 0.75 standing, 1.0 at 20 m/s, 1.2 with boost. Every racer 3% different |
| `dart_pass` | Rocket surfboard races past you, or you past it. | 3 | no | 1.9 s | -21 | 2 | 250 ms | ±5% | Start 0.75 s before you are side by side, when the difference in speed is more than 4 m/s. Panned from back to front or front to back |
| `float_engine_loop` **!** | Flamingo kart: a mower with a squeaky pool toy on it. In 3D on the vehicle. | 1 | yes | 4.0 s | -24.5 | 2 | - | - | From 45 m away. Behind the camera 4 dB louder than in front, so you hear who is coming. Pitch 0.75 standing, 1.0 at 20 m/s, 1.2 with boost. Every racer 3% different |
| `float_pass` | Flamingo kart races past you, or you past it. | 3 | no | 1.9 s | -20.5 | 2 | 250 ms | ±5% | Start 0.75 s before you are side by side, when the difference in speed is more than 4 m/s. Panned from back to front or front to back |
| `tug_engine_loop` **!** | Shark boat: deep, slow, with water in the hull. In 3D on the vehicle. | 1 | yes | 4.0 s | -23.5 | 2 | - | - | From 45 m away. Behind the camera 4 dB louder than in front, so you hear who is coming. Pitch 0.75 standing, 1.0 at 20 m/s, 1.2 with boost. Every racer 3% different |
| `tug_pass` | Shark boat races past you, or you past it. | 3 | no | 1.9 s | -19.5 | 2 | 250 ms | ±5% | Start 0.75 s before you are side by side, when the difference in speed is more than 4 m/s. Panned from back to front or front to back |
| `ram_dart_light` | You touch a rocket surfboard. | 5 | no | 0.2 s | -25 | 2 | 140 ms | ±7% | Difference in speed up to 5 m/s |
| `ram_dart_hit` **!** | You ram a rocket surfboard: it's knocked aside easily. | 4 | no | 1.0 s | -19.5 | 2 | 200 ms | ±6% | 5 to 12 m/s |
| `ram_dart_off` **!** | A rocket surfboard spins off the road, whistling. | 3 | no | 2.0 s | -17 | 1 | 400 ms | ±4% | 12 m/s or more. The landing comes after 1.1 s |
| `ram_float_light` | You touch a flamingo kart: it squeaks. | 5 | no | 0.4 s | -25 | 2 | 140 ms | ±7% | Difference in speed up to 5 m/s |
| `ram_float_hit` **!** | You ram a flamingo kart: a big rubbery squeal. | 4 | no | 1.1 s | -19.5 | 2 | 200 ms | ±6% | 5 to 12 m/s |
| `ram_float_off` **!** | A flamingo kart flies off the road and loses its air. | 3 | no | 2.5 s | -17 | 1 | 400 ms | ±4% | 12 m/s or more. The landing comes after 1.0 s |
| `ram_tug_light` | You touch a shark boat: you feel it more than it does. | 5 | no | 0.3 s | -24 | 2 | 140 ms | ±7% | Difference in speed up to 5 m/s |
| `ram_tug_hit` **!** | A shark boat rams you, or you ram it: heavy steel. | 4 | no | 1.2 s | -18 | 2 | 200 ms | ±6% | 5 to 12 m/s |
| `ram_tug_off` **!** | A shark boat goes over the edge, horn and all. | 3 | no | 2.8 s | -15.5 | 1 | 400 ms | ±4% | 12 m/s or more. The landing comes after 1.0 s |

### Title and garage

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `title_logo` **!** | The logo drops in on its ropes and lands with a splash. | 1 | no | 2.6 s | -15.5 | 1 | - | - | When the animation starts, it lands after 0.48 s. Then title_honk 1 after 1.3 s. Start music_title with the splash or 2 s later |
| `title_honk` | The car honks on the title screen. | 3, by word | no | 0.6 s | -18 | 1 | 150 ms | - | 1 HONK!, 2 QUACK!, 3 HONK HONK! |
| `pick_car` | Each car says hello when you pick it. | 10, by car | no | 1.3 s | -19 | 1 | 150 ms | - | 1 buggy, 2 motorcycle, 3 monster truck, 4 tow truck, 5 ice cream truck, 6 lawnmower, 7 bumper car, 8 swan boat, 9 dragster, 10 stretch limo. A new one cuts the last one |
| `pick_driver` | Each driver has a little entrance. | 10, by driver | no | 1.1 s | -19.5 | 1 | 150 ms | - | 1 Nana Nitro, 2 Captain Crumbs, 3 Big Tuna, 4 DJ Coconut, 5 Pinchy, 6 Professor Puddle, 7 Tina Torque, 8 Lucky Lou, 9 Sir Floats, 10 Kevin. A new one cuts the last one |
| `pick_difficulty` | Easy, medium or hard. | 3, by difficulty | no | 1.3 s | -19.5 | 1 | 100 ms | - | 1 easy, 2 medium, 3 hard |
| `garage_buy` | You pay garage points and a part gets better. | 4, by part | no | 1.6 s | -18.5 | 1 | 150 ms | - | 1 engine, 2 suspension, 3 tires, 4 armor. The bar fills after 0.45 s |
| `unlock_new` **!** | A new car, driver, tower or map is yours. | 1 | no | 4.0 s | -14.5 | 1 | - | - | The padlock opens after 0.75 s. For a car or driver, play its own pick sound 2.6 s in. Turn the music down by 8 dB for 3.5 s |

### Menus

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `ui_hop` | The duck hops onto something new. | 6 | no | 0.1 s | -30 | 1 | 40 ms | ±4% | 2D. A new hop cuts the last one |
| `ui_click` | Pressing a button. | 3 | no | 0.2 s | -25 | 1 | 60 ms | ±3% | 2D |
| `ui_back` | Going back or closing. | 2 | no | 0.2 s | -26 | 1 | 60 ms | ±3% | 2D |
| `ui_denied` | You can't afford that. Together with the shaking button. | 2 | no | 0.4 s | -22 | 1 | 150 ms | ±2% | 2D |
| `ui_pause` | Time stops: pausing or opening the building view. | 1 | no | 0.7 s | -21 | 1 | - | - | 2D. Cross to music_build over 0.6 s |
| `ui_resume` | Time runs again: back to driving. | 1 | no | 0.7 s | -21 | 1 | - | - | 2D. Cross back to the battle music over 0.4 s |

### Background

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `beach_loop` | The quiet beach under everything, also behind menus. | 1 | yes | 60.0 s | -38 | 1 | - | - | 2D. For a wide beach play it twice, left and right, the second one started 23 s in |
| `redwater_loop` | Redwater: hot wind in the canyon, sand on the move, an old mine that creaks. | 1 | yes | 60.0 s | -38 | 1 | - | - | Instead of beach_loop on the second map, with the same rules |
| `dam_loop` | The giant dam: a cold lake in autumn, wind in the birches, leaves on concrete, a crow. Far below something drips. | 1 | yes | 60.0 s | -38 | 1 | - | - | Instead of beach_loop on the third map, with the same rules. When the lake is empty, use it at half volume |
| `place_corn_loop` | The corn field: a warm wind in dry leaves, crickets, a weather vane, a cow with nothing to do. | 1 | yes | 60.0 s | -38 | 1 | - | - | Instead of beach_loop on the corn field and in Short Cut, with the same rules |
| `place_airport_loop` | The airport: air conditioning, small wheels on tiles, planes that leave without you, and a voice nobody understands. | 1 | yes | 60.0 s | -38 | 1 | - | - | Instead of beach_loop on the airport and in Final Boarding Call, with the same rules |
| `place_ski_loop` | The ski valley: thin cold wind, a chairlift that ticks over its pylons, cowbells far below. | 1 | yes | 60.0 s | -38 | 1 | - | - | Instead of beach_loop on the ski valley and in Black Run, with the same rules |
| `place_moon_loop` | Moon Beach: the big quiet, somebody breathing in a goldfish bowl, a radio that beeps, and cheese that settles. | 1 | yes | 60.0 s | -38 | 1 | - | - | Instead of beach_loop on the moon, with the same rules |
| `place_park_loop` | Lunatic Park: a carousel organ that never stops, a roller coaster with people on it, a shooting gallery, and a generator behind a tent. | 1 | yes | 60.0 s | -38 | 1 | - | - | Instead of beach_loop on Lunatic Park, with the same rules |
| `place_city_loop` | Rush Hour: engines that have been idling since 1987, horns two streets away, a crossing that ticks for the blind, a saxophone in a window, and pigeons. | 1 | yes | 60.0 s | -38 | 1 | - | - | Instead of beach_loop on Rush Hour, with the same rules |
| `place_nap_loop` | The Big Nap: a whole country breathes in and out, a clock that isn't in a hurry, somebody far away turns over, and once in a while a musical box loses its place. | 1 | yes | 60.0 s | -39 | 1 | - | - | Instead of beach_loop on The Big Nap, with the same rules |

### Tower Defense

| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| `tide_wave_go` **!** | A wave is coming: two beats on a bucket, and a toy trumpet that isn't afraid of anything. | 7 | no | 0.8 s | -17.5 | 1 | 500 ms | - | Instead of wave_start, once a wave |
| `tide_wave_done` **!** | The beach is clear: a small run on the marimba, and a few people who never doubted it. | 7 | no | 1.2 s | -18.5 | 1 | 800 ms | - | Instead of wave_clear, once a wave |
| `tide_wakes` | A tower wakes up: a yawn, and it stands straight again. | 6 | no | 0.7 s | -21 | 1 | 200 ms | ±4% | Instead of tower_repair_done after a lullaby. Several at once are normal |
| `tide_level` **!** | Your hired driver reaches a new level, or somebody new sits down in the workshop. | 5 | no | 1.2 s | -18.5 | 1 | 1000 ms | - | Instead of loot_rare |
| `tide_bargain` **!** | Three prizes and three curses are on the table: a paper, three notes that promise a lot, and then a key turns or somebody says aha. | 4 | no | 1.6 s | -19 | 1 | 1500 ms | - | When the bargains after the last wave open |
| `tide_curse` **!** | You take a prize, and the curse that comes with it says what it is. One for each of the fifteen, in the order of Tide::Hexes. | 15 | no | 1.1 s | -18.5 | 1 | 1500 ms | - | Union rules, sea fog, raincoats, rubber boots, helmets, strong coffee, beach rent, good glue, prima donna, kite fever, cardboard season, tin hats, lazy day, stowaways, downhill |
| `tide_far` **!** | Something happens on one of the eleven newer islands. One for each, in the order of Tide::Happens from FreeRide on. | 11 | no | 1.7 s | -18 | 1 | 1500 ms | - | Free rides, the whale, happy hour, power cut, low clouds, flea market, black ice, full beam, closing sale, crop circles, lemonade |
| `tide_turn_go` | The turntable under your towers starts to turn: a lever, old gears, and a bit of barrel organ. | 3 | no | 1.1 s | -20 | 1 | 600 ms | - | Instead of TireTank, once a turn |
| `tide_turn_stop` | The turntable stops, a bit too far, and a bit back. | 3 | no | 0.7 s | -20.5 | 1 | 600 ms | - | Instead of CastleBoing, once a turn |
| `tide_tidy` | The junk is gone and the place is yours: a broom, a last tin, and two notes that are proud of it. | 4 | no | 1.6 s | -19 | 1 | 1000 ms | - | Instead of KickerGold |
| `tide_plug` | A tower gets its cable: the plug goes in, and something behind the wall begins to hum. | 4 | no | 0.6 s | -20.5 | 1 | 150 ms | ±3% | When one more tower has power on Extension Cord Island |
| `tide_floe_crack` **!** | The red floe has a crack. It won't be here tomorrow. | 3 | no | 1.5 s | -18.5 | 1 | 1500 ms | - | Instead of TowerAlarm, one wave ahead |
| `tide_floe_off` **!** | The floe breaks off and sails away with everything you built. It waves, in its way. | 3 | no | 2.1 s | -18 | 1 | 1500 ms | - | Instead of WhaleFall and KingWaveBreaks |
| `tide_half_price` | One kind of tower is half price this wave: a price tag, a stamp, and a small till. | 5 | no | 0.7 s | -20.5 | 1 | 1500 ms | - | Instead of NorbertBell, once a wave on that island. Five versions, since it comes so often |
| `tide_ring_bursts` **!** | One of the rubber rings around the giant bursts. It was under a lot of pressure. | 6 | no | 0.8 s | -17 | 1 | 200 ms | ±3% | Instead of balloon_pops and strike_sign. Many times a game |
| `tide_giant_drinks` **!** | The giant puts his mouth to your tank and drinks. He doesn't use a straw. | 4 | no | 1.8 s | -18 | 1 | 500 ms | - | Instead of whirlpool_gulp |
| `tide_tier` **!** | A tier of the giant is done, and the next one is bigger. Each of the five is one step higher. | 5 | no | 1.8 s | -17 | 1 | 2000 ms | - | Version 1 is the first tier, version 5 the last one |
| `tide_medal` **!** | A medal for the time trial: it is put around your neck, and it is heavier than it looks. | 3 | no | 1.8 s | -17.5 | 1 | 3000 ms | - | Version 1 is bronze, 2 silver, 3 gold |
| `tide_pair` | These two towers would fit together: two looks, and a hum that can't wait. | 4 | no | 1.0 s | -21 | 1 | 300 ms | - | When the merge page opens and there is somebody to merge with |
| `tide_journey_go` **!** | The journey begins: the ferry blows its horn, the engine wakes up, and a gull comes along without a ticket. | 3 | no | 2.4 s | -18 | 1 | 1500 ms | - | Once a journey, instead of ui_select |
| `tide_ashore` | The ferry lands: the engine slows down, it bumps into the jetty, and the ramp falls. | 4 | no | 1.5 s | -19 | 1 | 1000 ms | - | Every time an island of the journey begins, instead of ui_select |
| `tide_shop` | A shop on the way: the bell over the door, and somebody behind the counter who was asleep until now. | 3 | no | 1.0 s | -19.5 | 1 | 800 ms | - | When the road leads to the corner shop, instead of ui_select |
| `tide_garage` | The garage on the way: a shutter rattles up, and a wrench falls down. | 3 | no | 1.1 s | -19.5 | 1 | 800 ms | - | When the road leads to the garage, instead of ui_select |
| `tide_event` | Something happens on the way: a card turns over, and it asks you something. | 4 | no | 1.2 s | -19.5 | 1 | 800 ms | - | When the road leads to an event, instead of ui_select |
| `tide_luck` | Your answer went well: it falls into place, and somebody is glad for you. | 4 | no | 1.5 s | -18.5 | 1 | 800 ms | - | A good end of an event, instead of unlock_new |
| `tide_mishap` | Your answer went badly: it slides, it falls over, and it says so. | 4 | no | 1.1 s | -18.5 | 1 | 800 ms | - | A bad end of an event, instead of ui_denied |
| `tide_buys` | Something from the shop is yours: a till, a paper bag, and no returns. | 4 | no | 0.6 s | -20 | 1 | 250 ms | - | In the corner shop of the journey, instead of loot_open |
| `tide_mends` | The garage is done with it. Version 1 is for the tank: tape and a fresh bucket of water. Version 2 is for the driver: a whistle and two laps. | 2, Mend | no | 1.4 s | -19 | 1 | 500 ms | - | In the garage of the journey, instead of loot_open |
| `tide_journey_won` **!** | The whole journey is won: the king bows, a brass band that missed every rehearsal plays, and all islands cheer. | 1 | no | 4.3 s | -16.5 | 1 | 4000 ms | - | Once a journey at most, instead of unlock_new |
| `tide_fork` | Twin Tanks: now the other tank is the fuller one. Water slops from side to side, and the big arrow swings round. | 4 | no | 0.9 s | -21 | 1 | 2500 ms | - | When the crowd changes its mind, at most every 2.5 seconds |
| `tide_talent_throw` | A talent flies at a surfer: a small spinning whoosh. | 6 | no | 0.3 s | -25 | 1 | 220 ms | ±5% | Under the driver's shot |
| `tide_talent_slam` | A talent slams down where the car has rammed somebody: a heavy bag with something in it. | 6 | no | 0.3 s | -24 | 1 | 250 ms | ±5% | Under the ram |
| `tide_talent_crate` | A talent jumps out of a crate: a lid, a spring, and two notes. | 4 | no | 0.6 s | -22.5 | 1 | 400 ms | ±3% | Under the crate |
| `tide_talent_grow` | A talent grows huge above the car and drops: air goes in, and the ground says ouch a second later. | 4 | no | 1.6 s | -20.5 | 1 | 800 ms | ±3% | Under the driver's trick. The hit is 1.05 s in, like the picture |
| `tide_talent_help` | The parked car helps the towers around it: two soft notes, like a hand on a shoulder. | 4 | no | 0.7 s | -25 | 1 | 1500 ms | ±2% | When the car stands still next to a tower |
| `tide_talent_pays` | A talent pays extra: a few coins on a saucer. | 5 | no | 0.3 s | -23.5 | 1 | 400 ms | ±3% | When Kevin's coffee run gets something out of a crate |

## Music

| Name | What it's for | Loop | Length | Loudness | Tempo and key | Notes |
|---|---|---|---:|---:|---|---|
| `music_battle_1_groove` | Battle, layer 1: bass, muted guitar, soft drums. On from the start of a wave. | yes | 72.0 s | -25.0 | 160, E minor | 48 bars. Start all five layers on the same sample |
| `music_battle_2_drive` | Battle, layer 2: the full surf beat, ringing chords, claps. | yes | 72.0 s | -23.0 | 160, E minor | On when the fight gets going |
| `music_battle_3_tune` | Battle, layer 3: the guitar tune. | yes | 72.0 s | -23.5 | 160, E minor | On when it gets busy |
| `music_battle_4_wild` | Battle, layer 4: fast picking, organ, rolling toms. | yes | 72.0 s | -25.5 | 160, E minor | On for the wildest part and the last rush |
| `music_battle_5_boss` | Battle, extra layer while a boss is there: shell horns, giant drums, a grumpy choir. | yes | 72.0 s | -24.0 | 160, E minor | Runs along silently from the start, like the others. On with the bar after the entrance, off over 3 s when the boss is beaten. Keep layers 1 to 3 on |
| `music_redwater_1_groove` | Redwater, layer 1: a galloping bass, coconut hooves, a jaw harp. | yes | 72.0 s | -25.0 | 160, E with an F | Same rules as music_battle_1_groove, only on the second map |
| `music_redwater_2_drive` | Redwater, layer 2: drums like a small steam train, ringing chords, claps. | yes | 72.0 s | -23.0 | 160, E with an F | Like music_battle_2_drive |
| `music_redwater_3_tune` | Redwater, layer 3: the guitar, and somebody whistling. | yes | 72.0 s | -23.5 | 160, E with an F | Like music_battle_3_tune |
| `music_redwater_4_wild` | Redwater, layer 4: fast picking, organ, castanets. | yes | 72.0 s | -25.5 | 160, E with an F | Like music_battle_4_wild |
| `music_redwater_5_boss` | Redwater, extra layer while a boss is there: shell horns, giant drums, an anvil, the grumpy choir. | yes | 72.0 s | -24.0 | 160, E with an F | Like music_battle_5_boss |
| `music_dam_1_groove` | The giant dam, layer 1: a bass walking down the stairs, a harpsichord made of guitar strings, and drops falling in a concrete hall. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove, only on the third map |
| `music_dam_2_drive` | The giant dam, layer 2: the surf beat with a guard of honour, kettle drums, polite applause. | yes | 72.0 s | -23.0 | 160, E minor | Like music_battle_2_drive |
| `music_dam_3_tune` | The giant dam, layer 3: a tune that struts. In the middle the title theme peeks through, with two recorders. | yes | 72.0 s | -23.5 | 160, E minor | Like music_battle_3_tune |
| `music_dam_4_wild` | The giant dam, layer 4: the harpsichord goes wild, organ, rolling toms. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_dam_5_boss` | The giant dam, extra layer while a boss is there: shell horns, big kettle drums, and a court that says 'aah' because it has to. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss. For King Kelvin it stays on until he falls |
| `music_battle_b_1_groove` | The coast's second piece, layer 1: a riff that jumps, hand drums, a vibraphone looking out to sea. | yes | 72.0 s | -25.0 | 160, E minor | 48 bars, exactly like music_battle_1_groove. For every second wave, and when the first piece is through |
| `music_battle_b_2_drive` | The coast's second piece, layer 2: everything on the toms, ringing chords, claps. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_battle_b_3_tune` | The coast's second piece, layer 3: two guitars, and in the chorus they sing together. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_battle_b_4_wild` | The coast's second piece, layer 4: fast picking, organ, rolling toms. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_battle_b_5_boss` | The coast's second piece, extra layer while a boss is there: shell horns, giant drums, a grumpy choir. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_redwater_b_1_groove` | Redwater's second piece, layer 1: a slow swagger, coconut hooves, a rattlesnake, a jaw harp. | yes | 72.0 s | -25.0 | 160, E with an F | 48 bars, exactly like music_redwater_1_groove. For every second wave, and when the first piece is through |
| `music_redwater_b_2_drive` | Redwater's second piece, layer 2: half as fast, although the clock says otherwise. | yes | 72.0 s | -23.0 | 160, E with an F | Same rules as music_redwater_2_drive |
| `music_redwater_b_3_tune` | Redwater's second piece, layer 3: skeletons on the xylophone, and somebody whistling. | yes | 72.0 s | -23.5 | 160, E with an F | Same rules as music_redwater_3_tune |
| `music_redwater_b_4_wild` | Redwater's second piece, layer 4: fast picking, a marimba, organ. | yes | 72.0 s | -25.5 | 160, E with an F | Same rules as music_redwater_4_wild |
| `music_redwater_b_5_boss` | Redwater's second piece, extra layer while a boss is there: shell horns, giant drums, an anvil, the grumpy choir. | yes | 72.0 s | -24.0 | 160, E with an F | Same rules as music_redwater_5_boss |
| `music_dam_b_1_groove` | The giant dam's second piece, layer 1: a polka bass, a harpsichord made of guitar strings, drops in a concrete hall. | yes | 72.0 s | -25.0 | 160, E minor | 48 bars, exactly like music_dam_1_groove. For every second wave, and when the first piece is through |
| `music_dam_b_2_drive` | The giant dam's second piece, layer 2: oom, pah, kettle drums, polite applause. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_dam_2_drive |
| `music_dam_b_3_tune` | The giant dam's second piece, layer 3: two recorders and a guitar. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_dam_3_tune |
| `music_dam_b_4_wild` | The giant dam's second piece, layer 4: the harpsichord goes wild, organ, rolling toms. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_dam_4_wild |
| `music_dam_b_5_boss` | The giant dam's second piece, extra layer while a boss is there: shell horns, big kettle drums and the grumpy choir. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_dam_5_boss |
| `music_ship_1_groove` | The cruise ship, layer 1: a calypso bass, steel pans, hand drums and the ship's horn. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove, only on this map |
| `music_ship_2_drive` | The cruise ship, layer 2: a surf beat with four on the floor, a cowbell, claps. | yes | 72.0 s | -23.0 | 160, G major | Like music_battle_2_drive |
| `music_ship_3_tune` | The cruise ship, layer 3: the tune on a steel pan, its long notes rolled. | yes | 72.0 s | -23.5 | 160, G major | Like music_battle_3_tune |
| `music_ship_4_wild` | The cruise ship, layer 4: fast steel pans, trumpets, rolling toms. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_4_wild |
| `music_ship_5_boss` | The cruise ship, extra layer while a boss is there: ship's horns, giant drums, pots from the kitchen and its crew. | yes | 72.0 s | -24.0 | 160, G major | Like music_battle_5_boss |
| `music_ship_b_1_groove` | The cruise ship's second piece, layer 1: a mambo: marimba, hand drums, a gourd and the bosun's pipe. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove. For every second wave |
| `music_ship_b_2_drive` | The cruise ship's second piece, layer 2: timbales, a cowbell, short trumpets. | yes | 72.0 s | -23.0 | 160, E minor | Like music_battle_2_drive |
| `music_ship_b_3_tune` | The cruise ship's second piece, layer 3: a trumpet behind a plunger, open in the chorus. | yes | 72.0 s | -23.5 | 160, E minor | Like music_battle_3_tune |
| `music_ship_b_4_wild` | The cruise ship's second piece, layer 4: a fast marimba, trumpets, timbales. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_ship_b_5_boss` | The cruise ship's second piece, extra layer while a boss is there: ship's horns, low trumpets, giant drums and the ship's bell. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss |
| `music_ship_new_1_groove` | The cruise ship's new song, layer 1: a calypso with bass and drums. | yes | 72.0 s | -25.7 | 160, G major, with an F natural | Made with Google's Flow Music. Plays instead of music_ship_1_groove. Leave the levels of all five as they are |
| `music_ship_new_2_drive` | The cruise ship's new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -28.5 | 160, G major, with an F natural | Like music_battle_2_drive |
| `music_ship_new_3_tune` | The cruise ship's new song, layer 3: the tune. | yes | 72.0 s | -24.3 | 160, G major, with an F natural | Like music_battle_3_tune |
| `music_ship_new_4_wild` | The cruise ship's new song, layer 4: for the wildest part. | yes | 72.0 s | -27.2 | 160, G major, with an F natural | Like music_battle_4_wild |
| `music_ship_new_5_boss` | The cruise ship's new song, extra layer while a boss is there: a part of its own, with more danger. | yes | 72.0 s | -22.9 | 160, G major, with an F natural | Like music_battle_5_boss |
| `music_ship_b_new_1_groove` | The cruise ship's second new song, layer 1: a mambo with bass and drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with Google's Flow Music. Plays instead of music_ship_b_1_groove. Leave the levels of all five as they are |
| `music_ship_b_new_2_drive` | The cruise ship's second new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -27.1 | 160, E minor | Like music_battle_2_drive |
| `music_ship_b_new_3_tune` | The cruise ship's second new song, layer 3: the tune. | yes | 72.0 s | -25.3 | 160, E minor | Like music_battle_3_tune |
| `music_ship_b_new_4_wild` | The cruise ship's second new song, layer 4: for the wildest part. | yes | 72.0 s | -27.3 | 160, E minor | Like music_battle_4_wild |
| `music_ship_b_new_5_boss` | The cruise ship's second new song, extra layer while a boss is there. It's the same file as music_ship_b_5_boss, made with code. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss |
| `music_battle_new_1_groove` | The coast's new song, layer 1: bass and drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with Google's Flow Music, like layers 2, 3 and 5. Plays instead of music_battle_1_groove. Leave the levels as they are |
| `music_battle_new_2_drive` | The coast's new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -27.2 | 160, E minor | Like music_battle_2_drive |
| `music_battle_new_3_tune` | The coast's new song, layer 3: the tune. | yes | 72.0 s | -27.4 | 160, E minor | Like music_battle_3_tune |
| `music_battle_new_4_wild` | The coast's new song, layer 4: for the wildest part. It's the same file as music_battle_4_wild, made with code. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_battle_new_5_boss` | The coast's new song, extra layer while a boss is there: a part of its own, with more danger. | yes | 72.0 s | -22.3 | 160, E minor | Like music_battle_5_boss |
| `music_battle_b_new_1_groove` | The coast's second new song, layer 1: bass and drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with Google's Flow Music, like layers 2, 3 and 5. Plays instead of music_battle_b_1_groove. Leave the levels as they are |
| `music_battle_b_new_2_drive` | The coast's second new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -30.6 | 160, E minor | Like music_battle_2_drive |
| `music_battle_b_new_3_tune` | The coast's second new song, layer 3: the tune. | yes | 72.0 s | -25.8 | 160, E minor | Like music_battle_3_tune |
| `music_battle_b_new_4_wild` | The coast's second new song, layer 4: for the wildest part. It's the same file as music_battle_b_4_wild, made with code. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_battle_b_new_5_boss` | The coast's second new song, extra layer while a boss is there: a part of its own, with more danger. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_5_boss |
| `music_redwater_new_1_groove` | Redwater's new song, layer 1: bass and drums. | yes | 72.0 s | -26.2 | 160, E with an F | Made with Google's Flow Music, like layers 2, 3 and 5. Plays instead of music_redwater_1_groove. Leave the levels as they are |
| `music_redwater_new_2_drive` | Redwater's new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -28.7 | 160, E with an F | Like music_battle_2_drive |
| `music_redwater_new_3_tune` | Redwater's new song, layer 3: the tune. | yes | 72.0 s | -26.3 | 160, E with an F | Like music_battle_3_tune |
| `music_redwater_new_4_wild` | Redwater's new song, layer 4: for the wildest part. It's the wild layer of music_redwater, made with code. | yes | 72.0 s | -25.5 | 160, E with an F | Like music_battle_4_wild |
| `music_redwater_new_5_boss` | Redwater's new song, extra layer while a boss is there: a part of its own, with more danger. | yes | 72.0 s | -21.8 | 160, E with an F | Like music_battle_5_boss |
| `music_redwater_b_new_1_groove` | Redwater's second new song, layer 1: bass and drums. | yes | 72.0 s | -25.0 | 160, E with an F | Made with Google's Flow Music, like layers 2, 3 and 5. Plays instead of music_redwater_b_1_groove. Leave the levels as they are |
| `music_redwater_b_new_2_drive` | Redwater's second new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -27.9 | 160, E with an F | Like music_battle_2_drive |
| `music_redwater_b_new_3_tune` | Redwater's second new song, layer 3: the tune. | yes | 72.0 s | -29.2 | 160, E with an F | Like music_battle_3_tune |
| `music_redwater_b_new_4_wild` | Redwater's second new song, layer 4: for the wildest part. It's the wild layer of music_redwater_b, made with code. | yes | 72.0 s | -25.5 | 160, E with an F | Like music_battle_4_wild |
| `music_redwater_b_new_5_boss` | Redwater's second new song, extra layer while a boss is there: a part of its own, with more danger. | yes | 72.0 s | -22.5 | 160, E with an F | Like music_battle_5_boss |
| `music_dam_new_1_groove` | The giant dam's new song, layer 1: bass and drums. | yes | 72.0 s | -25.3 | 160, E minor | Made with Google's Flow Music, like layers 2, 3 and 5. Plays instead of music_dam_1_groove. Leave the levels as they are |
| `music_dam_new_2_drive` | The giant dam's new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -29.9 | 160, E minor | Like music_battle_2_drive |
| `music_dam_new_3_tune` | The giant dam's new song, layer 3: the tune. | yes | 72.0 s | -26.5 | 160, E minor | Like music_battle_3_tune |
| `music_dam_new_4_wild` | The giant dam's new song, layer 4: for the wildest part. It's the wild layer of music_dam, made with code. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_dam_new_5_boss` | The giant dam's new song, extra layer while a boss is there: a part of its own, with more danger. | yes | 72.0 s | -22.7 | 160, E minor | Like music_battle_5_boss |
| `music_dam_b_new_1_groove` | The giant dam's second new song, layer 1: bass and drums. | yes | 72.0 s | -27.1 | 160, E minor | Made with Google's Flow Music, like layers 2, 3 and 5. Plays instead of music_dam_b_1_groove. Leave the levels as they are |
| `music_dam_b_new_2_drive` | The giant dam's second new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -30.8 | 160, E minor | Like music_battle_2_drive |
| `music_dam_b_new_3_tune` | The giant dam's second new song, layer 3: the tune. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_3_tune |
| `music_dam_b_new_4_wild` | The giant dam's second new song, layer 4: for the wildest part. It's the wild layer of music_dam_b, made with code. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_dam_b_new_5_boss` | The giant dam's second new song, extra layer while a boss is there: a part of its own, with more danger. | yes | 72.0 s | -21.8 | 160, E minor | Like music_battle_5_boss |
| `music_corn_new_1_groove` | The corn field's new song, layer 1: bass and drums. | yes | 72.0 s | -25.6 | 160, G major | Made with Google's Flow Music, like layers 2 and 3. Plays instead of music_corn_1_groove. Leave the levels as they are |
| `music_corn_new_2_drive` | The corn field's new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -31.4 | 160, G major | Like music_battle_2_drive |
| `music_corn_new_3_tune` | The corn field's new song, layer 3: the tune. | yes | 72.0 s | -26.0 | 160, G major | Like music_battle_3_tune |
| `music_corn_new_4_wild` | The corn field's new song, layer 4: for the wildest part. It's the wild layer of music_corn, made with code. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_4_wild |
| `music_corn_new_5_boss` | The corn field's new song, extra layer while a boss is there. It's the boss layer of music_corn, made with code. | yes | 72.0 s | -24.0 | 160, G major | Like music_battle_5_boss |
| `music_corn_b_new_1_groove` | The corn field's second new song, layer 1: bass and drums. | yes | 72.0 s | -25.6 | 160, E minor | Made with Google's Flow Music, like layers 2 and 3. Plays instead of music_corn_b_1_groove. Leave the levels as they are |
| `music_corn_b_new_2_drive` | The corn field's second new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -28.7 | 160, E minor | Like music_battle_2_drive |
| `music_corn_b_new_3_tune` | The corn field's second new song, layer 3: the tune. | yes | 72.0 s | -27.1 | 160, E minor | Like music_battle_3_tune |
| `music_corn_b_new_4_wild` | The corn field's second new song, layer 4: for the wildest part. It's the wild layer of music_corn_b, made with code. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_corn_b_new_5_boss` | The corn field's second new song, extra layer while a boss is there. It's the boss layer of music_corn_b, made with code. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss |
| `music_airport_new_1_groove` | The airport's new song, layer 1: bass and drums. | yes | 72.0 s | -26.9 | 160, G major | Made with Google's Flow Music, like layers 2 and 3. Plays instead of music_airport_1_groove. Leave the levels as they are |
| `music_airport_new_2_drive` | The airport's new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -30.4 | 160, G major | Like music_battle_2_drive |
| `music_airport_new_3_tune` | The airport's new song, layer 3: the tune. | yes | 72.0 s | -26.0 | 160, G major | Like music_battle_3_tune |
| `music_airport_new_4_wild` | The airport's new song, layer 4: for the wildest part. It's the wild layer of music_airport, made with code. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_4_wild |
| `music_airport_new_5_boss` | The airport's new song, extra layer while a boss is there. It's the boss layer of music_airport, made with code. | yes | 72.0 s | -24.0 | 160, G major | Like music_battle_5_boss |
| `music_airport_b_new_1_groove` | The airport's second new song, layer 1: bass and drums. | yes | 72.0 s | -26.1 | 160, E minor | Made with Google's Flow Music, like layers 2 and 3. Plays instead of music_airport_b_1_groove. Leave the levels as they are |
| `music_airport_b_new_2_drive` | The airport's second new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -30.5 | 160, E minor | Like music_battle_2_drive |
| `music_airport_b_new_3_tune` | The airport's second new song, layer 3: the tune. | yes | 72.0 s | -26.2 | 160, E minor | Like music_battle_3_tune |
| `music_airport_b_new_4_wild` | The airport's second new song, layer 4: for the wildest part. It's the wild layer of music_airport_b, made with code. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_airport_b_new_5_boss` | The airport's second new song, extra layer while a boss is there. It's the boss layer of music_airport_b, made with code. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss |
| `music_ski_new_1_groove` | The ski valley's new song, layer 1: bass and drums. | yes | 72.0 s | -26.0 | 160, G major | Made with Google's Flow Music, like layers 2 and 3. Plays instead of music_ski_1_groove. Leave the levels as they are |
| `music_ski_new_2_drive` | The ski valley's new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -29.0 | 160, G major | Like music_battle_2_drive |
| `music_ski_new_3_tune` | The ski valley's new song, layer 3: the tune. | yes | 72.0 s | -26.5 | 160, G major | Like music_battle_3_tune |
| `music_ski_new_4_wild` | The ski valley's new song, layer 4: for the wildest part. It's the wild layer of music_ski, made with code. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_4_wild |
| `music_ski_new_5_boss` | The ski valley's new song, extra layer while a boss is there. It's the boss layer of music_ski, made with code. | yes | 72.0 s | -24.0 | 160, G major | Like music_battle_5_boss |
| `music_ski_b_new_1_groove` | The ski valley's second new song, layer 1: bass and drums. | yes | 72.0 s | -26.4 | 160, E minor | Made with Google's Flow Music, like layers 2 and 3. Plays instead of music_ski_b_1_groove. Leave the levels as they are |
| `music_ski_b_new_2_drive` | The ski valley's second new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -31.0 | 160, E minor | Like music_battle_2_drive |
| `music_ski_b_new_3_tune` | The ski valley's second new song, layer 3: the tune. | yes | 72.0 s | -26.7 | 160, E minor | Like music_battle_3_tune |
| `music_ski_b_new_4_wild` | The ski valley's second new song, layer 4: for the wildest part. It's the wild layer of music_ski_b, made with code. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_ski_b_new_5_boss` | The ski valley's second new song, extra layer while a boss is there. It's the boss layer of music_ski_b, made with code. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss |
| `music_moon_b_new_1_groove` | The moon's second piece, the new song, layer 1: bass and drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with Google's Flow Music, like layers 2 and 3. Plays instead of music_moon_b_1_groove. Leave the levels as they are |
| `music_moon_b_new_2_drive` | The moon's second piece, the new song, layer 2: more of the same drums. Layers 1 and 2 share them. | yes | 72.0 s | -23.4 | 160, E minor | Like music_battle_2_drive |
| `music_moon_b_new_3_tune` | The moon's second piece, the new song, layer 3: the tune. | yes | 72.0 s | -34.1 | 160, E minor | Like music_battle_3_tune |
| `music_moon_b_new_4_wild` | The moon's second piece, the new song, layer 4: for the wildest part. It's the wild layer of music_moon_b, made with code. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_moon_b_new_5_boss` | The moon's second piece, the new song, extra layer while a boss is there. It's the boss layer of music_moon_b, made with code. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss |
| `music_corn_1_groove` | The corn field, layer 1: a banjo, a jug, a washboard, and a cow who answers in the breaks. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove, only on this map |
| `music_corn_2_drive` | The corn field, layer 2: brushes like a late train, claps, a fiddle on the offbeat. | yes | 72.0 s | -23.0 | 160, G major | Like music_battle_2_drive |
| `music_corn_3_tune` | The corn field, layer 3: the tune on a fiddle, with the banjo below and a harmonica in the chorus. | yes | 72.0 s | -23.5 | 160, G major | Like music_battle_3_tune |
| `music_corn_4_wild` | The corn field, layer 4: a banjo at full speed, two fiddles, a cowbell and one yee-haw. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_4_wild |
| `music_corn_5_boss` | The corn field, extra layer while a boss is there: shell horns, giant drums, a fiddle drone, and the whole hen house. | yes | 72.0 s | -24.0 | 160, G major | Like music_battle_5_boss |
| `music_corn_b_1_groove` | The corn field's second piece, layer 1: a slow stomp: banjo answers, a jug, a washboard. | yes | 72.0 s | -25.0 | 160, E minor, with a C sharp | Same rules as music_battle_1_groove. For every second wave |
| `music_corn_b_2_drive` | The corn field's second piece, layer 2: half as fast, although the clock says otherwise, with boots and claps. | yes | 72.0 s | -23.0 | 160, E minor, with a C sharp | Like music_battle_2_drive |
| `music_corn_b_3_tune` | The corn field's second piece, layer 3: a harmonica that bends its notes, with a fiddle in the chorus. | yes | 72.0 s | -23.5 | 160, E minor, with a C sharp | Like music_battle_3_tune |
| `music_corn_b_4_wild` | The corn field's second piece, layer 4: a banjo at full speed, fiddles, rolling toms. | yes | 72.0 s | -25.5 | 160, E minor, with a C sharp | Like music_battle_4_wild |
| `music_corn_b_5_boss` | The corn field's second piece, extra layer while a boss is there: shell horns, giant drums, a jug, a fiddle drone and hens. | yes | 72.0 s | -24.0 | 160, E minor, with a C sharp | Like music_battle_5_boss |
| `music_airport_1_groove` | The airport, layer 1: a bossa nova: nylon guitar, vibraphone, the gate chime, and an announcement nobody understands. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove, only on this map |
| `music_airport_2_drive` | The airport, layer 2: a light beat on the ride cymbal, hand drums, and a jet behind the window. | yes | 72.0 s | -23.0 | 160, G major | Like music_battle_2_drive |
| `music_airport_3_tune` | The airport, layer 3: the tune on a flute, with a voice going doo in the chorus. | yes | 72.0 s | -23.5 | 160, G major | Like music_battle_3_tune |
| `music_airport_4_wild` | The airport, layer 4: a fast vibraphone, organ, passport stamps. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_4_wild |
| `music_airport_5_boss` | The airport, extra layer while a boss is there: low trumpets, kettle drums, a sighing queue, the chime in a bad mood, and a trolley. | yes | 72.0 s | -24.0 | 160, G major | Like music_battle_5_boss |
| `music_airport_b_1_groove` | The airport's second piece, layer 1: a samba: nylon guitar, shaker, two voices going ba, passport stamps. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove. For every second wave |
| `music_airport_b_2_drive` | The airport's second piece, layer 2: a samba on the snare, two bells, a whistle in the breaks. | yes | 72.0 s | -23.0 | 160, E minor | Like music_battle_2_drive |
| `music_airport_b_3_tune` | The airport's second piece, layer 3: two elegant singers and a flute. | yes | 72.0 s | -23.5 | 160, E minor | Like music_battle_3_tune |
| `music_airport_b_4_wild` | The airport's second piece, layer 4: fast organ, trumpets, timbales. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_airport_b_5_boss` | The airport's second piece, extra layer while a boss is there: low trumpets, kettle drums, a sighing queue, the chime in a bad mood. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss |
| `music_ski_1_groove` | The ski valley, layer 1: an accordion, cow bells, slapped leather trousers, an alphorn and a yodel with its echo. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove, only on this map |
| `music_ski_2_drive` | The ski valley, layer 2: stamping drums, clapping and slapping, a jug. | yes | 72.0 s | -23.0 | 160, G major | Like music_battle_2_drive |
| `music_ski_3_tune` | The ski valley, layer 3: the tune on an accordion, a yodel in the chorus, an alphorn in the break. | yes | 72.0 s | -23.5 | 160, G major | Like music_battle_3_tune |
| `music_ski_4_wild` | The ski valley, layer 4: a fast accordion, a glockenspiel, sleigh bells and a cheer. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_4_wild |
| `music_ski_5_boss` | The ski valley, extra layer while a boss is there: alphorns, kettle drums, a trumpet, and a clock whose cuckoo comes out on time. | yes | 72.0 s | -24.0 | 160, G major | Like music_battle_5_boss |
| `music_ski_b_1_groove` | The ski valley's second piece, layer 1: a galloping bass, sleigh bells, a glockenspiel, cow bells and wind. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove. For every second wave |
| `music_ski_b_2_drive` | The ski valley's second piece, layer 2: a gallop on the snare, trumpets, claps. | yes | 72.0 s | -23.0 | 160, E minor | Like music_battle_2_drive |
| `music_ski_b_3_tune` | The ski valley's second piece, layer 3: an accordion with a glockenspiel, trumpets and a yodel in the chorus. | yes | 72.0 s | -23.5 | 160, E minor | Like music_battle_3_tune |
| `music_ski_b_4_wild` | The ski valley's second piece, layer 4: a fast glockenspiel and accordion, and somebody who can't stop. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_4_wild |
| `music_ski_b_5_boss` | The ski valley's second piece, extra layer while a boss is there: alphorns with trumpets, kettle drums, a clock and its cuckoo. | yes | 72.0 s | -24.0 | 160, E minor | Like music_battle_5_boss |
| `music_moon_1_groove` | The moon, layer 1: half as fast: a rubber bass, satellites, a vibraphone, long jumps and breathing in a helmet. | yes | 72.0 s | -25.0 | 160, E minor, with a C sharp | Same rules as music_battle_1_groove, only on this map |
| `music_moon_2_drive` | The moon, layer 2: a slow beat that hangs in the air, ringing chords, a soft choir. | yes | 72.0 s | -23.0 | 160, E minor, with a C sharp | Like music_battle_2_drive |
| `music_moon_3_tune` | The moon, layer 3: the tune on a theremin, with a guitar below. | yes | 72.0 s | -23.5 | 160, E minor, with a C sharp | Like music_battle_3_tune |
| `music_moon_4_wild` | The moon, layer 4: fast bleeps, organ, toy lasers, rolling toms. | yes | 72.0 s | -25.5 | 160, E minor, with a C sharp | Like music_battle_4_wild |
| `music_moon_5_boss` | The moon, extra layer while a boss is there: a growling bass, giant drums, a theremin, and the stomach of a planet. | yes | 72.0 s | -24.0 | 160, E minor, with a C sharp | Like music_battle_5_boss |
| `music_moon_b_1_groove` | The moon's second piece, layer 1: low-gravity disco: a bass in octaves, soft bleeps, long jumps. | yes | 72.0 s | -25.0 | 160, E minor, with a C sharp | Same rules as music_battle_1_groove. For every second wave |
| `music_moon_b_2_drive` | The moon's second piece, layer 2: four on the floor, a small funk guitar, claps, a choir. | yes | 72.0 s | -23.0 | 160, E minor, with a C sharp | Like music_battle_2_drive |
| `music_moon_b_3_tune` | The moon's second piece, layer 3: the tune on a bleeping keyboard, a theremin in the chorus. | yes | 72.0 s | -23.5 | 160, E minor, with a C sharp | Like music_battle_3_tune |
| `music_moon_b_4_wild` | The moon's second piece, layer 4: fast bleeps, organ, rolling toms. | yes | 72.0 s | -25.5 | 160, E minor, with a C sharp | Like music_battle_4_wild |
| `music_moon_b_5_boss` | The moon's second piece, extra layer while a boss is there: a growling bass, giant drums, an alarm, a theremin and the stomach. | yes | 72.0 s | -24.0 | 160, E minor, with a C sharp | Like music_battle_5_boss |
| `music_tide_1_groove` | Tower Defense, the guard of the sandcastle, layer 1: a toy march with a tuba, an accordion, a small drum and hammers. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove |
| `music_tide_2_drive` | Tower Defense, the guard of the sandcastle, layer 2: a parade with bells, trombones and claps. | yes | 72.0 s | -23.0 | 160, G major | Same rules as music_battle_2_drive |
| `music_tide_3_tune` | Tower Defense, the guard of the sandcastle, layer 3: the tune on a trumpet, with a recorder and somebody whistling. | yes | 72.0 s | -23.5 | 160, G major | Same rules as music_battle_3_tune |
| `music_tide_4_wild` | Tower Defense, the guard of the sandcastle, layer 4: a fast marimba, trumpets, more hammers. | yes | 72.0 s | -25.5 | 160, G major | Same rules as music_battle_4_wild |
| `music_tide_5_boss` | Tower Defense, the guard of the sandcastle, extra layer while a boss is there: tubas, kettle drums, an anvil and a choir of guards. | yes | 72.0 s | -24.0 | 160, G major | Same rules as music_battle_5_boss |
| `music_tide_b_1_groove` | Tower Defense, the bucket brigade, layer 1: ska: an organ on the offbeat, a walking bass, a hammer and a solo on beach buckets. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_tide_b_2_drive` | Tower Defense, the bucket brigade, layer 2: four on the floor, a chopping guitar and trombones. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_tide_b_3_tune` | Tower Defense, the bucket brigade, layer 3: the tune on two trombones. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_tide_b_4_wild` | Tower Defense, the bucket brigade, layer 4: a fast organ, trumpets and a cowbell. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_tide_b_5_boss` | Tower Defense, the bucket brigade, extra layer while a boss is there: a low trombone that slides, a fiddle and a crew that shouts. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_tide_king_1_groove` | Tower Defense, the king dances. Only for waves with the king, layer 1: a tango with castanets, short fiddles and an accordion. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_tide_king_2_drive` | Tower Defense, the king dances. Only for waves with the king, layer 2: snare, kettle drums and trumpets. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_tide_king_3_tune` | Tower Defense, the king dances. Only for waves with the king, layer 3: the tune on an accordion, with a fiddle and a trumpet. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_tide_king_4_wild` | Tower Defense, the king dances. Only for waves with the king, layer 4: fast fiddles, a marimba and castanets. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_tide_king_5_boss` | Tower Defense, the king dances. Only for waves with the king, extra layer while a boss is there: trumpets, trombones and a court that has to sing. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_trip_1_groove` | Road Trip, windows down, layer 1: a running bass, a palm on the strings, a shaker and a car horn in the breaks. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove |
| `music_trip_2_drive` | Road Trip, windows down, layer 2: road rock with ringing guitars. | yes | 72.0 s | -23.0 | 160, G major | Same rules as music_battle_2_drive |
| `music_trip_3_tune` | Road Trip, windows down, layer 3: the tune on a bottle neck guitar, with a harmonica, and low horns that get twelve seconds for themselves. | yes | 72.0 s | -23.5 | 160, G major | Same rules as music_battle_3_tune |
| `music_trip_4_wild` | Road Trip, windows down, layer 4: an organ, a banjo and fast picking. | yes | 72.0 s | -25.5 | 160, G major | Same rules as music_battle_4_wild |
| `music_trip_5_boss` | Road Trip, windows down, extra layer while a boss is there: a truck's horn, trombones and a ratchet. | yes | 72.0 s | -24.0 | 160, G major | Same rules as music_battle_5_boss |
| `music_trip_b_1_groove` | Road Trip, the night shift, layer 1: disco with a rubber bass that answers the guitar, an electric piano and hand drums. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_trip_b_2_drive` | Road Trip, the night shift, layer 2: a few funk chords, claps and a fiddle section. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_trip_b_3_tune` | Road Trip, the night shift, layer 3: long notes on a slide guitar, and a voice in the bridge. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_trip_b_4_wild` | Road Trip, the night shift, layer 4: a clavinet and trumpets. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_trip_b_5_boss` | Road Trip, the night shift, extra layer while a boss is there: low trumpets, a siren and kettle drums. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_trip_last_1_groove` | Road Trip, the last exit. Only for the last boss, layer 1: a tunnel, slow kettle drums and a fast low guitar riff that never stops. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_trip_last_2_drive` | Road Trip, the last exit. Only for the last boss, layer 2: half as fast, with two loud guitars and a low double jab. In the last twelve seconds it runs. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_trip_last_3_tune` | Road Trip, the last exit. Only for the last boss, layer 3: the tune on a guitar with a trombone, a trumpet and a theremin in the bridge. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_trip_last_4_wild` | Road Trip, the last exit. Only for the last boss, layer 4: an organ, trumpets and rolling toms. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_trip_last_5_boss` | Road Trip, the last exit. Only for the last boss, extra layer while a boss is there: pushing trumpets and trombones, strings that climb, an anvil, a choir and drums at full speed. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_trip_coast_1_groove` | Road Trip's song for Sunburn Beach, layer 1: a ukulele, a shaker and hand drums. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove |
| `music_trip_coast_2_drive` | Road Trip's song for Sunburn Beach, layer 2: a surf beat with claves. | yes | 72.0 s | -23.0 | 160, G major | Same rules as music_battle_2_drive |
| `music_trip_coast_3_tune` | Road Trip's song for Sunburn Beach, layer 3: the tune on a steel pan, with a flute. | yes | 72.0 s | -23.5 | 160, G major | Same rules as music_battle_3_tune |
| `music_trip_coast_4_wild` | Road Trip's song for Sunburn Beach, layer 4: a marimba and trumpets. | yes | 72.0 s | -25.5 | 160, G major | Same rules as music_battle_4_wild |
| `music_trip_coast_5_boss` | Road Trip's song for Sunburn Beach, extra layer while a boss is there: shell horns and trombones. | yes | 72.0 s | -24.0 | 160, G major | Same rules as music_battle_5_boss |
| `music_trip_redwater_1_groove` | Road Trip's song for Redwater Canyon, layer 1: a galloping bass, coconut hooves and a jaw harp. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_trip_redwater_2_drive` | Road Trip's song for Redwater Canyon, layer 2: drums like a train and ringing chords. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_trip_redwater_3_tune` | Road Trip's song for Redwater Canyon, layer 3: the tune on a guitar with somebody whistling, a trumpet in the bridge. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_trip_redwater_4_wild` | Road Trip's song for Redwater Canyon, layer 4: a banjo, a marimba and castanets. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_trip_redwater_5_boss` | Road Trip's song for Redwater Canyon, extra layer while a boss is there: trombones, trumpets and a low choir. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_trip_dam_1_groove` | Road Trip's song for Spillway, layer 1: a pumping machine with gears that answers the drops. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_trip_dam_2_drive` | Road Trip's song for Spillway, layer 2: a heavy beat with a guitar and an anvil far away. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_trip_dam_3_tune` | Road Trip's song for Spillway, layer 3: falling drops play the tune, rise again with a recorder, and a marimba with a clavinet has a part of its own. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_trip_dam_4_wild` | Road Trip's song for Spillway, layer 4: a marimba and an organ. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_trip_dam_5_boss` | Road Trip's song for Spillway, extra layer while a boss is there: trumpets, kettle drums, a choir and a wall that gives way. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_trip_ship_1_groove` | Road Trip's song for All Aboard, layer 1: steel pans, hand drums, a gourd and the ship's horn. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove |
| `music_trip_ship_2_drive` | Road Trip's song for All Aboard, layer 2: timbales and short trumpets. | yes | 72.0 s | -23.0 | 160, G major | Same rules as music_battle_2_drive |
| `music_trip_ship_3_tune` | Road Trip's song for All Aboard, layer 3: the tune on a trumpet behind a plunger, open in the bridge. | yes | 72.0 s | -23.5 | 160, G major | Same rules as music_battle_3_tune |
| `music_trip_ship_4_wild` | Road Trip's song for All Aboard, layer 4: fast steel pans and a cowbell. | yes | 72.0 s | -25.5 | 160, G major | Same rules as music_battle_4_wild |
| `music_trip_ship_5_boss` | Road Trip's song for All Aboard, extra layer while a boss is there: the ship's horn, its bell and its crew. | yes | 72.0 s | -24.0 | 160, G major | Same rules as music_battle_5_boss |
| `music_trip_corn_1_groove` | Road Trip's song for Popcorn County, layer 1: a jug, a banjo, a washboard, a cow, and a fiddle that thinks it's one. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove |
| `music_trip_corn_2_drive` | Road Trip's song for Popcorn County, layer 2: brushes like a late train, a fiddle and claps. | yes | 72.0 s | -23.0 | 160, G major | Same rules as music_battle_2_drive |
| `music_trip_corn_3_tune` | Road Trip's song for Popcorn County, layer 3: the tune on banjo and fiddle, a harmonica in the bridge. | yes | 72.0 s | -23.5 | 160, G major | Same rules as music_battle_3_tune |
| `music_trip_corn_4_wild` | Road Trip's song for Popcorn County, layer 4: a banjo and a fiddle at full speed. | yes | 72.0 s | -25.5 | 160, G major | Same rules as music_battle_4_wild |
| `music_trip_corn_5_boss` | Road Trip's song for Popcorn County, extra layer while a boss is there: a tuba, trombones and a fiddle drone. | yes | 72.0 s | -24.0 | 160, G major | Same rules as music_battle_5_boss |
| `music_trip_airport_1_groove` | Road Trip's song for Last Call, layer 1: a bass that gathers speed on the runway, an electric piano and a turbine. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove |
| `music_trip_airport_2_drive` | Road Trip's song for Last Call, layer 2: a calm beat, a soft guitar and trombones, and at the end a snare that takes off. | yes | 72.0 s | -23.0 | 160, G major | Same rules as music_battle_2_drive |
| `music_trip_airport_3_tune` | Road Trip's song for Last Call, layer 3: the gate chimes play the tune, faster and higher, until it takes off into a long flute. | yes | 72.0 s | -23.5 | 160, G major | Same rules as music_battle_3_tune |
| `music_trip_airport_4_wild` | Road Trip's song for Last Call, layer 4: a vibraphone and an organ. | yes | 72.0 s | -25.5 | 160, G major | Same rules as music_battle_4_wild |
| `music_trip_airport_5_boss` | Road Trip's song for Last Call, extra layer while a boss is there: low trumpets, kettle drums and a jet. | yes | 72.0 s | -24.0 | 160, G major | Same rules as music_battle_5_boss |
| `music_trip_ski_1_groove` | Road Trip's song for Powder Pass, layer 1: a tuba, an accordion, sleigh bells, a yodel and a low horn that answers from across the valley. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove |
| `music_trip_ski_2_drive` | Road Trip's song for Powder Pass, layer 2: four on the floor, slapped leather trousers and cow bells. | yes | 72.0 s | -23.0 | 160, G major | Same rules as music_battle_2_drive |
| `music_trip_ski_3_tune` | Road Trip's song for Powder Pass, layer 3: the tune on an accordion with a glockenspiel. | yes | 72.0 s | -23.5 | 160, G major | Same rules as music_battle_3_tune |
| `music_trip_ski_4_wild` | Road Trip's song for Powder Pass, layer 4: a fast accordion and trumpets. | yes | 72.0 s | -25.5 | 160, G major | Same rules as music_battle_4_wild |
| `music_trip_ski_5_boss` | Road Trip's song for Powder Pass, extra layer while a boss is there: alphorns, kettle drums and a cuckoo clock. | yes | 72.0 s | -24.0 | 160, G major | Same rules as music_battle_5_boss |
| `music_trip_moon_1_groove` | Road Trip's song for Cheddar Moon, layer 1: a rubber bass, soft bleeps and long jumps. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_trip_moon_2_drive` | Road Trip's song for Cheddar Moon, layer 2: half as fast, with a choir. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_trip_moon_3_tune` | Road Trip's song for Cheddar Moon, layer 3: the tune on a theremin, a vibraphone in the bridge. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_trip_moon_4_wild` | Road Trip's song for Cheddar Moon, layer 4: bleeps, an organ and toms. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_trip_moon_5_boss` | Road Trip's song for Cheddar Moon, extra layer while a boss is there: trombones, trumpets and a theremin. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_trip_park_1_groove` | Road Trip's song for Lunatic Park, layer 1: a tuba, an accordion, the chain of the roller coaster and the people on it. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_trip_park_2_drive` | Road Trip's song for Lunatic Park, layer 2: a marching drum, trumpets and clapping. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_trip_park_3_tune` | Road Trip's song for Lunatic Park, layer 3: the tune on a carousel organ, an accordion in the bridge. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_trip_park_4_wild` | Road Trip's song for Lunatic Park, layer 4: a glockenspiel, a marimba and an organ. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_trip_park_5_boss` | Road Trip's song for Lunatic Park, extra layer while a boss is there: trombones, a tuba, a choir and a pinball bell. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_trip_city_1_groove` | Road Trip's song for Rush Hour, layer 1: a walking double bass, an electric piano, the indicator, and two drivers with a difference of opinion. | yes | 72.0 s | -25.0 | 160, E minor | Same rules as music_battle_1_groove |
| `music_trip_city_2_drive` | Road Trip's song for Rush Hour, layer 2: a ride cymbal, trumpets with a hat on, a guitar and a few claps. | yes | 72.0 s | -23.0 | 160, E minor | Same rules as music_battle_2_drive |
| `music_trip_city_3_tune` | Road Trip's song for Rush Hour, layer 3: the tune on a saxophone and a muted trumpet, a vibraphone in the bridge. | yes | 72.0 s | -23.5 | 160, E minor | Same rules as music_battle_3_tune |
| `music_trip_city_4_wild` | Road Trip's song for Rush Hour, layer 4: a vibraphone, brass and a cowbell. | yes | 72.0 s | -25.5 | 160, E minor | Same rules as music_battle_4_wild |
| `music_trip_city_5_boss` | Road Trip's song for Rush Hour, extra layer while a boss is there: trombones, a tuba, a lorry's horn and a policeman's whistle. | yes | 72.0 s | -24.0 | 160, E minor | Same rules as music_battle_5_boss |
| `music_trip_nap_1_groove` | Road Trip's song for The Big Nap, layer 1: a double bass, a nylon guitar, a musical box, and somebody who snores in time. | yes | 72.0 s | -25.0 | 160, G major | Same rules as music_battle_1_groove |
| `music_trip_nap_2_drive` | Road Trip's song for The Big Nap, layer 2: drums, a guitar, pillows and a choir that is half asleep. | yes | 72.0 s | -23.0 | 160, G major | Same rules as music_battle_2_drive |
| `music_trip_nap_3_tune` | Road Trip's song for The Big Nap, layer 3: the lullaby on a musical box, a flute, a fiddle in the bridge. | yes | 72.0 s | -23.5 | 160, G major | Same rules as music_battle_3_tune |
| `music_trip_nap_4_wild` | Road Trip's song for The Big Nap, layer 4: a glockenspiel, a marimba and an accordion. | yes | 72.0 s | -25.5 | 160, G major | Same rules as music_battle_4_wild |
| `music_trip_nap_5_boss` | Road Trip's song for The Big Nap, extra layer while a boss is there: trombones, a tuba, and the elastic of a very large sock. | yes | 72.0 s | -24.0 | 160, G major | Same rules as music_battle_5_boss |
| `music_tide_build` | Tower Defense, between the waves: marimba, electric piano and a hammer in no hurry. | yes | 72.0 s | -25.0 | 80, G major | 24 slow bars, like music_build |
| `music_trip_garage` | Road Trip, the garage: a lazy funk from a radio, and somebody under the car. | yes | 72.0 s | -25.0 | 80, E minor | 24 slow bars, like music_build |
| `music_tide_win` | Tower Defense, all waves cleared. | no | 8.1 s | -17.0 | 160, G major | Instead of music_win |
| `music_tide_lose` | Tower Defense, the tank is empty. | no | 6.0 s | -19.0 | 104, E minor | Instead of music_lose |
| `music_trip_win` | Road Trip, the trip is won. | no | 8.1 s | -17.0 | 160, G major | Instead of music_win |
| `music_trip_lose` | Road Trip, the car gives up. | no | 5.2 s | -19.0 | 104, E minor | Instead of music_lose |
| `music_build` | The building view and the time between waves. | yes | 72.0 s | -25.0 | 80, G major | 24 slow bars, exactly as long as the battle layers, on the same beat and scale |
| `music_title` | The title screen, the garage and picking a map. | yes | 60.0 s | -19.0 | 128, G major | 32 bars. Starts light and grows, so it can begin at any time |
| `music_title_new` | The new song for the title screen, the garage and picking a map. | yes | 60.0 s | -19.0 | G major | Made with Google's Flow Music. Plays instead of music_title |
| `music_race` | Races. | yes | 64.0 s | -18.5 | 180, A minor | 48 bars. Start it 3.0 s into race_countdown, on the same sample as GO. With race_final_loop raise the pitch of both to 1.03 over 2 s |
| `music_ride` | The last ride on the golden board, after King Kelvin is beaten. | no | 34.0 s | -16.5 | 178, G major | Exactly 34.0 s. Start it on second 7.6 of the finale, when the foam clears. It holds its breath from 31.0 s, when the car leaves the dam, and the last chord is at 32.01 s, right after camera_click. Then music_win |
| `music_win` | All waves cleared. | no | 8.0 s | -17.0 | 160, G major | Then beach_loop, or music_build after 2 s |
| `music_lose` | Tank burst or buggy wrecked. | no | 5.3 s | -19.0 | 100, E minor | After tank_burst or car_wrecked, see there |
| `music_battle_own_1_groove` | The coast's own song, layer 1: a surf band with twanging guitars. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with own_songs.py, with recorded instruments. Plays instead of music_battle_new_1_groove and music_battle_1_groove |
| `music_battle_own_2_drive` | The coast's own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor | Like music_battle_2_drive |
| `music_battle_own_3_tune` | The coast's own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_3_tune |
| `music_battle_own_4_wild` | The coast's own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor | Like music_battle_4_wild |
| `music_battle_own_5_boss` | The coast's own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, E minor | Like music_battle_5_boss |
| `music_battle_b_own_1_groove` | The coast's second own song, layer 1: a twist at a beach party, with a saxophone. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, G major | Made with own_songs.py, with recorded instruments. Plays instead of music_battle_b_new_1_groove and music_battle_b_1_groove |
| `music_battle_b_own_2_drive` | The coast's second own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, G major | Like music_battle_2_drive |
| `music_battle_b_own_3_tune` | The coast's second own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, G major | Like music_battle_3_tune |
| `music_battle_b_own_4_wild` | The coast's second own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, G major | Like music_battle_4_wild |
| `music_battle_b_own_5_boss` | The coast's second own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_5_boss |
| `music_redwater_own_1_groove` | Redwater's own song, layer 1: a western with a trumpet and a whistler. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor, with an F natural | Made with own_songs.py, with recorded instruments. Plays instead of music_redwater_new_1_groove and music_redwater_1_groove |
| `music_redwater_own_2_drive` | Redwater's own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor, with an F natural | Like music_battle_2_drive |
| `music_redwater_own_3_tune` | Redwater's own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor, with an F natural | Like music_battle_3_tune |
| `music_redwater_own_4_wild` | Redwater's own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor, with an F natural | Like music_battle_4_wild |
| `music_redwater_own_5_boss` | Redwater's own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, E minor, with an F natural | Like music_battle_5_boss |
| `music_redwater_b_own_1_groove` | Redwater's second own song, layer 1: outlaws in the desert, with a muted trumpet. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor, with an F natural | Made with own_songs.py, with recorded instruments. Plays instead of music_redwater_b_new_1_groove and music_redwater_b_1_groove |
| `music_redwater_b_own_2_drive` | Redwater's second own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor, with an F natural | Like music_battle_2_drive |
| `music_redwater_b_own_3_tune` | Redwater's second own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor, with an F natural | Like music_battle_3_tune |
| `music_redwater_b_own_4_wild` | Redwater's second own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor, with an F natural | Like music_battle_4_wild |
| `music_redwater_b_own_5_boss` | Redwater's second own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, E minor, with an F natural | Like music_battle_5_boss |
| `music_dam_own_1_groove` | The giant dam's own song, layer 1: a big band after a spy. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with own_songs.py, with recorded instruments. Plays instead of music_dam_new_1_groove and music_dam_1_groove |
| `music_dam_own_2_drive` | The giant dam's own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor | Like music_battle_2_drive |
| `music_dam_own_3_tune` | The giant dam's own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_3_tune |
| `music_dam_own_4_wild` | The giant dam's own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor | Like music_battle_4_wild |
| `music_dam_own_5_boss` | The giant dam's own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, E minor | Like music_battle_5_boss |
| `music_dam_b_own_1_groove` | The giant dam's second own song, layer 1: a court orchestra that owns a drum kit. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with own_songs.py, with recorded instruments. Plays instead of music_dam_b_new_1_groove and music_dam_b_1_groove |
| `music_dam_b_own_2_drive` | The giant dam's second own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor | Like music_battle_2_drive |
| `music_dam_b_own_3_tune` | The giant dam's second own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_3_tune |
| `music_dam_b_own_4_wild` | The giant dam's second own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor | Like music_battle_4_wild |
| `music_dam_b_own_5_boss` | The giant dam's second own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, E minor | Like music_battle_5_boss |
| `music_ship_own_1_groove` | The cruise ship's own song, layer 1: a calypso with steel drums. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, G major | Made with own_songs.py, with recorded instruments. Plays instead of music_ship_new_1_groove and music_ship_1_groove |
| `music_ship_own_2_drive` | The cruise ship's own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, G major | Like music_battle_2_drive |
| `music_ship_own_3_tune` | The cruise ship's own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, G major | Like music_battle_3_tune |
| `music_ship_own_4_wild` | The cruise ship's own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, G major | Like music_battle_4_wild |
| `music_ship_own_5_boss` | The cruise ship's own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_5_boss |
| `music_ship_b_own_1_groove` | The cruise ship's second own song, layer 1: a mambo in the ballroom. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with own_songs.py, with recorded instruments. Plays instead of music_ship_b_new_1_groove and music_ship_b_1_groove |
| `music_ship_b_own_2_drive` | The cruise ship's second own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor | Like music_battle_2_drive |
| `music_ship_b_own_3_tune` | The cruise ship's second own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_3_tune |
| `music_ship_b_own_4_wild` | The cruise ship's second own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor | Like music_battle_4_wild |
| `music_ship_b_own_5_boss` | The cruise ship's second own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_5_boss |
| `music_corn_own_1_groove` | The corn field's own song, layer 1: a barn dance with banjo and fiddle. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, G major | Made with own_songs.py, with recorded instruments. Plays instead of music_corn_new_1_groove and music_corn_1_groove |
| `music_corn_own_2_drive` | The corn field's own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, G major | Like music_battle_2_drive |
| `music_corn_own_3_tune` | The corn field's own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, G major | Like music_battle_3_tune |
| `music_corn_own_4_wild` | The corn field's own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, G major | Like music_battle_4_wild |
| `music_corn_own_5_boss` | The corn field's own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, G major | Like music_battle_5_boss |
| `music_corn_b_own_1_groove` | The corn field's second own song, layer 1: a stomp with a harmonica. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with own_songs.py, with recorded instruments. Plays instead of music_corn_b_new_1_groove and music_corn_b_1_groove |
| `music_corn_b_own_2_drive` | The corn field's second own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor | Like music_battle_2_drive |
| `music_corn_b_own_3_tune` | The corn field's second own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_3_tune |
| `music_corn_b_own_4_wild` | The corn field's second own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor | Like music_battle_4_wild |
| `music_corn_b_own_5_boss` | The corn field's second own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_5_boss |
| `music_airport_own_1_groove` | The airport's own song, layer 1: a bossa nova in the lounge. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, G major | Made with own_songs.py, with recorded instruments. Plays instead of music_airport_new_1_groove and music_airport_1_groove |
| `music_airport_own_2_drive` | The airport's own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, G major | Like music_battle_2_drive |
| `music_airport_own_3_tune` | The airport's own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, G major | Like music_battle_3_tune |
| `music_airport_own_4_wild` | The airport's own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, G major | Like music_battle_4_wild |
| `music_airport_own_5_boss` | The airport's own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -25.5 | 160, G major | Like music_battle_5_boss |
| `music_airport_b_own_1_groove` | The airport's second own song, layer 1: a samba for everybody who's late. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with own_songs.py, with recorded instruments. Plays instead of music_airport_b_new_1_groove and music_airport_b_1_groove |
| `music_airport_b_own_2_drive` | The airport's second own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor | Like music_battle_2_drive |
| `music_airport_b_own_3_tune` | The airport's second own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_3_tune |
| `music_airport_b_own_4_wild` | The airport's second own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor | Like music_battle_4_wild |
| `music_airport_b_own_5_boss` | The airport's second own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, E minor | Like music_battle_5_boss |
| `music_ski_own_1_groove` | The ski valley's own song, layer 1: a polka with an accordion. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, G major | Made with own_songs.py, with recorded instruments. Plays instead of music_ski_new_1_groove and music_ski_1_groove |
| `music_ski_own_2_drive` | The ski valley's own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, G major | Like music_battle_2_drive |
| `music_ski_own_3_tune` | The ski valley's own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, G major | Like music_battle_3_tune |
| `music_ski_own_4_wild` | The ski valley's own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, G major | Like music_battle_4_wild |
| `music_ski_own_5_boss` | The ski valley's own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, G major | Like music_battle_5_boss |
| `music_ski_b_own_1_groove` | The ski valley's second own song, layer 1: a gallop with sleigh bells. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with own_songs.py, with recorded instruments. Plays instead of music_ski_b_new_1_groove and music_ski_b_1_groove |
| `music_ski_b_own_2_drive` | The ski valley's second own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor | Like music_battle_2_drive |
| `music_ski_b_own_3_tune` | The ski valley's second own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_3_tune |
| `music_ski_b_own_4_wild` | The ski valley's second own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor | Like music_battle_4_wild |
| `music_ski_b_own_5_boss` | The ski valley's second own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -25.5 | 160, E minor | Like music_battle_5_boss |
| `music_moon_b_own_1_groove` | The moon's second own song, layer 1: a disco without much gravity. Bass and the first drums. | yes | 72.0 s | -25.0 | 160, E minor | Made with own_songs.py, with recorded instruments. Plays instead of music_moon_b_new_1_groove and music_moon_b_1_groove |
| `music_moon_b_own_2_drive` | The moon's second own song, layer 2: the full drums and the chords. | yes | 72.0 s | -24.5 | 160, E minor | Like music_battle_2_drive |
| `music_moon_b_own_3_tune` | The moon's second own song, layer 3: the tune. | yes | 72.0 s | -21.5 | 160, E minor | Like music_battle_3_tune |
| `music_moon_b_own_4_wild` | The moon's second own song, layer 4: faster parts, for the wildest part. | yes | 72.0 s | -27.0 | 160, E minor | Like music_battle_4_wild |
| `music_moon_b_own_5_boss` | The moon's second own song, extra layer while a boss is there: low brass and big drums. | yes | 72.0 s | -23.3 | 160, E minor | Like music_battle_5_boss |
| `music_title_own` | The game's own song for the title screen, the garage and picking a map: a whistler, a ukulele and a guitar. | yes | 60.0 s | -19.0 | 128, G major | Made with own_songs.py, with recorded instruments. 32 bars. Plays instead of music_title_new and music_title |

## Make them again

Needs Python 3.12 or newer and ffmpeg for the page. Run from `source`:

```sh
python3 -m venv ../work/venv
../work/venv/bin/pip install numpy scipy numba matplotlib
../work/venv/bin/python make.py              # all effects, or: make.py surfer cannon_shot
../work/venv/bin/python music.py             # all music, or: music.py build
../work/venv/bin/python redwater.py          # the second map's battle music
../work/venv/bin/python second.py            # the second piece for each map
../work/venv/bin/python ship.py              # the newer maps' battle music, also corn.py, airport.py, ski.py and moon.py
../work/venv/bin/python ride.py              # the last ride
../work/venv/bin/python check.py             # measures every effect and lists problems
../work/venv/bin/python check.py music
../work/venv/bin/python demo.py
../work/venv/bin/python demo_late.py trouble save    # also shows how clearly each sound is heard
../work/venv/bin/python demo_race.py save
../work/venv/bin/python demo_cars.py save    # also writes engines.csv
../work/venv/bin/python fight.py             # any six weapons together
../work/venv/bin/python page.py              # index.html, README.md, sounds.csv
```

On Windows the paths are `..\work\venv\Scripts\python`. The same script always makes the same sound. Change facts like loudness or limits next to the sound's code, and texts of this page in `source/readme.md`.

| Script | What it does |
|---|---|
| `core.py` | Filters, loudness, limiter, files |
| `water.py`, `voice.py`, `band.py` | Models of water, small voices and the instruments |
| `effects.py` | The first set and its facts |
| `weapons.py`, `loot.py`, `enemies.py`, `bosses.py`, `towers.py`, `breakers.py`, `screens.py`, `racing.py`, `party.py`, `pets.py`, `cars.py`, `weapons2.py`, `bosses2.py`, `towers2.py`, `weapons3.py`, `king.py`, `finds.py`, `supers3.py`, `supers4.py`, `finale.py`, `evolutions.py`, `drivers.py`, `drivers2.py`, `newcomers.py`, `handbag.py`, `evolutions2.py`, `merged.py`, `tricks.py`, `merged2.py`, `merged3.py`, `evolutions3.py`, `mergefx.py`, `maxvolume.py`, `merged4.py`, `crowd10.py`, `events.py`, `careffects.py`, `newcars.py`, `homecars.py`, `steady.py` | Everything after it, same rules |
| `library.py` | All sounds together |
| `fight.py` | Plays a late fight and measures if everything can be heard |
| `music.py`, `redwater.py`, `dam.py`, `second.py`, `places_band.py`, `ship.py`, `corn.py`, `airport.py`, `ski.py`, `moon.py`, `ride.py`, `music_table.py` | All music and its facts |
| `recorded.py`, `own_band.py`, `own_songs.py` | The recorded instruments, the band that plays them, and the game's own songs |
| `check.py` | Compares every sound with real-life ranges |
| `demo.py`, `demo_late.py`, `demo_race.py`, `demo_cars.py`, `demo_redwater.py`, `demo_new.py`, `demo_finale.py`, `demo_evolutions.py`, `demo_drivers.py`, `demo_newcomers.py`, `demo_storm.py`, `demo_second.py`, `page.py` | Demo mixes, page and tables |
