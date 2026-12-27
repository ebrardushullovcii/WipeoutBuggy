# The first round for a new player

**A plan to build from. Not decided by the owner.** 23 December 2026. The owner has decided that waves [come by themselves](nonstop-waves.md) (this plan was written before that), that pausing to build is instant, that a chest pauses the game when the car touches it, and that warnings are only for things you can't see. Those stay. Everything else here is our suggestion, every number can change after playing, and nobody has played it yet.

**Why:** nothing in the game explains boost, building, loot or merging yet.

**Built since:** the five short waves are [the tutorial](first-hour.md#the-tutorial), in the main menu and offered once to new players, with today's numbers and a shorter list of tips. The skipped menus, the glowing square and the planned chest aren't built.

## In short

- **The first time you press Play, you're driving.** No map, difficulty, driver or tower screens. Those come from the second round on.
- **The first round has 5 waves of its own** on the coast, on easy, with the buggy and Nana. About 5 minutes of fighting, 8 to 9 with building and picking.
- **Each wave adds one thing:** driving, then a tower and a chest, then a second road, then jumping at kites, then the surf van.
- **You learn by doing it.** One tip at a time, at most 7 words, with your own key in front. It appears when it's useful and goes when you've done it. If you do it without help, you never see the tip.
- **You can skip it** on the title and in the pause menu, and play it again from the settings.
- **The wave table is tested** in the simulation and ready to apply: [waves-and-sim.patch](first-round/waves-and-sim.patch). The tips are in [lessons.csv](first-round/lessons.csv).

## What happens when

Times include building and picking. They're estimates on top of simulated waves.

| Time | What happens | What the player does | New |
|---|---|---|---|
| **0:00** | Play. The buggy stands on the Shipwreck road beside the tank. The first surfers are already walking towards it | Drives | Driving |
| **0:10** | The first surfers fly, all in one hit | Keeps going | The car shoots by itself |
| **0:35** | Wave 1 is over. One square beside the road glows | Builds a water cannon | Building |
| **1:10** | Wave 2 starts farther away, so there's an empty stretch first | Boosts | Boost |
| **1:30** | The first chest, next to the road | Drives through it, picks 1 of 3 | Loot |
| **2:10** | The Beacon road opens. A square there glows | Builds a second tower | Towers hold the places you can't be |
| **2:45** | Wave 3 on two roads, two chests | Takes one road, the towers take the other | Choosing where to be |
| **4:05** | The first tower gets an arrow | Pays for one upgrade | Upgrades |
| **4:35** | Wave 4, the biggest crowd so far, with kite surfers who fly to the tank | Jumps into them | Jumps and flips |
| **6:05** | A quiet moment. The wave sign shows the surf van | Spends what's left | The wave sign |
| **6:30** | **The surf van,** with 140 surfers around it | Dodges it, hits it, finishes the crowd | The big moment |
| **8:10** | Won. The tank cheers | | |
| **8:30** | Points, then one recipe: how to get a Tsunami | Buys the first garage level | Merging and the garage |
| **9:30** | "Pick a map" with everything open | Starts the first normal round | |

**Three moments must not slip:** the first surfer flies within 10 seconds, the first pick comes within 2 minutes, and the surf van arrives before minute 7.

## The tips

One line on a small enamel sign, attached to the thing it's about. The key comes from the player's own settings, and it changes at once when they switch between keyboard and gamepad.

| Tip | When it appears | Gone when |
|---|---|---|
| **W A D** Drive at them! | You haven't moved for 1.5 s | You drove 10 m |
| Get close. It shoots by itself. | Surfers within 40 m, and after 4 s still nobody hit | The first one flies |
| **B** Build a tower | Wave 1 is over | The first tower stands |
| Pick the glowing square | 4 s in the building view without picking | You pick one |
| **Shift** Boost! | Bar at least half full, nobody within 60 m | You boosted |
| Drive through it! | The first chest is in view, within 60 m | You opened it |
| **B** Build one on the new road | Wave 2 is over | A tower reaches the second road |
| **B** Upgrade this one | Wave 3 is over and you have the XP | You paid for one |
| **W** Hold it over a jump to flip | Wave 4, and you haven't landed a flip yet | You landed one |
| Jump into the kites! | The first kite surfer is in view | You hit one in the air |
| Free repairs | The car is below 50% for the first time | You got repaired |
| **Q** Hold, let go, throw! | Wave 3, a thick crowd in the ring. **Off until throwing is in the game** | You threw one |

**After the fact,** once each, because they explain a reward you just got:

- Flips fill your boost!
- Drifts fill your boost too!

**Only when you struggle,** as often as needed:

- **R** Back on track, when the car lies on its roof or is stuck for 2 seconds.
- It stopped turning? Swerve! After the van has rammed you once.

**What stays as it is:** "Bring them on" with its key, "PICK ONE!" on the chest screen, the arrow to the repair garage, and H for all controls.

### Rules for tips

1. **One at a time.** Back on track goes first, then the next lesson, then rewards.
2. **Quiet between tips:** 4 seconds. A sign stays at least 2 seconds so it doesn't flicker.
3. **Never in the way.** They keep the middle of the picture free, like the [screens](../art/screens/README.md) say, and never stop the game.
4. **After 8 seconds a sign shrinks** to its key and icon. It doesn't nag.
5. **Tips aren't warnings.** They show a new thing once. "Jump into the kites!" never comes back, so the owner's rule about warnings holds.
6. **Done is done.** Each finished lesson is saved in the profile. Losing or quitting never brings it back.
7. **No voice needed.** If a driver says something, it's a joke and not the only place a rule is explained.

## Merging

Nobody merges in the first round. The owner wants a merge to take a lot, so we only make people curious.

- **In the first chest,** one of the three cards is the effect Bigger area. Its row "Leads to: Tsunami" is already in the game.
- **After winning,** one picture shows the recipe with the parts you already found lit up: **Personal wave + Whale drop + Bigger area = Tsunami.** Below it: "Collect these next time!"
- **To compare,** an F1 switch gives you the Tsunami for the last wave. It might be the better big moment.

Merging two towers only comes in endless, so the first round doesn't mention it.

## First numbers

| Wave | Surfers | Others | Roads | Health | Damage | XP | Chests | Starts |
|---:|---:|---|---:|---:|---:|---:|---:|---|
| 1 | 30 over 10 s | | 1 | 0.433 | 0.3 | 0.4 | 0 | 40% down the road |
| 2 | 60 over 16 s | | 1 | 0.52 | 0.35 | 0.6 | 1 | 20% down the road |
| 3 | 90 over 20 s | | 2 | 1.3 | 0.5 | 0.6 | 2 | At the ship |
| 4 | 110 over 26 s | 6 kite surfers, 30 small ones | 2 | 2.3 | 0.8 | 0.7 | 2 | At the ship |
| 5 | 140 over 34 s | Surf van after 4 s | 2 | 3 | 1 | 1 | 2 | At the ship |

Easy then takes 10% off the counts, 25% off health and 30% off the van's health and all damage. You start with the usual 170 XP. That pays for the first tower (60 to 70), and what's left plus the next XP pays for the second.

**Places on the coast**
- **First tower: site 9,** 17 m from the Shipwreck road and well before the tank. The water cannon is already picked and reaches 38 m.
- **Second tower: site 14,** 15 m from the Beacon road.
- **First chest: Spray,** 10 m from the Shipwreck road, about halfway. If it needs a jump, put this one on the road instead.

**Nobody appears out of thin air.** In waves 1 and 2, put all groups on the road before the wave starts, one behind the other: the first at the share above, each later one 4 m farther back for every second it would come later. That's the same timing as in the table, and in wave 2 the last ones still come off the ship.

**The first chest is planned:** one new weapon, one level for the personal wave, and Bigger area. Every later chest is random as usual.

**The tank can't fall below 30% in waves 1 and 2,** so somebody who reads, looks around or fetches a drink doesn't lose.

### What the simulation says

100 rounds each, new buggy, a player who has never played, first tower only after wave 1. These players are simulated, so read them as "which is harder", not as a promise.

| Player | Wins | Seconds per wave | Tank health lost, of 1,000 |
|---|---:|---|---|
| Easy, mostly drives | 100% | 33 / 53 / 70 / 81 / 89 | 0 / 0 / 2 / 92 / 0 |
| Easy, drives and builds | 100% | 32 / 49 / 67 / 79 / 86 | 0 / 0 / 1 / 70 / 0 |
| Easy, mostly builds | 100% | 31 / 49 / 68 / 86 / 87 | 0 / 0 / 1 / 92 / 0 |
| Medium | 99% | 33 / 51 / 70 / 83 / 89 | 0 / 0 / 4 / 153 / 0 |
| Never opens a chest | 100% | 33 / 51 / 70 / 119 / 86 | 0 / 0 / 3 / 239 / 0 |
| Builds one tower only | 92% | 40 / 58 / 79 / 90 / 99 | 0 / 0 / 36 / 189 / 52 |
| Never builds | 27% | 68 / 84 / 99 / 96 / 127 | 10 / 29 / 217 / 372 / 374 |
| Builds, but parks the car | 4% | 33 / 54 / 131 / 270 / 83 | 0 / 0 / 302 / 941 / 0 |

- **You win if you do a bit of everything,** and you lose if you ignore the towers or the car. That's the lesson of the whole game.
- **The first surfer falls after 9 seconds.** Today it's 15 to 20, because the car has to drive to the ship first. Wave 1 takes about 32 seconds instead of 69.
- **The kites scratch the tank in wave 4.** That's on purpose. A tank that's never hit doesn't seem to need you.
- **The 30% floor and the planned chest aren't in the simulation.** Neither are the thrown items.

## Which version of the first minute

There are two versions of the personal wave to compare: **every 3.5 seconds,** as today, and **every 5 seconds, but harder.** This plan works with both.

- **They're equally strong.** In this first round, new players on easy won 100% with both. The first surfer falls after 9 seconds with both, and wave 1 takes 32 or 33 seconds.
- **"Harder" can't be seen in the first minute.** Those surfers fall in one hit anyway. What you notice is the longer wait, and a push of 2 m instead of 1.5 m.
- **The slower one lets more slip past.** At full speed you drive 60 m between two waves, or 86 m with the slower one. A car without towers loses 33 health at the tank in wave 1 instead of 10.

**Our suggestion:** keep 3.5 seconds and give it the bigger push of the other version. A new player sees more often that driving close is what works. **The owner decides** after playing wave 1 with each, best twice, with the switch on the F1 page Weapon habits. It comes with the next weapon code.

## Skipping and coming back

- **On the title,** a new player sees Play and below it, smaller, "I've played before". That goes straight to the maps with all tips off.
- **In the pause menu:** "No more tips" and "Skip to the maps".
- **In the settings,** page Comfort: Tips on or off, "Show all tips again" and "Play the first round again".
- **Quit in the middle?** Next time Play starts the first round again, without the tips you've finished.
- **Lost?** "Once more" starts it again. After the second loss, "Skip to the maps" stands next to it.
- **Old saves** with at least one round never see it by themselves.
- **It pays like a round:** 60 points for playing, 8 per wave, 40 for the van and 100 for winning, so 240. That buys the first engine level (60) and the second (130).
- **It gives no star and no first win on the map,** because it's shorter and easier than the real one. It would open the race otherwise.

## What to build

In this order. After step 2 it's already worth playing.

| | Step | Where | Size |
|---|---|---|---|
| **1** | **The waves.** Apply the patch. Teach `ARoundGame` the mode `First`: put the groups of waves 1 and 2 on the road with `FirstRoundStartShare1` and `2` from `rules`, and add the 30% floor for the tank in waves 1 and 2 | `RoundGame.cpp`: `StartWave`, `Tick`, `data/`, `sim/` | Small |
| **2** | **Straight into it.** Play on the title starts mode `First` when the first round isn't finished: Coast, Easy, buggy, Nana, water cannon, freezer, giant fan and lightning tower. Wave 1 starts by itself. The big controls sign stays off, H still shows it | `MenuScreens.cpp`: `Play`, `IsNew`, `RoundScreens.cpp`: `bHelp`, `Profile` | Small |
| **3** | **The tips.** Read `lessons.csv`, show one sign at a time, save what's done. `FGameSettings::Hint` already gives the right key | New `Lessons.cpp` and `.h`, painted by `RoundScreens` with `SignKit` | Medium |
| **4** | **Glowing square, planned chest.** Site 9, then 14, with the water cannon picked in the building view. The first chest at Spray with its three cards | `RoundScreens.cpp`, `LootField`: `PlanWave`, `Drop`, `Open` | Medium |
| **5** | **The end.** Recipe picture on the results, no star, garage as usual | `MenuResults.cpp`, `Profile::FinishRound` | Small |
| **6** | **Skip, settings, F1** and the list of times below | `MenuScreens`, `MenuSettings`, `TunePages` | Small |

`Mode` is one value for the whole game, so set it back to the usual list when the first round ends. Otherwise the second round has 5 small waves too.

**`lessons.csv` isn't in `data/` yet** because the game doesn't read it. When it moves there, add it to `data/README.md` and give `check-data.mjs` two rules: at most 8 words, and `Key` has to be a button from the settings.

### The F1 page "First round"

- Play the first round now
- Tips on or off
- Show one tip now, any of them
- Forget all tips
- Wait before a tip, quiet time between tips, how long a tip stays big
- How far down the road waves 1 and 2 start
- How far the tank can fall in waves 1 and 2
- Tsunami for the last wave, on or off
- When each thing happened in this round

### Write down when things happen

One line per round in the `Saved` folder on the player's own computer. Nothing is sent anywhere. It holds the seconds until: first move, first surfer hit, first tower, first chest, first boost, first flip, first upgrade, first repair, each wave, the van, and the end or quitting. It also says which tips were shown and which were never needed.

### Done when

- [ ] A new profile goes from Play to driving with one press, within 5 seconds after loading.
- [ ] Without touching anything for a minute, only "Drive at them!" is on screen and the round isn't lost.
- [ ] A player who does everything unasked sees no lessons, only the two reward lines.
- [ ] Every tip shows the changed key after remapping, and the gamepad button after touching the gamepad.
- [ ] No tip covers the car, a chest screen or a sign at 80% and 120% HUD size.
- [ ] After quitting in wave 3, finished tips don't come back.
- [ ] After the first round, Play leads to map, difficulty, driver and car, and the round has all its waves.
- [ ] The automatic round plays mode `First` from start to end.

## Try it with real people

Three to five people who haven't seen the game, one at a time, without help. Don't answer questions, write them down.

| Watch | Good | Change it when |
|---|---|---|
| First surfer flies | within 10 s | later than 20 s |
| First tower stands | within 90 s | anyone needs over 2 minutes |
| Boost used | in wave 2 | two people never use it |
| Stands still in a wave | never over 10 s | it happens to two people at the same spot |
| Laughs or says something | in the first minute | nobody does before the van |
| Afterwards: "What do towers do?" | "They hold the other road" | they don't know |
| **"Another round?"** | they start one | they put it down |

## For the owner to decide

1. **Skip the menus once,** or show map, difficulty and car from the first start? We'd skip them.
2. **Wave 1 starts by itself.** Decided since then: all waves come [by themselves](nonstop-waves.md).
3. **No star for the first round.** We'd leave it out.
4. **Tsunami on loan** for the last wave? We'd leave it off and compare with F1.

## Where the ideas come from

- **At most 8 words, one thing at a time, by doing it:** the designer of Plants vs. Zombies on [how he taught it](https://www.gamedeveloper.com/design/gdc-2012-10-tutorial-tips-from-i-plants-vs-zombies-i-creator-george-fan).
- **Teach during play in a complex game:** a [study with over 45,000 players](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/chi2012.pdf) found 29% more play time in the one complex game it tested, and no gain in the two simple ones.
- **Teach when it's calm, and again later:** what Valve learned from [Portal's testers](https://theportalwiki.com/wiki/Portal_developer_commentary).
- **Show the towers early:** the demo of Brütal Legend left out its strategy half, and its maker [had to explain it afterwards](https://kotaku.com/tim-schafer-explains-how-to-play-brutal-legend-453112113).
- **A short first wave:** [Brotato's](https://brotato.wiki.spellsandguns.com/Waves) lasts 20 seconds and grows by 5 seconds each time.

The timeline, the words and all numbers are ours, not theirs.
