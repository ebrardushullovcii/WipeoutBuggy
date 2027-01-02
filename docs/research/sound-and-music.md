# Sound and music: what fits, what to fix, where to get more

**Research, 23 December 2026.** The code and sound files are those of `main` at `79b043c`. Everything marked as an idea is a suggestion. **[decisions.md](../decisions.md) wins** wherever this says something else.

**Since then:** [in-the-game.md](../../art/sound/in-the-game.md) has the exact changes the game's sound code needs, and wins over sections 1, 3 and 4 here. A second piece for each map exists too, so number 5 is partly done.

**How to read it**

- **Fact** means the page behind the link was opened. Most pages were read through a tool that summarises them, so check the wording at the source before you quote it or sign anything.
- **Code** means I read it in the repo. **Measured** means I measured the files in `art/sound`.
- **Idea** means it's our suggestion. Nobody has heard any of it.
- None of this is legal advice.

## The short version

The sound pack is far ahead of the game. It has 830 entries in 2,754 files, but the code names only 176 of them. The styles for the three maps are already well chosen. The biggest wins are now in **how the game plays the sounds**, not in making more.

### Things to do, best first

| # | What | Why | Size |
|---|---|---|---|
| 1 | **Keep all the music on one clock.** Start the boss layer and the building tune together with the other layers, silent, and only change their volume | Today both start from their first second whenever they're needed, so they run out of step with the battle music | Small |
| 2 | **Put a limiter on the main output, and a real limit on nearby sounds** | I found no limiter in the code or settings. Sounds within 25 m ignore the limit of 24, and that's exactly where a crowd is | Small to medium |
| 3 | **Listen for ten minutes with other people** (form in section 7) | No machine check can tell whether something is funny or annoying | Small, needs people |
| 4 | **Give each map its own music in the game** | Redwater's and the dam's five layers are finished, but no code plays them. Do this together with the maps | Small |
| 5 | **Write two more lead melodies per map and let the melody rest** | One 72-second piece fills a 20-minute round, so its main part can come round about 50 times | Medium |
| 6 | **Give every evolution and merge its own short tune** | 27 evolutions share one jingle and 14 weapon merges share one sound | Medium |
| 7 | **Lower other sounds when something dangerous happens**, not only the music | The tank or a boss should win over the 40th duck | Medium |
| 8 | **Turn many hits at once into one big sound** | Better than skipping them at random | Medium |
| 9 | **Teach the voices b, d, m and n** | They have only vowels and glides now, so ten drivers sound more alike than they need to | Medium |
| 10 | **Add a night mode, a mono switch and a separate engine slider** to the settings | Cheap, and published guidelines ask for some of it | Small |

As `AGENTS.md` asks, each of these also needs a line in the F1 menu. Good ones are "play the boss layer now", "show how many sounds are playing", "skip to wave 15's music" and "play every evolution tune in a row".

## 1. What the game does today

**Code** (`SoundBoard.cpp`, unless another file is named)

- **Boss music is out of step.** The four battle layers start in the same frame and run on at almost no volume, which is right. `music_battle_5_boss` is only created when a boss appears, so it starts at its first bar while the others are somewhere in the middle. The sound guide asks for all five to start together.
- **The building tune is out of step too.** It stops at zero volume and starts from the beginning next time. The guide asks for "the same position". It's exactly half the battle's speed and in a related key, so in step it would fit nicely.
- **The limit of 24 has a hole.** A new sound is only refused when it's more than 25 m from the camera and not marked important. 396 of the 830 entries are marked important, so the mark no longer says much.
- **Loops aren't counted.** Six music tracks, two crowds, the beach and the weapon loops come on top of the 24. A user reported that Unreal capped their project at 32 sounds (Unreal 4.26, [forum](https://forums.unrealengine.com/t/why-cant-i-increase-my-max-audio-channels/538185)). I couldn't confirm the number for 5.9. If it's still 32, Unreal is already dropping sounds without telling the game. `au.Debug.Sounds 1` shows it on screen.
- **Merging lowers the music by about 5 dB, not the 10 dB the guide asks for.** One value, 0.55, is used for every event except picking loot.
- **The guide's limiter and -2 dB aren't in the code or the config.** I searched both for limiter, submix, sound class and concurrency.
- **Already good:** never the same version twice in a row, small pitch changes, shortest gaps per sound, pickups that climb a scale, sliders for everything, music and effects, and silence in the background if you want it.

**Measured**

| File | Loudness | Highest peak |
|---|---|---|
| Early wave demo | -16.0 LUFS | -1.2 dB |
| Late wave demo, with boss | -15.0 LUFS | -1.2 dB |
| Coast, Redwater and dam music, layers 1 to 4 | -18.2, -18.1 and -18.2 LUFS | -4.1 dB or lower |
| The same with the boss layer | -17.2, -17.2 and -17.3 LUFS | -3.4 dB or lower |

LUFS is loudness as people hear it, and closer to zero is louder. The demos already went through the demo's own limiter. All 15 map layers and the building tune are exactly 3,456,000 samples long, so they'll stay in step once they start together.

## 2. What makes a sound funny

**Facts**

- **The right sound in the wrong place.** Sound designer Mark Mangini says the jokes of Looney Tunes' Treg Brown came from context: a finger on a Coke bottle became the Road Runner's tongue. He also says overused joke sounds lose their effect. ([99% Invisible](https://99percentinvisible.org/episode/classic-cartoon-sound-effects/transcript/))
- **One clear sound, with gaps.** A cartoon sound studio starts from a natural sound, shapes its rhythm and pitch, doesn't stack layers, and leaves space between repeats. One long creak isn't funny, separate creaks are. ([Boom Box Post](https://boombox-post.squarespace.com/blog/2022/2/16/how-to-design-a-funny-sound-effect-without-getting-toony), one studio's view)
- **The unexpected is funny.** In a study of about 5,900 invented words, the less likely the letters, the funnier people found them. ([The Walrus](https://thewalrus.ca/?p=67294), about words, so using it for sounds is our step)

I found no measured "best pause before the punchline", and no good source on most of the funny games we looked for. Treat those as craft beliefs.

**Ideas**

- **Play it straight.** The weapons already look silly. A solemn foghorn before the whale, a military snare for the ducks, one tiny squeak after a huge impact.
- **Frequent sounds stay plain, rare ones carry the joke.** Hits and shots should be short and soft. Give a common sound one gag version that comes about once in 25 plays, and at least a minute apart.
- **Setup, gap, punchline.** Leave 120 to 200 ms of near silence before the big moment of an evolution, a merge or a whale.
- **One serious sound and one tiny silly one** for each super weapon, far apart in pitch.

## 3. Hundreds of enemies without noise

**Facts**

- **Overwatch ranks sounds by threat, not loudness.** Enemies that look at you, shoot at you or stand close are raised, and the rest are lowered. The team also tried a system where the loudest sound wins and moved away from it. ([PC Gamer](https://pcgamer.com/how-overwatch-uses-sound-to-pinpoint-threats-you-cant-see), [Audiokinetic](https://audiokinetic.com/en/blog/overwatch-game-audio-using-wwise-1))
- **League of Legends** keeps audio noise low because it makes team fights harder to react to. Only effects with a big impact may be noisier. ([Riot](https://www.leagueoflegends.com/en-au/news/dev/clarity-in-league/))
- **Limits work best in steps**: one for everything and one per group. Far sounds should lose importance first. ([Audiokinetic](https://www.audiokinetic.com/en/how-to-get-a-hold-on-your-voices-optimizing-for-cpu-part-1))
- **Unreal 5.9 has this built in**, as Sound Concurrency. It can limit a group, remove the least important sound, fade it out, and obey several limits at once. Silent sounds still count. ([Epic](https://dev.epicgames.com/documentation/unreal-engine/sound-concurrency-reference-guide))
- **The main output has a slot for effects** under Project Settings, Engine, Audio, Mix. ([Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-submixes-in-unreal-engine)) The page doesn't show how to add the limiter, so try it on the PC.
- **Loudness:** published console targets are -24 LUFS, give or take 2, with peaks at -1 dB or lower. ([Audiokinetic](https://audiokinetic.com/en/mastering-a-game-with-wwise-part1), [IESD](https://www.audiogang.org/wp-content/uploads/2015/04/IESD-Mix-Ref-Levels-v03.02.pdf)) I found no rule for PC games. Our demos are about 8 to 9 LU louder than the console target.

**Ideas: who wins when it's full**

Start with about 40 sounds in total, loops included, and make sure Unreal allows at least 64.

| Rank | Group | Sounds | Lowers the others |
|---|---|---|---|
| 1 | Danger to the car or tank | 4, always free | Everything else by 6 dB for a moment |
| 2 | Boss | 4, always free | Enemies and towers by 4 dB, music by 3 dB |
| 3 | Loot and signals | 3 | Music by 8 dB while choosing, as today |
| 4 | Car weapons | 8, at most 2 per weapon | Crowd by 2 dB |
| 5 | Towers | 8, at most 2 per kind | Nothing |
| 6 | Single enemies | 7 | Nothing |
| 7 | Crowd and beach | 4 | Nothing |

The music's six tracks come on top of this and must never be cut.

- **When it's full**, remove the least important sound, then the farthest. Never let a nearby bonk push out a tank alarm.
- **Trim the list of important sounds.** Keep the mark for danger, bosses and one-time moments.
- **Group hits.** Collect hits for 80 ms: one or two play normally, three to seven become one group sound, eight or more one big crunch.
- **If several things lower the music at once, use the strongest one.** Don't add them up. A long lowering of 3 to 4 s is only for the first merge, later ones need about 1 s.
- **Loudness:** add the limiter first. Then try the whole mix 2 to 3 dB lower and compare. Late waves should feel bigger through more bass and more happening, not through more volume.
- **Test without ears:** run 450 surfers, six weapons, 20 towers and a boss. Log the sounds per group and how many were refused. A refused danger sound is a bug.

## 4. Music that grows with the danger

**Facts**

- **Plants vs. Zombies:** its composer wrote that instruments "gradually appear to match the intensity of zombies & prevent audio fatigue". Players complained when the remaster dropped it, and a patch brought it back. ([Inkl](https://www.inkl.com/news/plants-vs-zombies-replanted-patch-brings-back-the-dynamic-audio-so-many-players-were-missing-from-the-original-game)) That's very close to our own system.
- **Left 4 Dead:** each layer tells you something different. Drums mean a horde is here, another part shows how close it is, and a third answers when you hit it. Several drum patterns are picked at random. ([interview](https://www.audiogang.org/interview-with-valves-mike-morasky/))
- **Halo:** much of the time there's no music at all, and pieces are built from many loops with a chance for each. Its audio lead called constant music "sonic wallpaper". ([Game Developer](https://www.gamedeveloper.com/audio/producing-audio-for-halo))
- **Repetition:** one sound designer finds two passes fine and three to five already too many. He says that's observation, not science. ([Game Developer](https://gamedeveloper.com/audio/rethinking-the-audio-loop-in-games))
- **Unreal's Quartz** starts sounds exactly on a beat (5.9 page, [Epic](https://dev.epicgames.com/documentation/unreal-engine/overview-of-quartz-in-unreal-engine)). The **Harmonix** music plugin is still marked experimental, with a warning about shipping ([Epic](https://dev.epicgames.com/documentation/unreal-engine/harmonix-plugin-in-unreal-engine)). So don't build on it.

**Our numbers:** 72 seconds goes into 20 minutes about 16 times. The main part, A, comes three times in each pass. So it can come round about 50 times in one round, with small changes and less the time spent building.

**Ideas**

1. **Change only the melody layer.** Write two more versions of layer 3 over the same chords, so the other layers still fit. Pick one at each new pass, never the same twice.
2. **Let the melody rest.** Every third pass, leave it out for 16 bars. After a boss, let the beach be alone for 10 seconds.
3. **Three chapters per round:** waves 1 to 5, 6 to 10 and 11 to 15, each with its own melody or drum pattern.
4. **Measure danger against the wave.** Now it's surfers ÷ 100, so big waves probably hold all layers open all the time. Compare with what's normal for that wave, so every wave has quiet and loud parts.
5. **Use two borders per layer**, for example open at 0.40 and close at 0.28, so it doesn't flicker. The 12-second hold is already exactly 8 bars.
6. **Endless mode:** a new chapter every five waves, borrowing the other maps' music. Every fifth wave drops to drums and bass.
7. **Keep a silent layer at a very small volume, and check that Unreal doesn't pause it.** Test it with the music slider at 10%, after alt-tab and after a long building pause.

## 5. The style of each map

**Facts about the styles**

- **Surf:** fast repeated picking, wet spring reverb that was meant to sound like waves, notes bent down with the whammy bar, medium to fast 4/4, sometimes an organ or a low saxophone. ([Wikipedia](https://en.wikipedia.org/wiki/Surf_music), [Premier Guitar](https://www.premierguitar.com/surf-guitar-basics), [Guitar World](https://guitarworld.com/lessons/how-to-play-surf-guitar))
- **Ska:** a guitar chop on every off-beat, a walking bass and horns. The British wave was faster than the Jamaican original, and ska punk faster still. ([Wikipedia](https://en.wikipedia.org/wiki/Ska))

**What exists already (code):** all three maps run at 160 beats per minute with the same form, so the game can switch between them freely.

| Map | Already there | What could be added (ideas) |
|---|---|---|
| Coast | Surf in E minor, with organ and claps | A **ska chapter** for the sunny middle waves: off-beat chop, walking bass, and two toy horns that answer the guitar |
| Redwater | The coast's band "driven too far inland": whistler, jaw harp, anvil, horse hooves | A half-speed **showdown** version for the boss, with only whistle, bass and one bell |
| The dam | "Court music" for the king: harpsichord, kettledrums, recorder, a strutting tune | An **oompah** chapter with a tuba that hiccups. In the last wave the title tune fights its way through |
| Races | 180 beats per minute, fast picking | A last lap written about 7% faster and one step higher. Render it from the notes, don't stretch the file |
| Bosses | One boss layer per map | Three to five notes and one instrument per boss. Play them when it arrives, in its bass line, and slow and broken when it loses |

Ska beat for one bar, in 16 steps (idea, unheard):

```
Kick   x...x...x...x...
Snare  ....x.......x...
Chop   ..x...x...x...x.
```

**Don't borrow the famous tunes.** Assume that Wipe Out, Pipeline, Apache, Hawaii Five-O and Dick Dale's Misirlou are protected. I didn't confirm the status of each. Misirlou is an old folk tune, but one arranger is still credited for it nearly everywhere ([Wikipedia](https://en.wikipedia.org/wiki/Misirlou)). Style is fine, melodies aren't.

## 6. Jingles and gibberish voices

### Jingles

**Facts**

- **Peggle Blast** matches its reward sounds to the music. Each hit plays the next note of the current scale, and each special jingle exists in 12 to 15 keys. ([part 1](https://www.audiokinetic.com/blog/scoring-peggle-blast-new-dog-old-tricks), [part 2](https://blog.audiokinetic.com/en/peggle-blast-peg-hits-and-the-music-system))
- **Vampire Survivors' chest** was inspired by a slot game's jingle. Its maker cared most that sound, animation and timing fit together. ([The Xbox Hub](https://www.thexboxhub.com/the-treasure-chest-trick-behind-vampire-survivors/))
- **Win sounds change how winning feels.** In a study with 96 slot machine players, people overestimated their wins by about 24% with sound and 15% without. ([study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4225056)) So only celebrate real wins.

**Ideas**

- **Evolution, 1.0 to 1.4 s:** three rising notes, a short gap, then the first sound of the new weapon. With 9 note shapes and 3 rhythms, each of the 27 gets its own. Let the script reject doubles.
- **Weapon merge, first time in a round, 3.5 to 5 s:** the first weapon's notes, the second's, both together getting faster, a gap, the big hit, and one tiny silly sound. You hear what was mixed. That's 14 merges with almost no new composing.
- **Later in the same round:** about 60% of the length the second time, then half a second.
- **On the beat:** play a small click at once, and start the tune on the next half beat, at most 0.19 s later.
- **In key:** all three battle tracks sit on E, so one version in E minor fits all of them.

### Voices

**Facts**

- **Celeste's** voices are the closest match to ours. They're synth tones with moving vowels. Feelings came from high or low, steady or moving, and slow or fast. ([The Gamer](https://www.thegamer.com/celeste-sound-designer-reveals-how-the-games-dialogue-audio-was-created/))
- **Klatt's 1980 paper** on speech synthesis has usable numbers for consonants. ([PDF](https://www.fon.hum.uva.nl/david/ba_shs/2009/klatt-1980.pdf)) They were measured before "ee"-like vowels, so tune them for a, o and u.

| Sound | Resonances in Hz | Noise |
|---|---|---|
| b | 200, 1100, 2150 | Short burst, no strong pitch |
| d | 200, 1600, 2600 | Short bright burst |
| g | 200, 1990, 2850 | Short burst around 2 kHz |
| l | 310, 1050, 2880 | None |
| w, for checking ours | 290, 610, 2150 | None |
| y, for checking ours | 260, 2070, 3020 | None |

**Ideas for `voice.py`** (the lengths are our estimates)

- **b, d, g:** 50 to 70 ms closed, a 5 to 10 ms burst, then slide the resonances to the vowel over 40 to 50 ms.
- **m, n:** 60 to 80 ms of humming around 270 Hz, a little quieter than the vowel, then open quickly.
- **Order:** b, d, m and n first. Give s and sh to one or two drivers only, because they tire the ear.
- **Ten different drivers:** change at least three of pitch, head size, speed and habit between any two. Habits could be "always ends high", "sings three notes", "bursts, then a pause" and "completely bored".
- **No surprises:** use a fixed list of gibberish lines that people have listened to, never random ones in the game. Random syllables can turn out rude in some language. Build characters from size, speed and mood, never from a real accent.

## 7. Judging sound when the maker can't hear

**Facts**

- **Gemini can listen**, including to sounds that aren't speech. It mixes everything to one channel and reduces the quality to 16 Kbps. One second costs 32 tokens. ([Google](https://ai.google.dev/gemini-api/docs/audio)) So it can't judge stereo, and probably not hiss.

**Ideas: three steps**

1. **Machine checks.** `check.py` and `fight.py` are already strong. Add the length of the gap before a punchline, how alike any two jingles are, and the loudness of a recorded real round.
2. **A listening model as a second opinion.** Give it files without names and ask "What is this? Three guesses." First test it with ten good and ten deliberately broken sounds. It only picks what people should check, and it never approves anything.
3. **People, ten minutes.** The owner and up to five others who don't know the sounds, with headphones:

| Part | What | Question |
|---|---|---|
| A, 3.5 min | 12 sounds in random order | What just happened? Is it unpleasant? |
| B, 2.5 min | 6 pairs, old and new, equally loud | Which would you rather hear 500 times? |
| C, 1.5 min | One minute of a late fight | What did you hear? What annoyed you? |
| D, 1.5 min | Two pieces of music, 30 s each | Keep it or mute it? Any wrong moment? |

If four or five of five name a sound right, keep it. Three means revise it, fewer means make it again. Start with the 12 most frequent sounds, not all 830.

## 8. Rules for AI-made sound

**Steam** ([Valve's form](https://partner.steamgames.com/doc/gettingstarted/contentsurvey), [January 2026 change](https://gamingonlinux.com/2026/01/valve-tweak-steam-ai-disclosure-form-for-developers-to-clarify-its-for-content-consumed-by-players))

- Fact: the form is about "content that ships with your game, and is consumed by players", and sound is one of its examples. Pre-generated means content made with the help of AI tools during development.
- Fact: efficiency gains through AI tools are "not the focus of this section".
- Our reading: our sounds come from scripts that AI agents wrote, and players hear them. Valve has no text on exactly this case. **The safe choice is to declare them as pre-generated.** Nothing is generated while the game runs.
- Draft for the form: *"Sound effects and music are synthesised by scripts written with AI coding assistants under the developer's direction. No samples and no generative audio models were used."* **It's no longer true since 26 December 2026,** because some songs come from Google's Flow Music. Something like: *"Sound effects and most music are synthesised by scripts written with AI coding assistants. Some songs were made with a generative music model."* Once only the [game's own songs](../music-rights.md) are left: *"Sound effects and music are made by scripts written with AI coding assistants. The songs' tunes and arrangements were written with them too, and are played by recorded instruments from a licensed sound library. No generative audio models were used."* Read the form again before you submit.

**Who owns it** ([US Copyright Office](https://www.copyright.gov/newsnet/2025/1060.html))

- Fact: AI output is protected only where a person decided enough of the expression. Prompts alone aren't enough.
- Our reading: you can sell the game either way, but it may be hard to stop others from copying the music. Melodies you write or really rework yourself are the stronger claim. Keep a short note of what you decided.

**Music generators: possible, but not worth it now**

| Service | What its page says |
|---|---|
| ElevenLabs Music, terms of 9 October 2026 | A game counts as an "Indie Game" while it has earned less than $500,000 and its maker earned less than $1,000,000 from all games last year. Bigger ones are "Studio Games", which all ordinary plans exclude. The page doesn't spell out which plans cover Indie Games. [Terms](https://elevenlabs.io/eleven-music-model-specific-terms) |
| Suno, from 3 September 2026 | Songs downloaded on a paid plan may be used commercially, the free trial downloads may not. The page doesn't mention games. [Post](https://suno.com/blog/suno-updates-tos) |

**Changed on 26 December 2026:** the owner wants new songs from Google's Flow Music, see [decisions.md](../decisions.md). What we found that day:

- Google lists commercial use rights for Flow Music, without saying more.
- Google doesn't claim ownership of what you create.
- No sentence in the terms forbids using the songs in a game that's sold, and none allows it in so many words.
- Nobody promises that a song is unique, or that you can stop others from using it.
- From 5 January 2027 a new rule forbids "misrepresenting the provenance of generated content". So the game and its docs never say that these songs were composed or played by people.
- Read the terms again before the game is sold.
- This repo is public, so the songs' WAVs stay out of it.

**Since 2 January 2027 there's an own song for each of them,** see [music-rights.md](../music-rights.md).

Our own synthesis avoids these rules, and it already gives us music in layers that fit together.

## 9. Where to get sounds and music

**The repo is public**, and most licences forbid passing on the plain files. So only CC0 files can safely go into `art/sound`. Everything else has to stay out of this repo. For each file, note its name, maker, link, licence and date, and save a copy of the licence page.

"Public repo" below is our reading, because no licence page mentions GitHub.

### Good first choices

| Source | Good for | Licence | Sell the game? | Credit | Public repo? | Watch out for |
|---|---|---|---|---|---|---|
| [Kenney](https://kenney.nl/support) | Simple game effects | CC0 | Yes | Not needed | Yes | Nothing found |
| [Freesound](https://freesound.org/help/faq/), CC0 only | Single effects, shouts, nature | CC0, per sound | Yes | Not needed, but never claim you made it | Yes | Check every single sound |
| [OpenGameArt](https://opengameart.org/content/faq), CC0 | Effects and music | CC0 | Yes | Not needed | Yes | Check every entry |
| [Sonniss GDC bundles](https://sonniss.com/gdc-bundle-license/) | Huge professional effect packs, free | Own licence 2.0, 27 August 2026 | Yes, unlimited projects | Not needed | **No** | Not for training AI. Older downloads keep their older licence |
| [Mixkit effects](https://mixkit.co/license/modal/sfxFree/) | Effects | Sound Effects Free License | Yes, video games are named | None mentioned | **No** | Its music has separate terms, not read |

### Usable with care

| Source | Good for | Licence | Sell the game? | Credit | Public repo? | Watch out for |
|---|---|---|---|---|---|---|
| Freesound and OpenGameArt, [CC BY](https://creativecommons.org/licenses/by/4.0/legalcode.en) | Effects and music | CC BY, often 4.0 | Yes | **Required:** maker, link, licence, and whether you changed it | Yes, with credits | You may not add copy protection that limits what others can do with the file |
| [OpenGameArt](https://opengameart.org/content/faq), OGA-BY | Music for Steam | CC BY without the copy protection rule | Yes | Required | Yes, with credits | Smaller choice |
| [ZapSplat](https://www.zapsplat.com/license-type/standard-license/) | Effects | Own licence, 8 May 2026 | Yes, games are named | "ZapSplat" on the free plan, none on Premium | **No** | Rare mistaken copyright claims on videos |
| [Pixabay](https://pixabay.com/service/license-summary/) | Effects and music | Content License | The summary allows free use | Not needed | **No** | We read only the summary, and it doesn't name games |
| [Splice](https://splice.com/terms) | Loops and single hits | Own terms, 2 November 2026 | Yes, games are named | None seen | **No** | Paid. Not for training AI |
| [A Sound Effect](https://asoundeffect.com/license-agreement) | Special effect packs | Own licence | Yes, games are named | None mentioned | **No** | Paid, one licence per computer. Not for training AI |
| [Fab](https://www.fab.com/eula), Epic's store | Unreal packs | Standard, Personal or Professional | Yes | Not needed | **No**, private repos are fine | Read the full terms for the income limit |
| [Skank the Summer](https://davidkbd.itch.io/skank-the-summer-ska-punk-summer-music-pack) by David KBD | **Ten ska punk tracks** plus win and lose, a good reference for the ska chapter | CC BY 4.0 | Yes, the maker also says so | Required | Yes, with credits | Price is "name your own", see the page |

Freesound's own example of a credit: `"sound2", "sound3" by user2 ( http://freesound.org/people/user2/ ) licensed under CCBY 4.0`

### Don't use

| Source | Why |
|---|---|
| Freesound, NonCommercial or Sampling+ | You can't earn money with NonCommercial sounds, and Sampling+ is being retired |
| CC BY-SA, such as the [Blue Wave Theory surf loops](https://opengameart.org/content/blue-wave-theory-surf-rock-edited-for-games) | What you make from them must be shared under the same licence |
| [Artlist](https://artlist.freshdesk.com/support/solutions/articles/43000659339-what-license-do-i-need-to-use-artlist-assets-in-my-game-) on a normal plan | "If you are creating a game, then you need an Enterprise plan." |
| [YouTube Audio Library](https://support.google.com/youtube/answer/3376882?hl=en) | Its page only covers videos |
| Epidemic Sound, Incompetech, GameDev Market | Their pages didn't answer the question about games or the full terms. Ask or read further first |

### If you ever pay a composer

A [guide for game makers](https://www.gamedeveloper.com/audio/business-toolkit-soundtracks-and-music-contracts-part-1-the-basics) advises getting the rights permanently, worldwide and for every platform, including future ones. Our additions: ask for the separate layers and the notes, the right to use the music in trailers, and a promise not to register it with systems that block streamers. I found no reliable price per minute.

## 10. Settings and accessibility

- Fact: Xbox's guidelines ask for separate volumes for music, speech, effects and background, and a mono option ([XAG 105](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/105)). Important sounds also need something to see ([XAG 103](https://learn.microsoft.com/en-gb/gaming/accessibility/xbox-accessibility-guidelines/103)).
- Fact: Rocket League has a night preset that makes loud sounds quieter and quiet ones louder ([Epic](https://www.epicgames.com/help/c-202300000001622/c-202300000001682/what-are-dynamic-range-presets-in-rocket-league-a202300000012407)).
- Idea: engine, voices and danger signals each get their own slider. The tank alarm also gets an arrow at the edge of the screen.

## What we couldn't check

- How any of this sounds. Nobody listened to anything for this report.
- Unreal 5.9's standard limit for sounds playing at once, and whether it pauses very quiet music.
- How Mario Kart, Hades, Risk of Rain, Doom, Diablo and Helldivers do it. We found talks but didn't read or watch them.
- How players react to the AI label on Steam. We only saw headlines.
- The terms of Humble bundles, BBC Sound Effects, Boom Library, Soundly, Uppbeat, Musopen and others. Don't use them before you've read their pages.
