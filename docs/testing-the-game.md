# Testing and balancing the game automatically

**Research, 23 December 2026.** Read on `main` at `4320aa5` and `package-c` at `3ff9e6b`.

**Since then:** numbers 1 and 2 of the list are a patch, see [version-check.md](version-check.md). Numbers 5 and 6 are built, see [play-log.md](play-log.md). Number 3 and the rest are only ideas.

## In short

The game already has most of the hard parts: a fast simulation, a bot that plays whole rounds in the real game, a test driver and a menu tester. What's missing is mostly **what happens with their results**. A bad test round doesn't stop a new version, the rounds you play yourself aren't recorded, and the simulation has only been compared with three real rounds.

**The top five, in this order:**

1. **Let a bad test stop a new desktop version**, and compare its speed with the old one.
2. **Keep logs and crash files** in a place that new versions don't delete.
3. **Let the bot play whole rounds in the real game without a picture,** and check the simulation against them.
4. **Give simulated players random mixes,** and let a small calculation rank every weapon and effect at once.
5. **Record your own rounds** on your PC, with at most two short questions afterwards.

### How to read this

- **[Fact]** comes from a linked source. **[Code]** was read in the repo. **[Measured]** comes from trial runs on a copy of the simulation. **[Idea]** is a proposal.
- Web pages were read through a tool that summarises them, so there are no word-for-word quotes here.
- A claim with one source says so, or is listed under [What I couldn't confirm](#what-i-couldnt-confirm).
- Effort is a guess: **small** means mostly scripts, **medium** means some game code, **large** means a project of its own.

---

## 1. What's there today

| Tool | What it does | What's missing |
|---|---|---|
| Simulation (`sim/`) | Thousands of rounds in minutes, three ways of playing, every weapon | Compared with only three real rounds, and tables often rest on 14 to 60 rounds per row |
| Bot in the game (`-RoundTest`) | Plays whole rounds, records wins, damage by source, weapons, speed, stuck places | No script to start it, no red or green result |
| Test driver (`Test-Drive.ps1`) | Drives every jump and road without a window, faster than real time | Only drives, no fights |
| Menu tester (`Test-Menus.ps1`) | Opens every page, breaks a save on purpose, reports failure properly | Pictures aren't compared with earlier ones |
| Check before a new version (`Build.ps1`) | Three short drives and 45 seconds of a round in the finished game | See below |

**Gaps I checked in the code:**

- **The check before a new version nearly always passes.** It wants three drives to exist and a results folder to exist. It never reads whether a drive failed, where the car got stuck, or how the round went. Even a crash may go unnoticed, because Windows PowerShell often returns no exit code the way the game is started there.
- **Speed is never checked,** although `-RoundTest=crowd` already measures it.
- **Logs disappear.** The finished game writes them inside its own folder, and `Build.ps1` deletes the folder from two versions ago.
- **Ten bot rounds in one start share one game seed** (`RoundGame.cpp:36`, `:120`), so they're less varied than ten separate starts.
- **The game's bot and the simulation differ in skill:** 0.6 against 0.5 unless you pass `-Skill=0.5`.
- **The bot knows only four towers** (`RoundTest.cpp:28`). As soon as one of the five new towers is `Ready`, it treats it like a water cannon when choosing. Fix this first, or its results with new towers mean little.
- **A simulated wave that never ends counts as a loss.** `sim/game.mjs` marks it as `stuck`, but no report shows it.

---

## 2. What to build next, ranked

| # | What | Effort | What you get |
|---:|---|---|---|
| 1 | Red or green before every desktop version, with a speed comparison | Small | A broken or slower version never reaches your desktop unnoticed |
| 2 | Keep logs and crash files, stamp every version | Small | After a crash, an agent can find out why |
| 3 | Whole bot rounds without a picture, compared with the simulation | Small to medium | We know which simulated numbers to trust |
| 4 | Random mixes in the simulation | Small, a trial script exists | One ranking of every weapon and effect, with honest error bars |
| 5 | Record your own rounds, two questions at most | Medium | The only real data about a person playing |
| 6 | Rules that must always be true, checked every second | Small to medium | Finds stuck surfers, cars off the map and impossible numbers |
| 7 | Hunt for broken builds, then send them into endless | Small, after 4 | Finds the mix that never dies |
| 8 | A three-hour run | Small, after 3 and 6 | Finds memory that keeps growing and slowdowns |
| 9 | Picture comparison | Medium | Finds missing models, black materials and broken signs |
| 10 | A careless random driver heading for places nobody visited | Medium | Finds holes in the map and places without a way out |

**Not worth it now:** Unreal's Gauntlet and its performance plugin, a self-learning AI player, language models that play the game, and a third version of the rules. Reasons are in section 4.

---

## 3. How each check would look

### 1. Red or green before a new version

[Idea] `Build.ps1` reads the result files that already exist. **Red, so the old version stays,** when:

- a drive failed or the car needed rescuing in one of the three drives
- the round took too long, is missing or has the same stuck place twice
- the log has an `Error:` line that isn't on a short list of known ones

Better than 45 seconds: one whole round. If running without a picture is as fast as hoped (check 3), that costs a few minutes.

**The speed part:**

1. Run `-RoundTest=crowd` in the old and new version by turns: old, new, old, new, old, new. Same resolution, and nothing else heavy running.
2. Take the middle of the three results for normal speed and for the slowest 1% of frames.
3. **Yellow** when the new one is 5% slower, or 10% slower in the slowest 1%, *and* that's more than the old version's own ups and downs. Run once more before believing it.
4. Also compare with one fixed older version. Otherwise ten small losses slip through one by one.
5. Write down package size, loading time and memory too.

- Never measure speed with `-UseFixedTimeStep`. The clock then shows the fixed step, not the real speed [Code].
- Running by turns is the usual way to cancel heat and background noise. [Fact, two tools say so: [perfgate](https://docs.rs/crate/perfgate-paired/latest), [zenbench](https://docs.rs/crate/zenbench/0.1.1/source/METHODOLOGY.md)]
- The 5 and 10% are my starting guesses. I found no studio that publishes its limits.
- **First-start stutter needs its own run** with `-clearPSODriverCache`, because the graphics driver otherwise hides it. [Fact, [Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/pso-precaching-for-unreal-engine)]
- Unreal's CSV profiler gives more detail, and `frame_report.py` already reads it. One developer reports that a finished 5.8.2 game crashed on closing after such a recording. So don't let that exit code count until it's tried on 5.9. [Fact, one report: [forum](https://forums.unrealengine.com/t/ue-5-8-2-win64-development-csv-profiler-worker-faults-during-normal-shutdown-after-a-completed-capture/2875355)]

### 2. Keep logs and crash files

[Idea]

1. **Start the desktop shortcut with `-userdir=`** and a fixed folder, so logs survive new versions. Check first that picture settings don't move by surprise.
2. **Stamp every version** with date and commit, visible on the title screen.
3. **Pass `-CrashReporter` when packaging.** Epic's crash tool is left out of finished games unless you ask for it. [Fact, [Epic](https://dev.epicgames.com/documentation/unreal-engine/crash-reporting-in-unreal-engine)] From the command line the project setting alone wasn't enough for two developers, the flag was. [Fact: [one](https://forums.unrealengine.com/t/adding-crashreportclient-exe-to-shipping-win64-build/2716509), [two](https://forums.unrealengine.com/t/crashreportclient-not-being-staged-in-packaged-build/1942448)]
4. **Keep the `.pdb` file of the last five versions.** Without the matching one, a crash file is hard to read.
5. **Write a small "still running" file** and delete it on a normal exit, Alt+F4 included. If it's there at the next start, the last session ended badly, even when no crash file exists.
6. **Crash it on purpose once** and see what gets written.

Everything stays on the PC. Services like Sentry or BugSplat have free plans, but only make sense once strangers play.

### 3. Whole rounds in the real game, compared with the simulation

**What's known:** three real bot rounds were compared with the simulation (`docs/balance.md` on `package-c`). XP, crowd sizes, speed and boosting fit. Three things didn't: the buggy does less of the damage, gets hit less, and rounds take longer. `package-c` has since copied the game's hit rule.

[Idea] The steps:

1. **Write `Test-Round.ps1`** like `Test-Drive.ps1`: no picture, fixed steps, one start per seed, `-Skill=0.5`. Then time one round. The driving tests seem to run many times faster than real time. Nobody has measured whole rounds yet.
2. **Run eight tiny scenes in both:** nobody plays, one kite, shots per minute, a parked car in 120 surfers, a car driving through 60, one tower, one weapon, a boss against one tower. Counts should match exactly, damage within 10%.
3. **Then 24 rounds on hard,** eight for each way of playing, against 300 simulated ones each.
4. **Decide the limits before looking:** 10% for speed and timing, 25% for damage and kills, 35% for car health lost, 20 points for wins. The answer is "fits", "doesn't fit" or "can't tell". **"Can't tell" isn't a pass.**
5. **Fix the first rule that differs,** then compare again on new seeds.

**Don't start with win rates.** They need the most rounds. How many real rounds it takes to confirm a match within 20% [Measured from the spread in 1,200 simulated rounds]:

| Number | Real rounds |
|---|---:|
| Speed, timing of the first five waves | 1 to 3 |
| Length of a round | 6 |
| Kills and XP | 14 to 17 |
| Buggy's share of the damage | 32 |
| Car health lost | 53 |
| Tank health lost | 240 |

Win rate within 10 points takes 110 to 215.

**What others do:**

- Set the needed accuracy for the purpose first, then test. [Fact, [Sargent](https://www.informs-sim.org/wsc05papers/014.pdf)]
- "No clear difference found" doesn't prove that two things match. [Fact, two sources: [Lakens](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/), [Robinson and Froese](https://digitalcommons.mtu.edu/michigantech-p/6306)]
- Even the maker of Candy Crush, with real player data to correct its bot, was still 4 to 7 points off on average. [Fact, [paper](https://www.gwern.net/doc/reinforcement-learning/imitation-learning/2018-gudmundsson.pdf)]
- The makers of The Talos Principle ran the real game without a picture, many times faster than a person plays. [Fact, [interview](https://blog.playstation.com/2015/09/25/the-talos-principle-on-ps4-designing-ai-to-test-a-game-about-ai/)]

**My recommendation:** the real game without a picture is the truth, the simulation is the quick filter. Hundreds of ideas go through the simulation, and the best two or three through the game.

### 4. Random mixes in the simulation

Today each table changes one thing at a time. [Idea] Instead, every simulated player gets three random weapons and two random effects. A simple calculation then works out how many points each one adds. Every round teaches something about five items at once.

**It works on a copy of the simulation** [Measured]: 16,000 rounds took 6 minutes on 4 cores and ranked 26 weapons and 15 effects to about ±1 point. On new seeds, the predicted best mix won 90%, a middle one 61% and the predicted worst 18%.

**A second trial with the newest numbers** [Measured on `package-c`]: 4,000 rounds in 7 minutes, hard, coast, new buggy, surfers leave the roads, enemy health ×1.6. Each number is points of winning compared with the average item, about ±2 points.

| | Strongest | Weakest |
|---|---|---|
| Weapons | Whale drop +11, Crab crew +10, UFO +8, Bubble blower +7 | Fire trail −10, Rubber duck army −9, Lightning link −7, Laser headlights −6 |
| Effects | Air time +9, Bounce +8, Armor +7, Critical hits +6 | Giant mode −13, Lucky −9, Magnet −6, Last stand −5 |

- **It holds on new seeds:** a mix of the best won 88%, a middle one 67%, a mix of the worst 24%, 180 rounds each and about the same for all three ways of playing.
- **It found the merges by itself.** Nobody told it which weapons belong together. Pairs that merge did about 15 points better (±2) than their two weapons alone would explain. The strongest was Ghost cars with Roof tower. Played again on new seeds it won 77%, where about 60% was expected.
- **Slip and slide (−3), Storm grid (+4) and Kraken (+7) showed no clear gain,** each ±7 to 9. That's a reason to test them again, not a verdict.
- **Fire trail and Lightning link** are near the bottom here, in the first trial and in an earlier balance test. That makes them the safest leads.
- **Seagulls** were first in the first trial and only +5 here. Rankings depend on the version and the setup, so run this again after each big change.
- Giant mode and Lucky may be more fun than these numbers suggest. The simulation only counts wins.

Rules that keep it honest:

- **Aim for about half the rounds won,** by changing enemy health. If nearly everybody wins, differences disappear.
- **Test the top and bottom ten again on new seeds,** 600 rounds each. Never report the number that got an item picked.
- **Repeat for each way of playing.** Only trust what shows up in all of them.
- **Don't ask "who owned it at the end?"** Winners live longer and collect more, so everything looks good. In the trial the average weapon looked 10 points and the average effect 17 points too strong that way.

**How many rounds per side** to see a real difference four times out of five [Calculated, checked twice]:

| Win rate | To see 5 points | To see 10 points |
|---|---:|---:|
| 50% | about 1,560 | about 390 |
| 70% | about 1,250 | about 290 |
| 85% | about 690 | about 140 |

The best of 126 equal tower sets at 90 rounds looks 13 points better than average by pure luck. So today's tables with 14 to 60 rounds show big differences, not small ones.

### 5. Record your own rounds

[Idea] One small text file per session in `%LOCALAPPDATA%\WipeoutBuggy\Saved\Runs`, never sent anywhere, with an F1 page to switch it off.

| When | What's written down |
|---|---|
| Start | Version, seed, map, difficulty, car, towers, F1 values that differ, person or bot |
| Every chest | What was offered, what you took, how long you thought |
| Every wave | Time, tank and car health, what hurt them, flips, drift, boost, repairs, pauses, slowest frames |
| A key you press | "That was great" or "that annoyed me", with the place and the last 10 seconds |
| End | Why, damage by weapon, towers, and whether you started another round |

- The bot already collects most of this in `ARoundTest`. It has to move into shared code, so bot and person are measured the same way.
- **Rounds with F1 cheats get a mark** and don't count for balance.
- **The number that matters most:** how much car damage you take per minute. `docs/balance.md` says that if real players get hit twice as often as simulated ones, every win rate is too high.
- One person's win rates and picks aren't statistics. Read single rounds, not averages.

### 6. Rules that must always be true

[Idea] While a bot plays, check once a second, and save time, place and a picture when one breaks:

- the car's position is a real number and on the map
- health and XP are never below zero or above the maximum
- never more surfers than allowed
- tank damage equals the sum of its causes
- a wave doesn't hang without living surfers
- **no surfer stands within 2 m for 15 seconds without a reason,** which matters most now that they leave the roads
- the car gets closer to its goal within 10 seconds. Today only standing still counts, not driving in circles

### 7. Broken builds and endless

[Idea] Start with the best items from check 4, swap one at a time, and drop losers early. Send the winners into endless. **The warning sign is a mix that survives far longer than all others,** not one that wins often.

- **Overpowered isn't automatically bad.** The Slay the Spire team was fine with rare mixes that are hard to put together. [Fact, from two summaries of the same talk, not the talk itself: [1](https://lilys.ai/notes/138321), [2](https://briefread.pages.dev/en-GB/summary/slay-the-spire-metrics-driven-design)]
- **Endless does end today.** In four mixes with 60 rounds each, the longest reached wave 29. [Measured on `main`]
- **Give every pair of items one round, only to look for crashes.** Nearly all software failures come from one item or a few together, mostly one or two. [Fact, [NIST](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/interactions-involved-in-software-failures)] One round says nothing about strength.

### 8 to 10. Later

- **Three-hour run:** after each round, note memory, number of objects and slowest frames. Red when they still grow after the third round. Do it once with a picture, because graphics memory doesn't show without one.
- **Pictures:** a few fixed scenes with the same camera and seed, crowd and water frozen. The game's edge smoothing changes every pixel a little, so switch it off for these. [Fact, [Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/screenshot-comparison-tool-in-unreal-engine)] A program finds the differences, an agent describes them, and nothing gets blocked automatically.
- **Random driver:** Ubisoft's bots for The Division flagged places they couldn't leave, and logged frame rate and memory every night. They missed whatever lay off their fixed path. [Fact, [article](https://www.gamedeveloper.com/design/the-secret-ai-testers-inside-tom-clancy-s-the-division)]

---

## 4. What studios do, and what to skip

**Balancing**

- **Slay the Spire** recorded every choice and looked mostly at two numbers: how often a card is taken when it's offered, and how often it's in winning decks. The team also says that numbers don't tell them how things feel. [Fact, [article](https://gamedeveloper.com/design/how-i-slay-the-spire-i-s-devs-use-data-to-balance-their-roguelike-deck-builder)]
- **Clash Royale** looks mostly at use and win rates, and leaves the question of what's healthy to experience. [Fact, [article](https://www.gamedeveloper.com/design/-i-clash-royale-i-s-card-balancing-guru-leans-less-on-metrics-more-on-design-intuition)]
- **League of Legends** weakens a character that's too strong for *any* of four skill groups, and strengthens one only if it's too weak for *all*. [Fact, [Riot](https://www.leagueoflegends.com/en-us/news/dev/dev-balance-framework-update/)] Good rule for our three ways of playing. [Idea]
- **Small teams use simple bots** and trust them for "easier or harder, and where do people die", not for fun. [Fact, one developer: [forum](https://forum.godotengine.org/t/tuning-a-card-roguelike-with-a-bot-120-seeded-runs-per-change-and-the-number-that-mattered-most/146538)]
- **Bots can predict difficulty.** In one puzzle game, bot and human results for 168 levels went together strongly (0.80 out of 1). [Fact, [paper](https://arxiv.org/pdf/2107.12061)]

**Skip for now**

| Tool | Why |
|---|---|
| Gauntlet | Starts the game and watches for crashes. `Build.ps1` with the patch does that |
| Unreal's performance plugin | Parts are experimental, and in April 2026 needed scripts were missing in the ready-made engine. [Fact, [forum](https://forums.unrealengine.com/t/support-for-automated-performance-tests-in-prebuilt-engine/2719357)] I don't know if 5.9 changed that |
| Unreal's test framework | Fine for pure calculations such as prices and saves. The game's own tests do the rest |
| Self-learning players | EA's found real holes in maps, but needed over 50 million frames. [Fact, [paper](https://arxiv.org/pdf/2103.15819.pdf)] |
| Language models as players | In one study about 30% of their reports were false alarms. [Fact, [paper](https://arxiv.org/html/2509.22170v1)] |

**Worth a try in 5.9:** agents can now read Unreal's detailed speed recordings directly. It's experimental, but good for finding *why* something is slow. [Fact, [Epic](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes?lang=de)]

---

## 5. What only a person can judge

- **Fun.** Across 979 games built by AI, the automatic score hardly matched what people thought (0.17 out of 1). It was useful for sorting out broken ones. [Fact, one paper: [link](https://arxiv.org/pdf/2611.38800)]
- **Humor.** AI models picked the same funniest card as people 13 to 18% of the time, where guessing gives 10%. They agreed with *each other* more often. **So five agents laughing is one opinion.** [Fact, one paper: [link](https://arxiv.org/html/2604.08757v1)]
- **Handling, sound and dizziness.** I found no good study on machines judging these.

**You're a good judge** of feel, humor, annoyance and direction. **You're a poor judge** of whether a beginner understands the game or finds it too hard, because you know it too well. That needs a few fresh people.

**Compare blind when it's about feel.** In two small studies, people felt more drawn into a game because of a feature that didn't exist. They had only been told about it. [Fact, [paper](https://www-users.york.ac.uk/~pc530/pubs/Denisova2_CHIPLAY15.pdf)] F1 already has three setups. A "surprise me" line could pick A or B in secret and reveal it afterwards. [Idea]

### Questions for your own play tests

At most two after a round, before the results show. Only ask one while a decision hangs on it.

| | Question | What it decides |
|---:|---|---|
| 1 | The first minute in a brand-new car: fun or lame? | `EngineAccel` of the new car |
| 2 | The bounce after a landing: funny, fine or annoying? | `Damping`, 0.7 or 0.8 |
| 3 | What hurt you most? | Compared with the record. Wrong twice means the warning is too weak |
| 4 | Did you notice the new road in time? | The signal for new roads |
| 5 | The last wave: boring, tense or unfair? | Its surfers' health, up, same or down |
| 6 | Was stopping to build a nice break or in the way? | Pause, slow motion or building between waves only |
| 7 | What made you laugh, if anything? | Which jokes grow |
| 8 | What annoyed you most? | First thing on the next work list |

Whether you start another round needs no question. The record shows it.

---

## What I couldn't confirm

- **How fast a whole round runs without a picture.** Only driving tests have done it so far.
- **Whether the finished game writes a crash file today.** Crashing it once on purpose answers that.
- **Whether the CSV profiler's commands still work the same in 5.9.** The page I could open is for 4.27.
- **How racing studios test tracks with bots,** and whether Vampire Survivors, Brotato, Hades or Monster Train use bots at all. I found nothing solid.
- **Several facts rest on one source:** Riot, Clash Royale, EA, the language-model studies and the two "only people can judge" papers.
- **The trial runs** use simulated players and the simulation's own mistakes. Treat them as leads.
