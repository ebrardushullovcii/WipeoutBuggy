# Proposals

The details behind the decisions in the [game plan](game-plan.md).

**Decided on 23 December 2026:** all five towers (A), one trick button per car (B), the shrines and secrets (D), the driver unlocks (E), and unlocking with stars, points and challenges (F). The game starts with **three maps**: the hilly coast, the red canyon and the giant dam. More follow later.

**Also decided:** the twelve merged towers (C), more may follow later, and four very different jobs for four tower paths that used to be alike (H).

Endless mode (G) got its rules later, see [endless.md](endless.md). What's still open is in [decisions.md](decisions.md#still-open).

## The idea behind the towers

**Every new tower gets better when you do something fun with your car.** You ram one, drift around one, jump off one, aim one and run a taxi for one. They all work without you too, just not as well.

## A · Five towers

### A1 · Big Phony, the decoy

**A plywood water tank who thinks he's a movie star. Surfers fall for it, leave the road and sprint over to be near him. Ram him and he topples onto all of them, then bounces back up.**

**New:** he also throws Nana's Handbag. The newest version of all his upgrades and his merged towers is in [big-phony.md](big-phony.md).

| | Superstar: turn them around | Stuntman: fall on them |
|---|---|---|
| Tier 1 | Spotlights: fools them from farther away, and some run back | Boxing gloves for whoever pokes him |
| Tier 2 | Autographs: more fans fit in, and more run back | Crash helmet: takes much less damage, with room for more fans |
| Tier 3 | **Paparazzi:** camera flashes hurt, and they run the wrong way | **Wobble man:** topples onto the biggest bunch. Ram him to set it off |
| Tier 4 | Fan club: goose knights visit him too, and fans take friends along | Ten-ton bottom: swings both ways |
| Tier 5 | Souvenir shop: fans who run back drop XP | Firework shorts |
| Tier 6 | **World Premiere:** a whole road runs back to put on something nice | **Blockbuster:** rockets into the sky and lands on the biggest crowd on the map |

### A2 · Kicker, the ramp tower

**A kangaroo stunt coach. You drive between her sneakers and fly. The better your flips, the faster her kid shoots from the pouch.**

| | Stunt show: you're the weapon | Kickboxer: she's the weapon |
|---|---|---|
| Tier 1 | Springy ramp: higher and farther | Better aim |
| Tier 2 | Score cards: every flip makes her shoot faster | Heavy coconuts |
| Tier 3 | **Ring of fire:** jump through it, land with a fiery blast | **Bowling kick:** kicks a surfer into everyone behind |
| Tier 4 | Ooooh! Surfers stop and stare while you fly over | One-two: two kicks at once |
| Tier 5 | Stunt team: three stunt buggies jump with you | Heavy bowling: kicks the big ones too |
| Tier 6 | **Perfect Ten:** every flip makes the landing bigger | **Golden Boot:** kicks the strongest one down the entire road |

### A3 · Glare, the lighthouse

**One huge eye that never blinks. Her beam sets surfers on fire, and it follows your car, so you aim it by driving.** She also helps other towers reach farther, right from the start.

| | Searchlight: burn them | Lookout: help everyone |
|---|---|---|
| Tier 1 | Brighter bulb | Binoculars: nearby towers reach farther |
| Tier 2 | Follow spot: the beam follows your car | Signal flags: helps towers farther away |
| Tier 3 | **Magnifying glass:** one very hot spot | **Caught in the light:** lit surfers take more damage from everything |
| Tier 4 | Sunburn is contagious | High beams: your weapons cover more ground |
| Tier 5 | Second eye: one follows you, one watches the road | Foghorn: one honk and every nearby tower shoots again |
| Tier 6 | **High Noon:** she turns into a small sun | **All-Seeing Eye:** every tower on the map reaches much farther |

### A4 · Gurgle, the whirlpool

**A posh toilet with a crown. He opens a whirlpool in the road that pulls surfers together, and it spins faster when you drift next to it.** Everything else you own loves a crowd in one spot.

| | Spin cycle: stop them, then hurt them more | Plughole: get rid of them |
|---|---|---|
| Tier 1 | Wider bowl, and everything hurts them more afterwards | Strong pull |
| Tier 2 | Stir it up: drift to make it bigger and faster | Soaked: everyone comes out wet, which lightning loves |
| Tier 3 | **Double flush:** two whirlpools | **Plughole:** nearly beaten surfers go straight down the drain |
| Tier 4 | Dizzy: they swing their boards around and hit each other | Big gulp: swallows the strongest one |
| Tier 5 | Heavy duty: holds the big ones too and washes off their armor | Blocked pipes: they come back up as geysers |
| Tier 6 | **Maelstrom:** swallows the whole road | **Royal Flush:** flushes even a boss back to the start |

### A5 · Whistler, the lifeguard post

**A strict walrus whose lifeguards only run in slow motion. They carry surfers off and fix towers. Drive past and two of them hop on your roof, then jump off at the next crowd.**

| | Beach patrol: carry them off | Rescue: save everyone |
|---|---|---|
| Tier 1 | Double shift: a third lifeguard | First aid kit: repairs towers faster |
| Tier 2 | Tough swim caps: they last longer | Taxi! They hop on your car |
| Tier 3 | **Muscle Beach:** huge ones who carry off big surfers too | **Pit stop:** patches up your car as you pass |
| Tier 4 | Belly flop on arrival | Life jackets: towers take half the damage |
| Tier 5 | Beach closed: every nearby road at once | Rescue helicopter: helps anywhere on the map |
| Tier 6 | **The Big Hunk:** one giant carries off a whole armful, and wrestles bosses | **Nobody Gets Left Behind:** wrecked? The helicopter brings you back, once every four waves |

**Decided on 23 December 2026:**

- **His rescue is a passive on top of his normal work.** It must not be too good, and the long wait between two rescues is what keeps it fair. Today that's four waves (`RescueWaves`). If it needs tuning, change the wait first.
- **The tower itself is only middle strong,** because the rescue is worth so much.
- **At most as many of him as the map has entrances for surfers,** also in endless mode. Each one has its own wait. Keep the limit in the data, for example as a column in `towers`, so other towers can get one too. When it's reached, the building view says why: "One lifeguard per entrance is enough."

What every tier looks like is in [tower-designs.md](tower-designs.md).

## B · Cars

Each car gets one trick on its own button, a bonus for towers and a favorite ground. On its favorite ground, flips and drifts fill 40% more boost. For the monster truck only jumps and flips count, and for the tow truck only drifts, but those fill 60% more: rock and mud are almost nowhere on the maps, so both got a ground that is, and still don't feel like the others. Speed and grip stay exactly as you approved them.

| | Car | Trick | Tower bonus | Favorite ground |
|---|---|---|---|---|
| **B1** | Tow truck | **Hammer throw:** spins on the spot with everyone on its chain, then lets go | **Tows a tower to another square,** upgrades and all | Dirt roads, for drifts |
| **B2** | Buggy | **Crowd surfing:** puts its roof surfboard under the wheels and rides over everyone's heads | Good neighbor: towers near it fill their own bar 25% faster | Grass |
| **B3** | Ice cream truck | **Dropped scoop:** surfers fight over a giant scoop until it bursts | Queue here: surfers waiting for ice cream take 25% more damage from towers | Sand |
| **B4** | Monster truck | **Belly flop:** slams down out of a jump and leaves a crater | Bodyguard: towers near it take half the damage | Sand, for jumps |
| **B5** | Motorcycle | **Wheelie:** weapons fire 50% faster while you balance. Hold it too long and you fall on your back | Pizza delivery: race past a tower and it fires faster for 6 seconds | Dirt roads |

## C · Merged towers

Both towers keep everything they had and get one new power together.

| | Merged | From | The joke | The new power |
|---|---|---|---|---|
| **C1** | Wacky Walter | Fan + decoy | The dancing tube man from every car dealer | Nobody can look away until he slaps them into the sea |
| **C2** | Eel of Fortune | Water cannon + lightning | A game show nobody wants to win | Spins the wheel, and every wet surfer on the map gets a shock |
| **C3** | Free Samples | Freezer + decoy | It's never really free | Surfers lick the giant ice cream and get stuck by their tongues |
| **C4** | Dunk Tank | Water cannon + decoy | Three balls for a dollar | They line up to dunk him and get dunked instead |
| **C5** | Frankenfridge | Freezer + lightning | It's alive! And it needs defrosting | Its snowmen wake up and march down the road hugging people |
| **C6** | Bug Zapper | Lightning + decoy | Ooh, pretty light. *Bzzt* | Pulls everyone in and zaps them |
| **C7** | Car Wash | Water cannon + fan | Includes free wax | Giant brushes sweep a road clean. Drive through for full boost |
| **C8** | Snow Globe | Freezer + fan | A souvenir with real tourists inside | Traps everyone nearby and shakes them |
| **C9** | Bad Hair Day | Fan + lightning | A hair dryer set to maximum | Surfers get so charged that they stick together and zap each other |
| **C10** | Slushie Machine | Water cannon + freezer | Flavor: blue | A road full of slush, and everyone stuck to the waist |
| **C11** | Flume of Doom | Whirlpool + ramp tower | You must be this tall to ride | A 25 m water slide. Surfers get sucked in at the bottom and shot out at the top |
| **C12** | Speed Trap | Lighthouse + lifeguard post | NO RUNNING! She takes the photo, he writes the ticket | A whole road stops and looks guilty |

With these twelve, every set of four towers has at least one pair that can merge. Max Volume, the support tower, would bring two more, see [max-volume.md](max-volume.md#merging). With the [five new towers](new-towers.md#merging) that can't hold for every team any more, and eight more merges are suggested for them.

## D · Things to find

**Risky shrines.** Each works once per round.

| | Shrine | The challenge | The reward |
|---|---|---|---|
| **D1** | The Golden Duck | Put it on your roof and drive it to its pond. It never stops quacking, and every surfer within 80 m comes after you | Loot with three epic choices |
| **D2** | Wheel of Misfortune | Drive onto it and it spins twice: one blessing, one curse, like double jumps and square wheels | The curse ends after two waves, the blessing stays |
| **D3** | King of the Sandcastle | Stay on top for 30 seconds while everyone tries to push you off | A free upgrade for any tower |
| **D4** | Leap of Shame | Five hoops down a cliff in one jump. Miss, and the seagulls laugh at you | One of your weapons jumps to its highest level |

**Secrets**

- **D5 · A shopping cart** as a secret car. Its four wheels are hidden, see [F5](#f5--the-shopping-carts-wheels). One wheel always squeaks and pulls to the left.
- **D6 · Gnorman the garden gnome** as a secret tower. He's one meter tall, costs 1 XP and does nothing at all. Until a boss walks past.

## E · Drivers

| | Driver | Unlock |
|---|---|---|
| **E1** | Kevin the intern | From wave 3 on, do nothing for a whole wave and survive it |
| **E2** | Professor Puddle | Drive into the sea 10 times. For science |
| **E3** | Captain Crumbs | Hungry seagull: pick up 500 XP drops in one round |
| **E4** | Pinchy | Go sideways like a crab: drift for 10 minutes in total |
| **E5** | Big Tuna | Catch a big one: land on a boss |
| **E6** | DJ Coconut | Keep the beat: 6 jumps in a row with less than 4 seconds between them |
| **E7** | Sir Floats | A duel of honor: knock 50 knights off their geese with your car |
| **E8** | Lucky Lou | Get properly lost: visit 8 hidden places in one round |
| **E9** | Tina Torque | Win a map with at most one visit to the garage |

## F · How everything gets unlocked

**Stars open the towers, garage points buy cars and upgrades, and challenges bring the drivers.** Made for about 45 minutes at a time, which is one round, a race or a challenge, and a visit to the garage.

### F1 · Stars

Each map has four stars, so there are 12:

| Star | How |
|---|---|
| ★ | Win on easy |
| ★ | Win on medium |
| ★ | Win on hard |
| ★ | Survive 5 waves of endless mode after a win, on any difficulty |

A win on a harder difficulty also gives you the easier stars. So nobody has to play easy first.

| Stars | What you get |
|---:|---|
| 1 | **Big Phony, the decoy** |
| 3 | **Kicker, the ramp tower** |
| 6 | **Gurgle, the whirlpool** |
| 8 | **Whistler, the lifeguard post** |
| 10 | **Glare, the lighthouse** |

- **On the first day there are exactly four towers.** You bring all of them and have nothing to choose. The choice starts with your first win.
- **Maps don't need stars.** Win a map on any difficulty, then win the race to the next one. There's no way around the race, and you can try it as often as you like.

### F2 · Cars cost garage points

Motorcycle 2,000, monster truck 3,000, tow truck 4,000, ice cream truck 5,000. Every car has its own 40 garage levels.

**Try before you buy:** you can always drive a locked car around the garage yard.

### F3 · Every map brings three driver challenges

They only show up when the map opens, so there are always a few to work on and never nine at once.

| Coast | Redwater | Giant dam |
|---|---|---|
| Professor Puddle: 10 dives into the sea | Sir Floats: 50 knights | Captain Crumbs: 500 XP drops in one round |
| Kevin: do nothing for a wave | DJ Coconut: 6 jumps in a row | Big Tuna: land on a boss |
| Pinchy: 10 minutes of drifting | Lucky Lou: 8 hidden places | Tina Torque: win with one garage visit |

- **Sir Floats needs a small change:** the car's weapons have to count too. By ramming alone, a player knocks off one knight in about ten rounds. With weapons, 50 take about two rounds.
- **Captain Crumbs is just right:** a normal round has about 400 drops, and one in ten gets past 550.
- **Tina Torque is the hardest one.** With a new car it works in about 1 of 14 rounds, with a well upgraded one in 1 of 3 to 5.

### F4 · A sticker album

**The first time you get each of the 14 super weapons or merge each of the twelve pairs of towers, you get a sticker and 100 garage points.** It costs almost nothing to build and gives the late game something to look forward to, when maps, towers and drivers are done.

### F5 · The shopping cart's wheels

One on each of the three maps, and the fourth in the Salt Rush race, on the riskiest shortcut.

### What a player has, and when

From 12 simulated save games of an average player. An evening is one round of about 30 minutes, plus a race or the garage.

| After | Rounds | Stars | Maps | Extra towers | New drivers | New cars | Buggy levels (of 40) | Levels on other cars | Stickers (of 24) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 hour | 2 | 2 to 3 | 1 to 2 | 1 | 1 to 2 | 0 | 12 | 0 | 1 |
| 3 hours | 5 | 7 | 3 | 3 | 5 | 1 | 19 | 2 | 3 |
| 10 hours | 17 | 11 to 12 | 3 | 5 | 8 to 9 | 2 | 29 | 23 | 7 |
| 20 hours | 35 | 12 | 3 | 5 | 9 | 3 | 37 | 52 | 12 |

- **Something new in 9 of 10 evenings** during the first five hours. From hour 5 to 10 it's about every second evening, and later 3 of 10. The longest wait is about six evenings.
- **With garage levels, 9 of 10 evenings bring something,** all the way to hour 20.
- **The first five hours are the fullest:** all three maps, nearly all towers, most drivers and the first car. After that it's cars, stickers, the secrets and records in endless mode.
- **The ice cream truck comes after about 20 hours,** if you also upgrade your other cars. Whoever saves for it gets it much sooner.
- **Beginners and very good players hardly differ,** because beginners lose more but still earn points. Someone who mostly plays on easy reaches the dam after about 3 hours instead of 2, and ends up with 9 stars and four of the five towers.

**What these numbers don't know:** how long people really pause to build (I add a quarter to every round), how often they win a race, and how fast they manage the challenges that can't be simulated: Kevin, Professor Puddle, DJ Coconut, Lucky Lou and Big Tuna.

## G · Endless mode

After a win you can stay. Your win is safe.

- **Five waves in turns:** air raid, everything at once, heavy wave, everything at once, and the final boss again. From the tenth extra wave on, the halfway boss comes along with him.
- **Every wave is harder than the one before:** 16% more health, 5% more surfers and 8% more damage. At most 700 surfers are on the map.
- **How long people last:** usually 11 to 14 extra waves, about 20 to 25 minutes. One in ten gets past 17. Nearly everyone gets wrecked in the end, the tank rarely bursts.
- **The fourth star** takes five extra waves, including the boss.
- **Points:** 16 for each extra wave and 80 for every fifth, times the difficulty. That's about as much per minute as a new round, so you stay because it's fun, not because you have to.
- **This is where towers merge (C).** Two finished towers next to each other usually exist from about wave 15 to 20 on, so just when endless begins. Merging costs 1,500 XP. Buggy-focused players have thousands of XP left by then and nothing to spend them on, so it gives them a goal too. It's a show more than an advantage: a typical player lasts no longer with it, only the best tenth gets 2 to 4 waves further.

## H · Four paths, four jobs

**Decided.** Blizzard, Superstar, Spin cycle and Beach patrol used to do the same: hold a crowd in place. Now each one does something that none of the others can do.

| | Path | What only this one does | What you see | Pick it when |
|---|---|---|---|---|
| **H1** | Blizzard (freezer) | **Slows them for a long time.** The cold stays in their bones far down the road | They shiver, and now and then somebody slips and lands on their nose | your towers need more time |
| **H2** | Superstar (decoy) | **Turns them around.** Some of his fans run back towards the beach | "I forgot my autograph book!" | many towers stand along one road, because fans have to get past all of them again |
| **H3** | Spin cycle (whirlpool) | **Stops them for a moment, and then everything hurts more** | They come out dizzy, without their helmets, and bump into each other | you have something that hits hard |
| **H4** | Beach patrol (lifeguards) | **Carries them off, one by one.** It doesn't matter how tough somebody is, only how heavy | A sea lion throws a surfer over his shoulder and leaves in slow motion | a few tough ones always get through |

| Tier | Blizzard | Superstar | Spin cycle | Beach patrol |
|---|---|---|---|---|
| 1 | **Deep chill:** the cold lasts much longer | **Spotlights:** fools them from farther away, and one fan in four runs back | **Wider bowl:** bigger whirlpools, and whoever comes out takes more damage from everything | **Double shift:** a third lifeguard |
| 2 | **Icy roads:** the road around it is always slippery, and some fall on their nose | **Autographs:** more fans fit in the queue, and more of them run back | **Stir it up:** drift next to a whirlpool and it spins faster and wider | **Tough swim caps:** they last much longer |
| 3 | **Giant snowballs** that really hurt | **Paparazzi:** the flashes hurt everyone around him, and they run the wrong way for a moment | **Double flush:** two whirlpools at once | **Muscle Beach:** strong enough for tower breakers and crowd carriers |
| 4 | **Snowmen** stand along the road, and everyone who passes gets cold again | **Fan club:** goose knights fall for him too, and everyone who runs back takes a friend along | **Dizzy:** they swing their boards around and hit each other | **Belly flop:** every lifeguard arrives with one |
| 5 | **Snowstorm:** everyone in range is always cold and hurt, and only hits half as hard | **Souvenir shop:** fans who run back drop XP | **Heavy duty:** the big ones get stuck too, and their armor gets washed off | **Beach closed:** lifeguards on every nearby road at once |
| 6 | **Ice Age:** the whole map turns to ice for a few seconds, and everyone crawls | **World Premiere:** a whole road runs back to put on something nice | **Maelstrom:** swallows a whole road, and everything hurts twice as much in there | **The Big Hunk:** carries off a whole armful at once, and wrestles bosses |

**Rules**
- **Nobody walks forever:** fans run back about 80 m, not the whole road, and each surfer at most twice. When a wave is nearly over, nobody turns around anymore.
- **Extra damage doesn't add up.** Spin cycle, the lighthouse's Lookout path and the Ice beam all make things hurt more. Only the strongest one counts.
- **Bosses** get slowed and hurt more, but they never turn around. Only the Big Hunk can stop them.
- **The Freezer still freezes** on its other path, the Ice beam. So its two paths feel different too.

## What it costs to build

Most tiers use what the game already plans: push, slow, stop, pull, burn, areas and bonuses for other towers. This is new:

| New thing | For | Price |
|---|---|---|
| Surfers leave the road and gather around something | A1, B3, D1, D3 and four merged towers | Medium, and worth it |
| Helpers that stand on the road and carry surfers off | A5, C5, H4 | Large: needs a sea lion with its own moves |
| Surfers who run back up the road | H2 | Small |
| Dizzy surfers who hit each other | H3 | Small |
| A ramp inside a tower | A2 | Medium: has to feel right in a test drive |
| A beam that follows the car | A3 | Small |
| A whirlpool that pulls things together | A4 | Small |
| A kicked surfer who knocks over others | A2 | Small |
| Lifeguards riding on the car | A5 | Medium |
| Coming back after a wreck | A5 | Small |
| One trick button and five tricks | B | Medium. Crowd surfing and belly flop are the easiest |
| Moving a tower | B1 | Small in the building view, large while driving |
| Merging | C | One big new model for each pair |

**What I would build first:** the decoy, then the ramp tower.

## Did it work in the simulation?

Yes, with simulated players on hard. The details are in [balance.md](balance.md#the-five-new-towers).

- **No must-have and no dud.** There are 126 ways to bring 4 of the 9 towers. The four best sets win 70 to 78%, the four worst 54 to 67%.
- **The decoy and the water cannon help most:** sets with them win 6 to 8 points more often. Sets with one of the other new towers win 2 to 6 points less often.
- **All ten new paths work.** With one path in the lead, players win 52 to 83%, and with the first four towers 63 to 85%.
- **You don't have to ram the decoy.** Players who love it and players who never do it on purpose win equally often.
- **The car tricks are for fun, not for winning.** They made no difference we could measure. The tow truck and the ice cream truck can't be tested yet.
- **What it can't tell:** whether any of this is fun. The ramp especially needs a real test drive.
