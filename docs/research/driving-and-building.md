# Driving, fighting and building in one game: what similar games teach us

**Research, 23 December 2026,** checked against `main` that afternoon (code and simulation at `51a7d15`). **[decisions.md](../decisions.md) wins** wherever this says something else.

**Overruled since, so don't build these:**

- **Chests that wait.** Chests always pause the game the moment the car touches them.
- **A race that opens the next map after three tries.** Only winning opens it.
- **At most two busy roads.** Surfers now walk everywhere and come from all sides.

What still helps: the playtest guide in section 7, the reward for a clean run through a crowd, and a rule for the last stragglers. A short first round is planned in [first-round.md](../first-round.md).

**What this covers:** Beach Buggy Racing, Hill Climb Racing, games that mix driving with horde fighting, games that mix action with tower building, and how to playtest the first five waves.

**How to read it**
- **Fact** has a link. ✔ means I compared the quote or number with the page's own text. The other links were read once and not checked a second time.
- **My view** is judgment, not something a source says.
- Review pages are Steam's "most helpful" ones, not a random sample. They're good for finding problems, not for measuring how common they are.
- "Simulated" means the project's own simulated players.

## The short answer

**Are driving, fighting and pausing to build fun together? Nobody has proved it yet.** I found no released, well-reviewed game that has all three. The halves do work in other games, and nothing I found says the mix is doomed. The most likely ways for it to fail are:

1. **The game stops too often,** mainly for loot.
2. **Turning back into a crowd feels bad,** because the car slows down, gets surrounded and has to do a U-turn.
3. **Too many roads at once,** so you drive back and forth without winning anywhere.

Pausing to build by itself looks like the smaller risk, because the player chooses the moment.

## The changes most worth making

| | Change | Why | Effort |
|---|---|---|---|
| ~~1~~ | *Overruled.* **Let chests wait.** Driving through one collects it. You open it with a button, or it opens after the wave. Put it in the F1 menu beside today's way and compare | Section 1 | Small to medium |
| ~~2~~ | *Overruled.* **Don't let the race lock the next map forever.** Winning pays more, but after three tries the way opens anyway | Section 4 | Small |
| **3** | **Reward a clean run through a crowd** with a bit of boost, so turning around pays off. The approved driving stays as it is | Section 2 | Small, F1 first |
| ~~4~~ | *Overruled.* **At most two busy roads at a time.** The others get small groups that one or two towers can hold | Section 3 | Small, only data |
| **5** | **Let the player start the next wave when only a few stragglers are left** | Section 3 | Small |
| **6** | **Keep the five-wave round in the finished game** as the very first round, or as a short mode | Section 5 | Small |

Nothing here needs to happen before the first playtest. The test decides 3.

---

## 1. Stopping the game: loot is the bigger risk, not building

**Facts**
- *Motördoom* is a motorbike trick shooter with automatic shooting. Its top positive review says it "wants to stop you every ten seconds to select upgrades from a list of 3" and calls that "a momentum killer, figuratively and literally". It "even resulted in numerous wipe-outs", and only the auto-pick option kept the player from quitting. ✔ [Reviews][motor]
- *Driveloop: Survivors*: "After you chose a skill. Your car cant steer or go forward for a few seconds." ✔ (0.7 h played) [Reviews][drive]
- After an interruption of 30 to 45 seconds, people in a computer task needed about 10 actions, or 15 seconds, to get back to full speed. That wasn't a driving game, so take it as a hint. [Study][altmann]
- For building, the closest example is *Anomaly: Warzone Earth*, where you run around in real time and flip to a tactical map: "Just turn your mouse wheel and you'll switch (with a beautiful, but short, animation) to the tactical view. Turn it again and the action resumes." ✔ Another player tells the other side: "I found myself pausing on and off continuously until the situation was back under control." ✔ [Reviews][anomaly]
- Among 1,570 reviews of 19 action and tower games, nobody who mentioned pausing said that pausing to build ruined the flow. But few of those games offer it, so that's weak evidence.

**In our game** (simulated, new buggy on medium)

| | Chests opened | One stop every |
|---|---:|---:|
| 5 waves, driving and building | 9 in 7.9 min | 50 s |
| 5 waves, mostly driving | 12 in 7.8 min | 41 s |
| 15 waves, driving and building | 25 in 20.7 min | 50 s |
| 15 waves, mostly driving | 31 in 22.2 min | 43 s |

Building comes on top. In the five-wave round, simulated players build about 5 towers and pay for about 7 upgrades.

- **That's four to five times rarer than what Motördoom's player complained about.** So it may well be fine.
- **But the timing is bad.** The code opens a chest the moment the car touches it, also in the air. The best chests need a good jump, so the game freezes in the middle of its best moment.
- **Already handled:** the game waits 0.55 seconds after a chest and counts 3, 2, 1 for 1.8 seconds after building. The move to the building view is a smooth curve of about 0.4 seconds.

**My view:** chests are a surprise you want to look at, so don't remove the stop. Just let the player pick the moment. A good middle way: the chest rides along on the car, and opens on a button or after the wave. The risk is that people forget it and fight without their new weapon. That's why it needs a comparison and not a decision on paper.

## 2. Driving and fighting: automatic weapons work if driving has a job

**Facts**
- *Pest Apocalypse*, a bouncy pizza van with automatic weapons, is the best proof that it can work: 94% positive, but only 77 reviews. "Instead of just automating attacking and replacing it with nothing, this game fills the freed up head space with more interesting and challenging movement and environments." ✔ Its deliveries always give you somewhere to go. [Reviews][pest]
- Without a reason to drive, people park. *Driveloop*: "So what's the best option every single run? Just stand still for the last 5-6 minutes". ✔ [Reviews][drive]
- Going back into the crowd is the weak spot. *Wanderburg* comes down to "driving in a circle as any sort of manoeuvring or attempt at head on combat will just get you surrounded". ✔ [Reviews][wander]
- *Zombie Driver HD*: "you're just stuck in a car, trying to make infinite u-turns and shooting". ✔ [Reviews][zombie]
- The same move is the best part when it pays off. *Earl vs. the Mutants*: "There's no greater feeling than lining up a bunch of dudes and then turning around and running them all over!" ✔ [Reviews][earl]
- Punished ramming confuses people. *Driveloop*: "when you ram enemies you also lose health. So what's the point?" ✔ Its critics had played about an hour (median of 22 reviews). Handling and tiny upgrades were the main complaints. [Reviews][drive]
- Seeing far enough matters. *Driveloop* moved its camera "further away than before when going at high speeds" in an October 2026 update. ✔ [Update][drivecam]
- *Hill Climb Racing* began as a small physics experiment that simply felt good, and the game was built around it (from Finnish). [Yle][yle] The founder also said its downloads were nearly guaranteed by advertising in his other apps. [MTV][mtv] So good physics alone doesn't explain its success.

**In our game**
- **Better off than most:** the tank, the roads, chests, jumps and the garage all give a reason to go somewhere. In the simulation, a parked car never wins on medium.
- **At risk:** ramming slows you down *and* hurts a little, and the plan says so on purpose. That's the combination players of similar games question.

**My view:** keep the slowdown, because plowing through everything would be boring. But let the player feel that a good run was good: hit five or more surfers at speed and keep moving, and you get a splash, a sound and a little boost. It also gives the landing after a jump a target.

## 3. Driving and towers: both halves must matter, and four roads are the danger

**Facts**
- *Orcs Must Die! Deathtrap* has big maps with several entrances and only 72% positive reviews. In about 25 of the 60 most helpful negative ones, the complaint is map size, too many entrances or poor solo play (counted by hand). "When playing solo you're just running around like a headless chicken". ✔ [Reviews][death]
- That happened although the makers had already given solo players "longer delays between their arrivals" for groups from different doors. ✔ [Developers][deathdev]
- *Thronefall* made its king's horse "30% faster during the day". ✔ [Update][horse] After bigger maps came, the king got faster again "so covering ground takes less time". ✔ [Update][thr2]
- Players punish a mix when one half turns out to be pointless. In *Sanctum 2* and *X-Morph*, that half was the towers: 19 and 14 of 60 negative reviews say so. Both games are still above 90% positive.
- Two studios dropped the timer between waves. *X-Morph*: "it only added unnecessary tension". ✔ [Article][xmorph] *Orcs Must Die*: the timer was "at odds with the strategic elements of the game". ✔ [Interview][vice]
- *Thronefall* started hurting the last enemies after 60 seconds without a kill, "to reduce ridiculous wait times and soft-locks for edge cases only". ✔ [Update][thr60]
- *Brütal Legend* mixed driving, action and strategy, but the demo hid the strategy. Its director said "There was definitely a messaging problem with that game". [Retrospective][brutal]

**In our game: do both halves matter?** I ran the five-wave round with parts switched off. These are 60 simulated rounds each on medium, with a new buggy, so differences under about 15 points can be luck.

| | Wins |
|---|---:|
| Everything, driving and building | 95% |
| No loot | 50% |
| No towers | 17% |
| No loot, no towers | 0% |
| Only towers, car parked, no loot | 0% |

- **On paper the mix is right.** Every part carries weight, and by wave 5 the car and the towers do about half the damage each.
- **But the first two waves are nearly all car.** It does about 75% of the damage in wave 1 and 86% in wave 2, and no simulated tank lost any health there. So the first two minutes don't show why towers exist. That's fine as a warm-up, as long as wave 3 makes it obvious.
- **Without chests the car fades fast:** from 63% of the damage in wave 2 to 2% in wave 5. Chests aren't a bonus, they're what keeps driving useful. Letting them wait must never lead to people forgetting them.
- **"Strong from the first second" isn't in the data yet.** The plan now wants about three times as many surfers in waves 1 and 2 who fall in one hit. The table still has 18 and 38 with the old health, so check that before judging the first minute.
- **Distances are good.** On the coast, the middles of two roads are 120 to 255 m apart in a straight line. That's 7 to 15 seconds in a new buggy. Surfers walk about 30 to 45 seconds from there to the tank. So you can save a road, if you notice it in time.
- **Four roads come very early in the short round:** wave 5, about five minutes in, all sharing the crowd evenly. In the full game the fourth road only opens in wave 11.
- **Stragglers:** a wave only ends when every surfer is gone, and I found no rule that speeds up the last ones.

## 4. The race: fun, but dangerous as a lock

**Facts**
- *Mafia: Definitive Edition* has one race you must win in a game that isn't about racing. 78.4% of players finished the chapter before it, 71.3% finished the race chapter, and 70.4% the one after. ✔ That's about 9% lost at the race, the biggest drop between two chapters. [Achievements][mafia]
- And that was the easy version. The studio "did not want to make the race into a barrier" and tuned it so it "could be completed even on the first try at the lower difficulties". ✔ [Developers][mafdev]
- **On the other hand,** *RAGE*, a shooter with buggy races, shows no special drop at its races. [Achievements][rage]
- In *Beach Buggy Racing 2* (92% positive), being hit again and again is the main complaint: "you get hit every 10 seconds, sometimes even by three debuffs at once". ✔ Another player was "winning by 20s or more, only to lose by 10s because all of the AI racers behind spam me for the entire last lap". ✔ [Reviews][bbr]
- Its makers cut the time you're stunned from 2 to 6 seconds down to 1 to 3.5, because being stuck "is a real bummer in a game that's all about going fast". ✔ [Developers][vu]

**In our game:** the balance work guesses a 35% chance to win a race with a new buggy. If that's true, about one in four players would still be locked out after three tries. With today's buggy at 65%, it would be about 4%.

**My view**
- **Our race is much fairer than Mafia's,** because it uses the same car you've just driven for 20 minutes. Keep it.
- **Winning stays the goal, but losing shouldn't end the evening.** After three tries the bridge opens anyway, with a joke. The 250 points for the first win stay for real winners.
- **One effect at a time:** after a hit, 2 to 3 seconds in which nothing else can stop you.
- **Restart at once, and show how close it was:** "0.8 seconds behind".

## 5. The first evening

**Facts**
- In a survey of 130 demos, the median play time was 14 minutes, and 18.5 for games made to be replayed (2022, reported by developers). ✔ [Survey][demo]
- In *Thronefall*, 89.5% won the first map and 65.8% the second. ✔ [Achievements][throne] The step after the first win is where many stop.
- *Beach Buggy Racing* was praised because "the starting setup doesn't feel slow or unresponsive". The same reviewer left when rivals outgrew even a fully upgraded car. [Pocket Gamer][pg]
- *Driveloop* started with upgrades of 1% and got punished for it. [Reviews][drive]

**My view**
- **The full map is long for a first try.** It takes 21 to 22 minutes plus pauses. The five-wave round takes about 8 and already shows everything: driving, loot, towers and a last rush. That's the ideal first round, so don't throw it away after the test.
- **The new buggy should be weaker, but never clumsy.** The plan already says that.
- **Upgrades you can feel** are already the rule: every garage level changes something by at least 6%.

## 6. The plan against the findings

**Already right**
- You start every wave yourself, with no timer.
- Pausing any time, instant building, a short curved camera move and a countdown afterwards.
- Minimap, arrows at the screen edge, and now pictures of who's coming on which road.
- Roads grow from one to four instead of starting with four.
- Never stuck, nothing low that stops the car, and a quick way back.
- A drive-thru that costs time, so damage sends you somewhere.
- Few heavy hits instead of many small ones. That fits a car that drives past.
- "Try again" is already on the screen after a lost round.
- Settings for screen shake, field of view, a level horizon and calmer flashing.

**Risky**
- Chests that freeze the game during a jump.
- Ramming that slows you *and* hurts, without a reward.
- All four roads at full strength.
- A race you must win to go on.
- A lot of new content before anyone has felt the basic mix. The five-wave test matters more than any new weapon or tower.

**Missing**
- A reward for a clean run through a crowd.
- A rule for the last few stragglers.
- A short round for the first evening.
- One sentence that prepares people for the mix. Show driving, a chest and the building view in the first minute of any trailer.

---

## 7. Playtest guide for the first five waves

### First alone (about 40 minutes)

You're the best judge of how it feels, and a poor one of whether it's clear or too hard, because you know everything already. So look only at the feeling. Everything below can be set today in the F1 menu.

| Round | Set this in F1 | The question |
|---|---|---|
| **A** | Loot page: **Chests per wave** 0%. Don't build. Play waves 1 and 2 | Is driving into crowds fun with nothing else? |
| **B** | Chests back to 100%. Don't build. Play until you lose | Do chests make you happy or annoyed? |
| **C** | Chests 0%, **Damage of all weapons** 300%. Build as you like | Does building give you ideas, or is it a chore? |
| **D** | Everything on, all five waves | Is it better than B and C? |

The extra damage in C stands in for the missing chests, since the car would hardly count otherwise. 300% is a guess. In A, B and C you may well lose, and that's fine. **If D isn't clearly the one you want to play again, the mix has a problem.** If A isn't fun, fix that before anything else.

Then play D once more with the Round page's **3, 2, 1 after a pause** switched off, and see which you like better.

### Watch for these moments

| Wave | Look for | A bad sign |
|---|---|---|
| **1** | First wipeout within seconds of reaching them. Do you drive *into* the crowd? | You wait beside a tower |
| **2** | You turn around for a second pass because you want to | You drive in circles |
| **3** | The second road opens and you notice at once | You only notice when the tank is hit |
| **4** | You decide which road needs *you* and which one a tower | You just follow the arrow |
| **5** | The last rush makes you lean forward | You drive back and forth and nothing helps |

And all the time:
- **After every stop:** do you know right away where you are and where you're going? Do you crash, or get hit, in the first three seconds?
- **When a chest opens in the air:** exciting or annoying?
- **When you pause to build:** do you have a plan, or did you pause because you panicked?
- **After losing:** can you say why?

### Then with other people

- **Three people first, one after another.** Fix whatever obviously blocks them in between.
- **Then five to seven new ones** on the same version. Mix people who like racing, survivors games and tower defense.
- **Say only:** "We're testing the game, not you." Then stay quiet, and write down every time you have to help.
- **Leave the room at the end** and see whether they start another round. That says more than any answer.

Different groups of five testers found between 55 and 99% of the problems in one study. [Faulkner][faulkner] So five people are good for finding problems, but they can't prove that something is fun.

**Ask afterwards**
1. What was the best moment? What was the most annoying one?
2. What did you want to do but couldn't?
3. What beat you?
4. What did your last two chests do?
5. How would you describe the game to a friend?

The last one is the best test of the mix. "A driving game where you also build towers" is good. "A tower game where you have to drive" is a warning.

### Worth writing down automatically

The game already reports waves, tank and car health, chests, repairs, damage from the car and the towers, and how the car was driven, but only for automatic rounds. For real players, add:
- Every stop: why, how long, and whether the car was in the air
- Seconds from going on to the next hit or crash
- Time from the first hit on the tank until the car is there
- How long the last five surfers of a wave take
- How long someone waits before starting the next wave
- Whether another round is started

### When to change something

These limits are my own starting points, not a standard. Decide on them before the test.

| What you see | What to do |
|---|---|
| Most people start another round without being asked | Go on with 15 waves |
| Most people sigh or crash after chests | Let chests wait (change 1) |
| Most people avoid crowds | Reward clean runs (change 3), then look at the slowdown |
| Most losses are on a road nobody saw | Fewer busy roads (change 4), louder warnings |
| Most people hardly build, or build and stop driving | One half is too weak. Compare the damage of car and towers |
| Anyone feels sick | Fix that before anything else |

### Try it in the F1 menu

New lines that would answer the open questions while playing:
- **Chests open:** right away, on a button, after the wave
- **Boost for a clean run through a crowd:** 0 to 30%
- **Most busy roads at once:** 1 to 4
- **Next wave can start with this many left:** 0 to 20
- **How fast the camera rises to the building view**

---

## 8. What I couldn't find out

- **No proof either way for the whole mix.** *Garbage Country* comes closest, with a truck and tower defense fights, but it isn't out yet and keeps the two apart. [Store][garbage]
- **When people quit:** Steam shows total hours today, not hours at the time of the review.
- **How long a race should be.** I found no reliable numbers. About two minutes is a guess, and Salt Rush is planned at about three.
- **Achievements show where people stop, not why.**
- **Simulated players don't get annoyed.** Everything the simulation says about winning is useful, and it says nothing about fun.
- I didn't see or play the game. What I say about it comes from the plan, the data and the code.

[motor]: https://steamcommunity.com/app/1894720/positivereviews/?browsefilter=toprated&filterLanguage=english
[drive]: https://steamcommunity.com/app/3183730/negativereviews/?browsefilter=toprated&filterLanguage=english
[drivecam]: https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/1846651706677041
[altmann]: https://interruptions.net/literature/Altmann-PBR07.pdf
[anomaly]: https://steamcommunity.com/app/91200/positivereviews/?browsefilter=toprated&filterLanguage=english
[pest]: https://steamcommunity.com/app/2506810/positivereviews/?browsefilter=toprated&filterLanguage=english
[wander]: https://steamcommunity.com/app/3624140/negativereviews/?browsefilter=toprated&filterLanguage=english
[zombie]: https://steamcommunity.com/app/220820/negativereviews/?browsefilter=toprated&filterLanguage=english
[earl]: https://steamcommunity.com/app/2292010/positivereviews/?browsefilter=toprated&filterLanguage=english
[yle]: https://yle.fi/a/3-6376070
[mtv]: https://www.mtvuutiset.fi/artikkeli/suomalaisen-hittipelin-tekija-miljoonat-lataukset-eivat-ole-vain-tuuria/2368820
[death]: https://steamcommunity.com/app/2273980/negativereviews/?browsefilter=toprated&filterLanguage=english
[deathdev]: https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/6240387642450662153
[horse]: https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/5322753221338310975
[thr2]: https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/1851095567568894
[thr60]: https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/6474562312199483561
[xmorph]: https://www.gamedeveloper.com/design/combining-tower-defense-with-a-shooter-game-design-implications
[vice]: https://www.vice.com/en/article/orcs-must-die-deathtrap-combines-tower-defense-with-roguelikes-so-we-combined-a-review-with-an-interview
[brutal]: https://mixnmojo.com/features/sitefeatures/Relitigating-Brutal-Legend/4
[mafia]: https://steamcommunity.com/stats/1030840/achievements
[mafdev]: https://mafia.2k.com/news/mafia-race-mission-remake/
[rage]: https://steamcommunity.com/stats/9200/achievements
[bbr]: https://steamcommunity.com/app/1230800/negativereviews/?browsefilter=toprated&filterLanguage=english
[vu]: https://www.vectorunit.com/blog-posts/2019/2/04/bbr2-112-powerup-rebalancing-guide
[demo]: https://howtomarketagame.com/2022/10/26/what-is-a-good-median-play-time-for-a-demo-benchmark/
[throne]: https://steamcommunity.com/stats/2239150/achievements
[pg]: https://www.pocketgamer.com/beach-buggy-racing/review
[faulkner]: https://doi.org/10.3758%2fBF03195514
[garbage]: https://store.steampowered.com/app/2530870/GARBAGE_COUNTRY/
