# Bosses, wave rhythm and big moments

**Research, 23 December 2026.** Nothing here is built. **[decisions.md](../decisions.md) wins** wherever this says something else. The owner wants **no balancing for now**, so ideas that only change numbers wait. The jokes, openings and big moments don't have to.

Lines marked **Idea** are suggestions. Everything else comes from the game’s own files or from a linked source. All game numbers are for Medium, worked out by hand from the data tables, and any change needs a run in the simulator and a playtest.

## The short version

1. **Make wave 9 a victory lap.** Today total enemy health rises in every single wave, so there is never a breather.
2. **Stop Tiny from knocking out a full-health tower in one hit.** By the tables he does about 125 damage and the four core towers have 90 to 110 health.
3. **Give every boss an opening that any build can use.**
4. **Hold bosses for a moment at 66% and 33% health**, so that strong builds still see every phase and joke.
5. **Let beaten bosses fall onto the crowd, and give the tank one loud last stand per round.**

## What our own numbers show

Enemy health is base health × the wave’s multiplier × the difficulty. Bosses use their own difficulty number. The extra small surfers that jump out of a beaten crowd carrier are not counted.

### The waves never let go

| Map | Wave 8, boss included | Wave 9 | Change |
| --- | --- | --- | --- |
| Hilly coast | 14,100 | 16,600 | +17% |
| Redwater | 13,000 | 20,200 | +55% |
| Giant dam | 11,400 | 14,200 | +25% |

The game plan says that an easier wave follows a hard one. In the tables that never happens after the halfway boss.

### How long each boss gives you

Walking time is road length ÷ speed. The last column is how long the boss alone needs to break a full tank.

| Boss | Map and wave | Health | Walk to the tank | Then breaks the tank in |
| --- | --- | --- | --- | --- |
| Party Wave, the surf van | Coast 8 | 6,240 | 116 s | about 40 s |
| Tiny, the board giant | Coast 15 | 79,040 | 133 s | about 20 s |
| Captain Gorgeous, the kite captain | Redwater 8 | 3,900 | under 88 s, because he cuts corners | about 55 s |
| Princess, the shark rider | Redwater 15 | 36,360 | 83 s | about 28 s |
| Princess, the shark rider | Dam 8 | 4,840 | 99 s | not worked out |
| Surfer king | Dam 15 | 71,680 | 142 s | about 20 s |

- **The four returning bosses add about 37,100 health to the king’s wave.** That is 52% on top of the king himself.
- **Princess has less than half of Tiny’s health** although she ends the later map. She is also untouchable for 3 seconds of each 12-second dive cycle.
- **The surf van charges at 17 m/s.** The buggy drives 17.2, but the monster truck (15), tow truck (15.4) and ice cream truck (16.4) are slower than the charge unless they boost.
- **Tower health does not appear to grow with upgrades.** I found no such row in the tables. The code may do something the tables don’t show.

## What other games teach about bosses

### Fighting from a car

- PC Gamer called Mad Max’s moving convoys [the best part of the game](https://www.pcgamer.com/mad-max-review-pc) and its on-foot bosses identical and weak. One reviewer.
- Its director described cars as [an onion that you peel](https://gameinformer.com/b/features/archive/2015/03/13/behind-the-wheel-of-mad-maxs-open-world-vehicular-combat): each part you pull off leaves the car more vulnerable. One developer quote.
- A reviewer of Twisted Metal (2012) hated [being constantly frozen and bombarded](https://www.engadget.com/2012/02/14/twisted-metal-review/). This was about normal fights, not bosses.
- **Idea:** keep bosses moving along the road, let parts fall off them, and never take away the steering.

### Bosses and towers

- Kingdom Rush has bosses that remove towers for good. In [one thread](https://steamcommunity.com/app/2849080/discussions/0/4633737354676303975) players call it arbitrary and repetitive, and ask for a warning, a refund or a temporary effect. In [another](https://steamcommunity.com/app/458710/discussions/0/1735465524700167614) the advice is to build many cheap towers instead of good ones. These are player opinions, and a few players defend it.
- In Bloons TD 6 the boss Vortex stuns nearby towers. This is [confirmed](https://progameguides.com/bloons-tower-defense-6/how-to-beat-vortex-in-btd6) in two places. The [wiki](<https://www.bloonswiki.com/Vortex_(BTD6)>) gives 16 to 27 seconds, and says damage can’t pass a health marker in one go.
- Deep Rock Galactic’s [Hiveguard](https://deeprockgalactic.wiki.gg/wiki/Glyphid_Dreadnought_Hiveguard) is closed until you break three parts. Then it opens and takes 1.5 times the damage. One wiki.
- **Idea:** our repair rule already makes knocked-out towers temporary, which is the fix those players ask for. The missing piece is a chance to react before the hit.

### Testing a build without killing it

- Slay the Spire 2 had a boss, the Doormaker, that punished some decks much more than others. Its win rate was [normal, even slightly easy](https://www.gamesradar.com/games/roguelike/slay-the-spire-2-devs-say-the-doormaker-boss-that-sparked-so-many-negative-steam-reviews-is-actually-slightly-weaker-than-the-other-act-3-bosses/), yet players hated it and it was [deleted](https://www.gamesradar.com/games/roguelike/slay-the-spire-2-patch-hits-the-nuclear-option-deletes-doormaker-boss-countless-players-hated-he-was-over-the-complexity-threshold-of-what-we-want/). [Kotaku](https://kotaku.com/slay-the-spire-2-doormaker-boss-update-aeonglass-defect-regent-buff-nerf-2000694262) confirms this.
- The lesson is that a fair win rate in the simulator does not prove that a boss feels fair.
- The maker of Defender’s Quest [argues](https://gamedeveloper.com/design/optimizing-tower-defense-for-focus-and-thinking---defender-s-quest) that a loss should come from bad preparation or mistakes, and that players should see what is coming. That matches the decision to announce the boss.
- **Idea:** make weapons less effective at times, never useless. The owner decided that a crowd-only build may lose to the last boss, so keep that and add one fair hint: if you own nothing strong against bosses, one loot choice between waves 10 and 14 always is.

## Improvements for each boss

Everything in this section is an idea.

### Rules for all bosses

- **Two holds.** At 66% and 33% health, extra damage stops for 1.5 seconds while the boss changes look. The king already has these two steps.
- **One headline at a time.** Keep 6 seconds between two big events, such as a flood and an old boss arriving.
- **Towers and car both matter.** Towers wear the boss down, and driving opens the weak spot.
- **No tower goes from full to knocked out in one hit.** Cap one boss hit at 60% of a tower’s full health.

### Party Wave, the surf van

- Lower the charge from 17 to 14 m/s, so every car can get away from it.
- After a missed ram the van is stuck for 3 seconds with its doors flopping, and takes 1.5 times the damage.
- Lead it into a crowd and the ram bowls its own surfers over.

### Tiny, the board giant

- He takes only 45% damage from the front, and towers mostly shoot at his front. Let the board take damage too. After about 15% of his health in blocked hits it snaps from NOPE to OPE, and he is dizzy for 4 seconds.
- Driving behind him stays the faster way.
- His smash gives 1.3 seconds of warning. Let a honk or a hit from behind during that time turn the smash away from the tower.

### Captain Gorgeous, the kite captain

- He takes half damage in the air and only fans or jumps bring him down. A build without a fan, on a road without a ramp, has no answer. Let him also crash each time he loses 20% of his health.
- When his elastic pulls him back, let the car drive over it to snap him into the crowd.

### Princess, the shark rider

- Risk of Rain 2’s makers called two of their bosses [a bit grindy](https://www.gamesradar.com/incoming-risk-of-rain-2-update-will-make-the-teleporter-easier-to-see-and-tweak-a-few-grindy-bosses). The article links that to bosses that get out of reach, which Princess also does.
- Driving over the moving sand bulge should end the dive early, away from the tower, with 3 dizzy seconds.
- As Redwater’s last boss she needs more to do. At 33% health let her drop the pony act and chase the car, so the towers get a rest and you pull her past them.
- At the dam she comes at wave 8. Give her a small change there, such as floaties, so she is not the same fight again.

### Surfer king

- His fight is the richest one. The risk is too much at once: four old bosses at fixed times, plus two floods set off by his health. Use the 6-second gap above.
- His plug takes double damage from behind, but only from the car. Show it clearly in the first 20 seconds, for example by letting it spray whenever he turns.
- Let each old boss that you beat make him sulk for 2 seconds. That gives beating them a point.

## A wave rhythm with numbers

### What the sources say

- Left 4 Dead keeps a peak going for [3 to 5 seconds and then rests for 30 to 45](https://cdn.fastly.steamstatic.com/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf). Its makers say constant fighting is tiring and long quiet is boring. [Valve’s own wiki](https://developer.valvesoftware.com/wiki/L4D2_Director_Scripts) gives the same default numbers.
- Brotato’s waves grow from [20 to 60 seconds, and the last one takes 90](https://brotato.wiki.spellsandguns.com/Waves). One wiki. On higher difficulties one to three waves are special, and the shop shows them beforehand. [Two](https://brotato.wiki.spellsandguns.com/Elite_Wave) [sources](https://gameplay.tips/guides/brotato-danger-5-guide.html) agree on that.
- Bloons TD 6 is [spiky on purpose](https://www.bloonswiki.com/List_of_rounds_in_BTD6). Round 63 is a famous wall and round 64 lasts under 10 seconds.
- Vampire Survivors has [weak waves](https://altema.jp/vampiresurvivors/madforest) right after a boss, where you collect experience. One guide.

### Inside one wave

**Idea:** send the groups in three pushes instead of an even stream.

1. The first quarter of the crowd arrives, then 4 quiet seconds.
2. The next 30% arrives, then 5 quiet seconds.
3. The last 45% arrives in the final third of the spawn time, with one peak of about 5 seconds.
4. The last few surfers run at you, so nobody has to hunt for them.
5. About 30 seconds of calm for loot, towers and repairs. You start the next wave, so you can always cut it short.

The spawn times in `data/waves.csv` add up to 524 seconds. With 15 seconds to finish off each wave and 30 seconds between waves, a round takes about 19.5 minutes, which fits the 20 we want. This assumes that you meet the crowd on the road, because a surfer who walks the whole way needs 58 to 87 seconds on the coast.

### The 15 waves on the coast

The last two columns are ideas.

| Wave | Spawn time | Total health today | Suggested | Feeling |
| --- | --- | --- | --- | --- |
| 1 | 18 s | 470 | same | Warm-up |
| 2 | 23 s | 940 | same | Bowling, everybody falls |
| 3 | 26 s | 1,870 | same | First tower breakers |
| 4 | 28 s | 2,390 | same | Second road |
| 5 | 30 s | 3,340 | same | First kites |
| 6 | 32 s | 6,430 | same | **Special wave 1**, announced |
| 7 | 33 s | 9,280 | same | Third road |
| 8 | 35 s | 14,100 | same | **Halfway boss** |
| 9 | 37 s | 16,600 | 9,400 | **Victory lap**, huge weak crowd, much loot |
| 10 | 39 s | 34,200 | 28,000 | Pressure returns |
| 11 | 40 s | 46,200 | same | Fourth road, **special wave 2** |
| 12 | 42 s | 91,300 | 95,000 | The wall |
| 13 | 44 s | 115,700 | 75,000 | Lighter air show, **special wave 3** |
| 14 | 46 s | 230,200 | same | Everything at once |
| 15 | 51 s | 351,900 | same | **Last boss** |

- **Wave 9** could be 200 small surfers and 40 surfers at 3.6 times health. It would look like the biggest crowd so far and be the weakest since the boss.
- The whole round gets about 5% lighter. If the simulator says that is too easy, add it back to wave 14.
- On Redwater the goose stampede now sits on wave 9. It would move to wave 11.

### Special waves and elites

- Risk of Rain 2 lets an elite cost [six normal enemies](https://riskofrain2.wiki.gg/wiki/Difficulty), so a strong enemy replaces others instead of coming on top. One wiki.
- Slay the Spire’s elites are [marked on the map and pay better](https://slaythespire.wiki.gg/wiki/Elites), so taking one is your choice. One wiki.
- **Idea:** pick the three special waves from a small random list and show them on the next-wave card, which is decided.
- **Idea:** make elites a crown on an enemy that already exists. It counts as six of that enemy and drops a chest. New enemies have their own page, [new-enemies.md](../new-enemies.md).
- **Idea:** a second start button, “Gnarly wave”, gives 25% more enemy health for one guaranteed rare item. Nobody has to press it.

## Comebacks that still let you lose

- In a small racing study, players liked help that [did not guarantee a win](https://doi.org/10.1145/3613904.3642441) and disliked help that took control away. Only 16 people took part.
- Hades offers [visible help](https://www.inverse.com/gaming/hades-god-mode-interview) that grows after each death, and the interview says players liked it.
- Many games secretly [make the last bit of health tougher](https://www.pcgamer.com/developers-share-their-hidden-mechanics-on-twitter/). When this came out, reactions were mixed.
- **Idea, the tank’s last stand:** once per round, at 40% health, the tank wails across the map. Everybody within 30 m, the boss included, slips and stops for 5 seconds. The tank gets no health back. Tiny alone needs about 8 seconds for that last 40%, so you get about 13 seconds. Driving a whole coast road takes the buggy 12 to 17, so you can make it from most places, but not from everywhere. This does not change the rule that the lifeguard is the only thing that saves you after a loss.
- **Idea:** in races, help the last driver with better pickups, never with secret speed.

## Hits, shake and slow motion

- Smash Bros. freezes longer for bigger hits, with a cap. The creator [warns against long freezes](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/) and shakes the victim more than anyone else. The [fan wiki](https://www.ssbwiki.com/Hitlag) puts the cap at 30 frames, half a second.
- Doom’s team found kill scenes of [30 to 60 frames](https://gamedeveloper.com/design/-i-doom-s-i-glory-kill-animations-nearly-cost-the-game-its-chainsaw) right. Longer ones pulled players out of the action.
- A common way to do shake is one value that hits add to, squared, so small hits barely show. In 3D it [mostly tilts the camera](https://www.strayspark.studio/docs/godot-camera-system/noise-and-shake) instead of moving it. That guide credits a 2016 talk that I could not open.
- More than [three large flashes in a second](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) can trigger seizures. The web standard and [Microsoft’s game rules](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/118) agree. Microsoft also asks for [settings to turn shake down](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117).

**Idea, starting values for the game:**

| Event | Freeze, on the victim only | Shake | Slow motion |
| --- | --- | --- | --- |
| Normal surfer | none | none | none |
| Big enemy | 0.1 s, at most once per 3 s | tiny | none |
| Halfway boss | 0.2 s | up to 0.7° | none |
| Last boss | 0.3 s | up to 1° | 1 s, only after the fight is won |

The car keeps driving at full speed in all of these. I found no source about shake or slow motion while driving, so playtest it. Add one slider each for shake, slow motion and flashes.

## Comedy that lasts 50 rounds

- In a 1911 study, ten people sorted 39 jokes five times, a week apart. [Puns and witty lines faded](https://www.brocku.ca/MeadProject/Hollingworth/Hollingworth_1911a.html). Jokes about someone who causes their own disaster held up or even rose. It is old and tiny, but that is exactly a wipeout.
- In a new study with 999 people, [jokes that are easier to take in](https://dornsife.usc.edu/norbert-schwarz/wp-content/uploads/sites/231/2026/11/26_JESP_Gorenz_Schwarz_Fluency_coherence_humor.pdf) were funnier. A clear pose should beat a busy one.
- Untitled Goose Game sets up the joke and [lets the player make it](https://www.acmi.net.au/stories-and-ideas/untitled-goose-player-comedians/).
- The maker of What the Golf says to repeat something until people expect it, and [then do the other thing](https://www.avclub.com/how-to-make-games-funny-three-designers-discuss-co).
- Valve found that the same line at the same moment [quickly gets dull](https://cdn.fastly.steamstatic.com/apps/valve/2012/GDC2012_Ruskin_Elan_DynamicDialog.pdf). They used several versions, waiting times and memory of what was already said.

**Idea, four rules:**

1. The boss should cause his own downfall. Tiny slipping on his own board is already right.
2. Keep jokes in bodies and physics. Written jokes belong on things you see once a round.
3. Change the angle, delay and landing spot every time, and show a rare version about once in 20.
4. Keep it short. A 10-second stop after every wave would eat 2.5 minutes of a round.

## Big moments to add, ranked

All ideas, ranked by how much fun I expect for the work. Size is my guess.

| Rank | Moment | What happens | How often | Size |
| --- | --- | --- | --- | --- |
| 1 | **Timber!** | A beaten boss falls towards the biggest crowd nearby, flattens it, and a counter shows how many. | Twice a round | Small, the falls exist |
| 2 | **Victory lap** | Wave 9, a huge weak crowd in a conga line, with loot everywhere. | Once a round | Small, mostly numbers |
| 3 | **The tank’s last stand** | The tank wails, surfers slip, and you race home. | At most once a round | Medium |
| 4 | **A postcard for every map** | The dam’s ending already makes one. Give the coast and Redwater their own, for wins and losses. | Once a round | Medium |
| 5 | **Pieces fall off** | At 66% and 33% a boss loses a part, and a surfer runs off with it. | Four times a round | Small, the damage looks exist |
| 6 | **Special waves** | Three announced surprises from a random list. | Three times a round | Medium |
| 7 | **The sore loser** | The boss you just beat stands beside the race track with a silly sign, and throws one thing at everybody. | Once a race | Medium |
| 8 | **Gnarly wave** | The optional harder wave with a sure reward. | When you choose | Small |
| 9 | **Rare wipeouts** | One in 20 big falls gets a special ending, such as a gull stealing the trunks. | About once a round | Medium, can grow over time |
| 10 | **Crowd surfing** | Hit 50 surfers in one drive and they carry the car for 2 seconds. You keep steering. | A few times a round | Large |

Peggle’s famous ending is a good model for the first one. Its music, unicorn and rainbow were [placeholders that testers loved](https://pcgamer.com/the-making-of-peggle/2).

## What I could not check

- **The original camera shake talk** was not readable. I used two guides that credit it.
- **Dead Cells’ boss damage cap** is often mentioned, but I found only a player thread, so I left it out.
- **How long** Peggle’s and Rocket League’s celebrations take, and why Slay the Spire shows its boss on the map.
- **Not covered:** Orcs Must Die, Dungeon Defenders, Killing Floor 2, Call of Duty Zombies, Mario Kart and Shadow of the Colossus. I either could not read good sources or did not get to them.
- **Game numbers** come from the tables, not the running game. The code may add rules that I can’t see. I did not run the simulator.
- Pages were read through a tool that summarises them, so check the wording before quoting anyone.
