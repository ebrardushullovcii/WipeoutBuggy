# Sound in the game: what the code should change

Read in `SoundBoard.cpp`, `GameSettings.cpp`, `EngineSound.cpp` and `build_round.py` on 23 December 2026. Nothing here has been heard in the game. The numbers come from the same simulated late fight as the samples: six evolved weapons, eight merged towers, ten kinds of enemies, 66 seconds.

**In this order:** 1 volume and limiter (small, and you hear it at once), 2 the music's clock, 3 music per map, 4 the second pieces, 5 the number of sounds.

## 1. The game is too loud by default

**True.** A late fight is far above what games at home usually have, about -23 LUFS, and it clips.

| Late fight | Loudness | Highest peak |
|---|---:|---:|
| Today, all sliders at 100% | -12.2 LUFS | +2.7 dB, so it clips |
| **Suggestion: 100% is today's level × 0.35** | **-21.3 LUFS** | **-6.4 dB** |
| The owner's sliders: everything 70%, music 20%, effects 30% | -26.3 LUFS | about -11 dB |

An early fight is 2 to 3 dB quieter than a late one. The owner was on a call, so his values are a hint and not the target.

- **What 100% should mean:** everything at 100% is 0.35 of today, for music, effects and engine alike. In `GameSettings.cpp`: `SetTransientPrimaryVolume(Num("all") / 100.f * Main)` with `Main = 0.35`. The balance between the sounds stays as it is.
- **Start values:** all three sliders at 100%.
- **Saved values, once:** or everybody who turned it down gets silence. Everything = 100, music = old everything × old music ÷ 0.35, effects the same way, at most 100. **70 / 20 / 30 becomes 100 / 40 / 60 and sounds exactly like before.**
- **A limiter on everything,** as the last thing before the speakers: at -1 dB, 3 ms look-ahead, 100 ms release. In Unreal that's a submix effect "Dynamics Processor", type Limiter, on the main submix. There is none in the project today. At 0.35 it almost never has to work. It's there for the moment nobody thought of.
- **The engine is fine.** It already runs at 0.4 in a round, which is the 8 dB it needed.
- **F1, page with the sounds:** "Main volume" (0.35), "Limiter" on or off.

## 2. The music has no clock

**True for both, and there is a third one.**

| What | Today | What you hear |
|---|---|---|
| `music_battle_5_boss` | `Loop()` starts it at its first second when the boss arrives. The other four are somewhere in the middle | Wrong chords and a second beat for the whole boss fight |
| `music_build` | Stops at 0 and starts again from its beginning each time | It begins off the beat |
| The battle music itself | Runs silently from the start of the round, and only gets loud 2.05 s into a wave | The last hit of `wave_start` should be its first beat, and lands anywhere |

What the code should do:

1. **At every wave start, 2.05 s after `wave_start` began, start all five layers together from their beginning.** In one call, also the boss layer, with 2 to 5 silent. Never start or stop one of them alone. That fixes the boss and the wave start in one go.
2. **Remember that moment in real time,** `FPlatformTime::Seconds()`. Not `Crowd()->Clock()`, because that stands still while you build and the music doesn't. `Position = (now - start) mod 72 s`. A bar is 1.5 s.
3. **Open a layer on the next bar,** when `Position` passes a multiple of 1.5 s, over 0.05 s. Close it over 3 s. The rules for when stay as they are.
4. **Boss:** on with the bar after the entrance, over 0.05 s. Off over 3 s. Today it takes 0.7 s for both.
5. **Building view:** start `music_build` at the same `Position` (its start time in `SpawnSound2D`) and cross over 0.6 s. Both are 72.0 s long and share the beat. Between waves it may start at 0.
6. **Exact to the sample:** Unreal's Quartz does it (`PlayQuantized` on a clock with 160 beats a minute). Without it, starts can be about 0.02 s off. That's fine for 5, but not between the five layers, so if they don't start in the same instant, use Quartz for 1.
7. **Please check on the PC:** Unreal drops the quietest sounds when it runs out of channels, 32 unless the project says otherwise, and a layer at volume 0.0001 is the quietest there is. If it comes back from the beginning, the layers are out of step again. So set the music to virtualization "Play when silent", give it the highest priority, and allow 64 channels.

**F1:** "Boss music on", "Wild: 0 to 1" by hand, and a line that shows bar and beat.

## 3. Redwater and the dam play the coast's music

**True.** `Layers[4]` and the boss layer only know `music_battle_…`. The beach is everywhere, too.

| `MapName()` | Music, five layers | Second piece | Instead of `beach_loop` |
|---|---|---|---|
| `Coast`, and anything unknown | `music_battle_1_groove` `_2_drive` `_3_tune` `_4_wild` `_5_boss` | `music_battle_b_1_groove` … | `beach_loop` |
| `Redwater` | `music_redwater_1_groove` … | `music_redwater_b_1_groove` … | `redwater_loop` |
| `Dam` | `music_dam_1_groove` … | `music_dam_b_1_groove` … | `dam_loop` |

- All have the same length, tempo, loudness and rules. Only the name changes.
- **Write all 30 names out in `SoundBoard.cpp`.** `build_round.py` only imports sounds whose full name stands in the code in quotes. A name put together with `Printf` is never imported, and stays silent without an error. The same goes for `redwater_loop` and `dam_loop`.
- `Setup()` loads everything it finds. Skip the music of the other two maps there.

**F1:** a line to choose the music of another map while you drive.

## 4. One piece of 72 seconds for 20 minutes

**True.** So there's now a second piece for each map, with the same five layers. My answer to "variations, layers or a second piece": **a second piece, and the layers as they are.** Layers change how wild it is, but the tune stays the same tune.

- **Waves 1, 3, 5 … play the first piece, waves 2, 4, 6 … the second.** Always from the beginning, see 2.1.
- **A wave that takes longer than 72 s:** at 72.0 s start all five layers of the other piece and cross over 0.05 s. Without that short cross it clicks. The open layers stay open.
- **Last wave:** always the first piece. That's the tune you know.
- All surfers of a wave have arrived after 18 to 54 s, so most waves hear one piece once. The same piece comes back after two to three minutes instead of right away.
- `music_build` in between is the breather. Please leave it in.

**F1:** "Other piece now".

## 5. Too many sounds at once

**Only half true.** There are limits: each sound has its own (`MaxAtOnce`, `MinGapMs`), and there's a total of 24. But the total doesn't count for anything closer than 25 m, for 2D sounds and for sounds marked as important, which is half of the table. I played the fight with three rules:

| Rule | Sounds at once | Clearly heard | Same with far more tower shots |
|---|---:|---:|---:|
| Today's code | 26 | 91% | 28, 71% |
| 24 for everything that isn't important | 24 | 91% | 26, 76% |
| The same, and an important one takes the place of the farthest | 24 | 92% | 26, 75% |

**So the limit for each sound does the work, and the volume is the real problem.** My suggestion:

1. **The limiter and the volume from 1.** That's most of it.
2. **Drop `&& Away > 2500.0`,** so that 24 counts nearby, too. If an important sound comes and it's full, it takes the place of the farthest one that isn't important. Never more than 32.
3. **`GroupGapMs`** from the table: skip a sound if another one of its `Group` started less than that ago. It's only for the drivers' lines, 4000 ms. The code doesn't read it yet.
4. **No limit per group.** It would make weapons go silent, and you'd wonder if they still work.
5. **Duck only the music, and only for the few big moments** that have it in their note. If everything ducks for everything, it pumps.

**F1:** "Sounds at once" (24), with a line that shows how many are playing.
