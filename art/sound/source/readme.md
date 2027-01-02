# Wipeout Buggy sound

{{count}}, made with code in `source`, without existing melodies. **Two groups aren't pure code:** the new songs, `music_…_new_…`, come from Google's Flow Music, see [New songs](#new-songs). The game's own songs, `music_…_own_…`, are written in code and played by recorded instruments that may be sold with a game, see [The game's own songs](#the-games-own-songs).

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

1. Start all five battle layers together and in sync, with 2 to 5 silent. Change only their volume.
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

The WAVs of these ten pieces aren't in Git, because they'd make it 0.7 GB bigger for good. They're in five zips, `new-map-music-ship.zip` and so on, which travel outside the repo: unpack them into `art/sound/music`, and Git ignores them there. Or make them again, which gives the same sound: `ship.py`, `corn.py`, `airport.py`, `ski.py` and `moon.py`, started in `source`, about three minutes when all five run at once. They need Python with numpy, scipy and numba. `sha256sum -c new-maps.sha256` in `music` compares the files. Another processor or other versions of the packages may round differently: then the sums differ, and `check.py music` says whether the sound is right. Without them the import still works, and each map plays what it borrowed before. To hear the layers together, run `source/demo_places.py` with the names of the maps.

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

{{effects}}

## Music

{{music}}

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
