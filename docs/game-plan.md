# Wipeout Buggy: game plan

**What's decided is in [decisions.md](decisions.md), and the newest decision wins.** This plan has the details behind it.

**In one line:** Megabonk in a buggy, with towers you build around the map.

Surfers want to break open your giant water tank to make the ultimate wave. You drive a buggy that keeps getting more ridiculous, while your towers hold the places you can't be.

**Inspirations:** Megabonk and Vampire Survivors (weapons and chaos), Bloons (maps, waves and towers), Beach Buggy Racing (look and races), Hill Climb Racing (hills and garage).

## The basics

- **Platform:** PC first. Phones are a maybe for later, so easy choices that keep that possible are welcome, but never at the cost of the PC version.
- **Players:** solo first, co-op maybe later
- **Map length:** about 25 minutes, 30 waves
- **Difficulty:** easy, medium or hard for each map, with better rewards for harder ones
- **Tone:** silly wipeouts with splashes and foam, no blood

## How you progress

1. Beat a map.
2. Stay for endless as long as you like. Every map has it.
3. Win the race to the next map.
4. The next map unlocks, and you can replay any map you've unlocked.
5. The last map for now is the giant dam, where you fight the surfer king riding the ultimate wave.

**Three maps to start with:** the hilly coast, the red canyon and the giant dam, with a race between each of them. More maps and races follow later, so adding one should only take its files and its rows in the tables.

**You keep:** map progress, garage points, car upgrades from the garage, and unlocked cars, drivers and towers.

**You lose when a round ends:** the towers you built, and the weapons and effects you found.

**How things get unlocked:** every map has four stars, for winning on easy, medium and hard, and for surviving five waves of endless. Stars open the five extra towers. A win on a map opens the race to the next one, on any difficulty, and you have to win that race. Cars cost garage points, and drivers come from challenges. The details are in the [proposals](proposals.md#f--how-everything-gets-unlocked).

## Playing a map

- Pick a car, a driver, 4 types of tower and 2 kinds of items to bring.
- Waves come by themselves, one after the other, with a few seconds in between. A setting lets you start each one yourself. See [nonstop-waves.md](nonstop-waves.md).
- Now and then Dustin the vacuum cleaner stands somewhere beside a road. Touch him and he sucks in all the XP on the map.
- Surfers start from 1 place at first, growing to 4 as the waves go on. From there, they spread out and come from all sides.
- There's a boss halfway through and a bigger one on the last wave.
- **Win:** clear all the waves.
- **Lose:** the water tank or your car is destroyed. Only Whistler, the lifeguard post, can bring a wrecked car back.
- **Endless:** optional after winning, on every map. It gives garage points and records, and can't undo your win.

A minimap shows the crowds, and arrows on the edge of the screen point to danger you can't see, like somebody at your tank. There are no warnings about what's near your car, because noticing that is part of the skill.

## Driving

**The driving is approved** as it is in the third test version, for a buggy with about two thirds of its upgrades. The default numbers stay, and new ideas can be tried in the F1 test menu first.

- Fun, bouncy arcade driving over big hills.
- **Moves:** boost, drift and air tricks. Landing tricks fills your boost, and bigger tricks fill more.
- **Speed:** 76 km/h without boost feels right for a buggy with about two thirds of its upgrades. Boost goes up to about 95 km/h and fills slowly enough that you don't always have it. A new car is slower, see [Cars](#cars).
- **Space** is the brake. With steering it drifts, which also slows you down a bit. While you hold it, you can swing from a drift on one side slowly over into one on the other, in about a second and a half.
- **In the air:** hold W to flip forward or S to flip backward, a bit under 2 seconds for a full turn. It only happens on jumps that are long enough, so small hops stay level. Letting go levels the car. A and D steer it slightly, and Space does nothing.
- **Never stuck:** nothing low stops the car, and if it gets caught anyway, the game frees it by itself.
- **Ground:** rock, sand and mud each change how the car drives.
- **Ramming** slows you down, so you can't just plow through a crowd. Giant mode is the exception for small surfers.
- **Repairs:** the base has a drive-thru garage only you can enter. It takes a few seconds, and the surfers keep attacking.

## Car weapons

Weapons fire automatically. They only come from loot, where you pick 1 of 3.

You can carry **6 weapons and 6 effects**. Weapons have 5 levels. Two maxed weapons plus the right effect merge into a super weapon, which frees up a weapon slot.

### How they should feel

Decided after research on Vampire Survivors, Megabonk, Bloons and others.

- **Strong from the first second.** In waves 1 and 2, the first surfers fall in one hit, and there are about three times as many of them.
- **Few heavy hits instead of many small ones** for weapons that work up close. In a car you drive past, so you usually get one hit. That one has to count.
- **Every weapon has its own taste.** No two weapons pick their targets the same way: sharks take loners, seagulls take flyers, crabs go for whoever attacks a tower, the UFO grabs the strongest, the octopus takes whoever is closest.
- **One that circles you, one that hits back, one that grows:** the flamingo flies around the car on a long rope, rubber ducks also burst when you get hit, and the beach ball gets a bit bigger all round long.
- **Small at first, huge at the end.** At level 1, every weapon is easy to recognize but small. It visibly grows with each level, and only the last one is the big, dramatic show. Super weapons grow too: the alien's mothership starts far smaller than a tower.
- **The buggy does about half of all damage** in the late waves, for somebody who drives and builds.

### Weapons

- **Personal wave:** surfers ride it and take damage
- **Fire trail:** boosting burns the ground
- **Meteor landing:** jumps end in a blast, and higher jumps make bigger ones
- **Ghost cars:** copies repeat your last few seconds of driving and shooting
- **Roof tower:** a mini version of one of your towers on your car
- **Loud speakers:** a shockwave on every beat
- **Tornado drift:** drifting in circles makes a tornado
- **Harpoon chain:** hooks surfers and drags them behind you
- **Lightning link:** electricity between your car and nearby towers
- **Coconut mortar:** bombs the biggest crowd
- **Saw wheels:** blades cut anyone beside you
- **Frost exhaust:** freezes whoever chases you
- **Boomerang surfboard:** flies out and comes back
- **Laser headlights:** burn everything ahead

### Steady weapons

They always shoot the closest surfer, all the time. Easy to understand, so they're good first weapons. Finished in the cloud, not tested in the game yet.

- **Popcorn cannon:** a handful of kernels, and each pops on a small area
- **Squirt gun:** a constant jet that goes through everybody in a row
- **Flip-flop launcher:** a slap that jumps from surfer to surfer

### Silly weapons

- **Shark pack:** sharks swim through the ground around you
- **Beach ball:** bounces between surfers and grows with every hit
- **Seagull swarm:** dives at surfers and sometimes brings XP
- **Giant octopus:** slaps everything from your roof
- **Black hole drain:** sucks surfers down
- **Rubber duck army:** follows you and explodes near surfers
- **UFO:** lifts surfers and drops them on others
- **Crab crew:** runs out and pinches ankles
- **Disco ball:** surfers stop to dance
- **Sunscreen slick:** surfers slip and slide
- **Bubble blower:** floats surfers away
- **Whale drop:** a whale jumps from one whirlpool to another
- **Inflatable flamingo:** pecks everything nearby

### Picking loot

- **One reroll per wave,** and you can throw one thing out for the rest of the round.
- **Small signs on every card:** works by itself or you do it, strong now or grows, hits flyers or not.

### Effects

- **More at once:** extra projectiles, sharks, ducks and so on
- **Bigger area:** waves, blasts and trails cover more ground
- **Faster firing:** weapons go off more often
- **Longer lasting:** trails, tornadoes and pets stay longer
- **Bounce:** shots jump to more surfers
- **Critical hits:** a chance for big damage
- **Speed is power:** faster driving means more damage
- **Air time:** more damage while you're in the air
- **Giant mode:** a bigger car that crushes small surfers
- **Lucky:** better choices and more rare loot
- **Magnet:** pulls in XP
- **Big tank:** more boost
- **Armor:** take less damage
- **Chain reaction:** beaten surfers may explode
- **Last stand:** stronger when you're nearly wrecked

**Five more are planned,** so that it's 20. Which ones is our suggestion, not the owner's choice: [more-effects.md](more-effects.md).

### Mini evolutions

Every weapon changes once more at its last level, but only with the right effect. That's the same effect it needs for merging. You always see something new, and it can do something it couldn't do before, like a fireball that turns into a flamethrower. The black hole drain and the UFO, for example, appear in random places, not only on roads, and stay there. Evolved, they roam around. Merging is the much bigger step on top, and what comes out depends on the partner. The list for all 27 weapons is being worked out.

### Super weapons

| Super weapon | Weapon 1 | Weapon 2 | Effect needed |
|---|---|---|---|
| Fire tornado | Fire trail | Tornado drift | Longer lasting |
| Sharknado | Shark pack | Tornado drift | More at once |
| Meteor shower | Meteor landing | Coconut mortar | Air time |
| Ghost army | Ghost cars | Roof tower | Longer lasting |
| Tsunami | Personal wave | Whale drop | Bigger area |
| Kraken | Giant octopus | Harpoon chain | Giant mode |
| Dance floor | Disco ball | Loud speakers | Bigger area |
| Storm grid | Lightning link | Laser headlights | Bounce |
| Alien abduction | UFO | Black hole drain | Magnet |
| Nuclear ducks | Rubber duck army | Bubble blower | Chain reaction |
| Pinball | Beach ball | Boomerang surfboard | Bounce |
| Crab bombers | Seagull swarm | Crab crew | Faster firing |
| Slip and slide | Sunscreen slick | Frost exhaust | Speed is power |
| Flamingo blender | Inflatable flamingo | Saw wheels | Critical hits |
| Drive-in | Popcorn cannon | Flip-flop launcher | Chain reaction |
| Fire Brigade | Squirt gun | Fire trail | Grudge |

## Cars

Each car has its own starting weapon, handling, favorite ground, tower bonus and trick. The bonuses and grounds are in the [proposals](proposals.md#b--cars).

| Car | Feel | Starting weapon | Its trick |
|---|---|---|---|
| Buggy | All-rounder | Squirt gun | **Crowd surfing:** puts its roof surfboard under the wheels and rides over everyone's heads |
| Motorcycle | Very fast and weak | Fire trail | **Wheelie:** weapons fire 50% faster while you balance. Hold it too long and you fall on your back |
| Monster truck | Slow and tough | Meteor landing | **Belly flop:** leaps onto the crowd, leaves a crater and bounces on, up to three times, as long as it lands on people. From a real jump it lands harder and wider, and bounces higher and once more |
| Tow truck | Heavy, drags crowds | Harpoon chain | **Hammer throw:** spins on the spot with everyone on its chain, then lets go |
| Ice cream truck | Music attracts surfers | Loud speakers | **Dropped scoop:** surfers fight over a giant scoop until it bursts |

**One trick button.** Besides the two for [items](#items), it's the only extra button in the game. The tricks are for fun first, and the approved driving stays exactly as it is.

**Garage:** spend points on engine, suspension, tires and armor. The driving from the second test version is how the buggy feels at 60 to 70% of its upgrades: a great standard car with good brakes, steering, grip and speed. A new one is clearly weaker, so you feel every upgrade, but it's still fun from the first minute. A fully upgraded one is even better. Other cars have different strengths. The weapons you find are still what make you powerful.

## Drivers

You pick a driver and a car separately, and any driver can use any car. Each driver has one small bonus, around 10%, that nudges your build without deciding it.

| Driver | Who they are | Bonus |
|---|---|---|
| Nana Nitro (starter) | A speed-obsessed grandma in racing goggles | Boost lasts longer |
| Big Tuna | A fisherman whose gear is all too large | Bigger projectiles |
| DJ Coconut | Wears a coconut as a helmet and never stops dancing | Faster firing |
| Captain Crumbs | A seagull in a captain's hat who can barely reach the wheel | Picks up XP from farther away |
| Pinchy | A crab steering with both claws | Higher chance of critical hits |
| Professor Puddle | A scientist in a leaking diving suit | Trails, tornadoes and pets last longer |
| Tina Torque | A mechanic who fixes everything with tape | The car takes less damage |
| Lucky Lou | A lost tourist with a camera and a terrible sunburn | Better loot |
| Sir Floats | A knight in pool-float armor | Ignores the first hit of every wave |
| Kevin the intern | Has no idea what's going on | A different random bonus every round |

**Unlocking:** new drivers come from funny challenges.

| Driver | How you unlock them |
|---|---|
| Kevin the intern | From wave 3 on, do nothing for a whole wave and survive it |
| Professor Puddle | Drive into the sea 10 times. For science |
| Captain Crumbs | Hungry seagull: pick up 500 XP drops in one round |
| Pinchy | Go sideways like a crab: drift for 10 minutes in total |
| Big Tuna | Catch a big one: land on a boss |
| DJ Coconut | Keep the beat: 6 jumps in a row with less than 4 seconds between them |
| Sir Floats | A duel of honor: knock 50 knights off their geese with your car |
| Lucky Lou | Get properly lost: visit 8 hidden places in one round |
| Tina Torque | Win a map with at most one visit to the garage |

## Towers

- Pause any time. The camera lifts to an eagle-eye view, and you click squares to build or upgrade.
- Towers go in set areas near the roads and base. They're very tall next to your car.
- Building is instant.
- Each tower has 2 upgrade paths with 6 tiers each. You can take one path all the way, plus up to 2 tiers of the other.
- Every tier changes how the tower looks, with a big transformation at tiers 3 and 6. The smaller tiers should also be easy to tell apart from far away.
- Two tier 6 towers side by side can merge into one huge tower with both powers. That's rare in a normal round, so it's mostly for endless mode. There are [twelve merged towers](proposals.md#c--merged-towers), so every set of four towers has at least one pair that can merge.
- Some big towers take more squares but do more.
- Some surfers can knock out some towers. A knocked-out tower stops working until you repair it: park next to it for a few seconds for free, or pause and pay XP from anywhere.

**First towers**

- **Water cannon:** pushes crowds back
- **Freezer (Brain Freeze):** slows or freezes surfers
- **Giant fan (Gusto):** blows flyers down and gives your car extra air
- **Lightning tower (Livewire):** zaps groups, and hits wet surfers harder

### Items

You bring two kinds to every map, next to your four towers, and **throw them from the car,** like with a catapult. Each has its own button and its own reach, and you see where it will land. So you're the one who brings help to where the towers are weak.

A quick tap drops the item behind the car. Holding the button shows where it will land, and letting go throws it. The [plan](road-items.md) has the details. The first two are a suggestion and can change after playing:

- **Grandpa's Nap:** he lands asleep in his deckchair, wakes up and shouts. That blasts everybody around him back, and he stomps off.
- **Angry goat:** it runs to whoever is closest to the water tank and butts them back, one after the other, for half a minute.

### Upgrades

| Water cannon | Flood: push crowds | Pressure: hurt strong enemies |
|---|---|---|
| Tier 1 | Wider spray | Longer range |
| Tier 2 | Soapy water, surfers slide farther | More damage |
| Tier 3 | Twin barrels | A jet that cuts through a line |
| Tier 4 | Blasts become rolling waves | Boiling water |
| Tier 5 | Monster waves | Hits the strongest enemy from far away |
| Tier 6 | **Tsunami Machine:** floods the whole road | **Boss Melter:** gets stronger the longer it hits |

| Freezer | Blizzard: slow everyone for a long time | Ice beam: stop one enemy |
|---|---|---|
| Tier 1 | The cold lasts much longer | Longer range |
| Tier 2 | Icy roads | Longer freeze |
| Tier 3 | Giant snowballs | A constant beam |
| Tier 4 | Snowmen along the road make everyone cold again | Frozen enemies take double damage |
| Tier 5 | Nonstop snowstorm, and cold surfers hit half as hard | Frozen enemies explode into ice |
| Tier 6 | **Ice Age:** turns the whole map to ice for a few seconds | **Absolute Zero:** freezes bosses, and you can smash them with your car |

| Giant fan | Hurricane: blow them away | Tailwind: help your car and towers |
|---|---|---|
| Tier 1 | Longer reach | Fills your boost |
| Tier 2 | Stronger push | Much higher jumps nearby |
| Tier 3 | Lifts small surfers | Pulls flyers down |
| Tier 4 | Sends out a tornado | A wind tunnel that shoots your car across the map |
| Tier 5 | Two tornadoes that chase crowds | Nearby towers reach farther |
| Tier 6 | **Category 6:** throws a whole road of surfers into the sea | **Flying Circus:** your car can fly for a few seconds |

| Lightning tower | Storm: hit groups | Overcharge: raw power |
|---|---|---|
| Tier 1 | More damage | Fires faster |
| Tier 2 | Jumps between surfers | Stuns |
| Tier 3 | Wet surfers shock everyone near them | One huge bolt |
| Tier 4 | A storm cloud over the road | Nearby towers fire faster |
| Tier 5 | Clouds over every nearby road | Charges your car as you drive past |
| Tier 6 | **Big Bang:** one strike hits every surfer on the map | **Mega Battery:** saves up power all wave, then lets it all out |

**Five more towers.** Each one gets better when you do something fun with your car, and works without you too. Both upgrade paths are in the [proposals](proposals.md#a--five-towers), and what every tier looks like is in the [tower designs](tower-designs.md).

- **Big Phony, the decoy:** a plywood water tank who thinks he's a movie star. He's the one who taunts: he throws Nana's Handbag into the thickest crowd near him, and surfers stop to fight over it until it bursts, with a smaller bag inside every time. Ram him and he topples onto everybody near him.
- **Kicker, the ramp tower:** a kangaroo stunt coach. You drive between her sneakers and fly. The better your flips, the faster her kid shoots from the pouch.
- **Glare, the lighthouse:** one huge eye that never blinks. Her beam burns surfers and follows your car, so you aim it by driving. She also helps other towers reach farther.
- **Gurgle, the whirlpool:** a posh toilet with a crown. He pulls surfers together in the road, faster when you drift next to it.
- **Whistler, the lifeguard post:** a strict walrus whose lifeguards only run in slow motion. They carry surfers off, fix towers and ride on your roof. At his last upgrade, he can bring your wrecked car back once every few waves. That's why he's only about middle strong, and why you can only build as many of him as the map has entrances.

**One support tower.** Max Volume is a motivational speaker who really is a loudspeaker. He never shoots. Every tower near him puts on a sweatband and hits harder. Drive past him and he throws a cassette onto your roof, which motivates the next tower you pass. The plan is in [max-volume.md](max-volume.md).

**Every path has a job of its own.** Four of them used to hold a crowd in place, so now they're completely different: Blizzard slows surfers for a long time, Superstar makes them turn around and run back, Spin cycle stops them briefly and then everything hurts them more, and Beach patrol carries them off one by one. Every tier is in the [proposals](proposals.md#h--four-paths-four-jobs).

## XP

There's no money. XP builds and upgrades towers, and never upgrades your car.

- **Your XP:** a little from every kill, plus more from driving over drops. Spend it on any tower.
- **Tower XP:** each tower saves what it earns by fighting, for any of its upgrades. Every tier has one fixed price, and higher tiers cost more.
- **The choice:** the tower's savings always pay first. Let it save the rest too, or pay the rest with your XP to get it sooner. Nothing is lost either way.
- **Goals:** make any upgrade a tower's goal, and it buys the steps there by itself while you drive, from its savings and then from your XP. See [tower-goals.md](tower-goals.md).

## Knowing what's going on

- **Before a wave:** two or three small pictures show who's coming, and from which side.
- **While you choose a square:** the ground the tower would reach lights up.
- **After a wave:** two lines say what got through to the tank and what helped most. The same after a loss.

## Enemies

By default surfers go for the water tank. Attack them and they can turn on you, so you can pull them away. And everybody hits your car when it comes close enough, each with their own attack. Driving fast through small ones costs you little, but getting stuck in a crowd hurts a lot.

**They come from everywhere.** Decided on 23 December 2026, and it changes how the game plays: the roads are only a suggestion. Your towers can't cover everything, so your car helps wherever they're weak.

- **Most surfers walk freely.** They start at one of the four places, spread out, and find their own way.
- **Their goal stays your water tank.** Only car hunters go for you. Big ones like tower breakers head for the tank too, and only turn on a tower when they come close to it, much closer than the tower can shoot. Things that draw them in, like Big Phony's handbag, only distract those who come near.
- **A few basic ones stay on the road.** That keeps it easy to read, above all in the first waves.
- **Maybe some strong ones need a fixed path** as their weakness. That's still open.
- **Towers and weapons get new ranges and numbers for this.** Today's are temporary. Big Phony, the decoy, reaches much farther.

**Types**

- **Basic surfers:** big, mixed crowds, with about six looks and the same strength. Their boards and gear change with the map.
- **Tower breakers:** ignore you, and knock out towers they come close to on their way to the tank
- **Car hunters:** knights with sandcastle buckets as helmets, riding furious geese. They only chase you. Your car is always faster, so one alone never catches you, but there are many of them
- **Flyers:** kite surfers hanging from their kite by their underpants. They skip the roads
- **Crowd carriers:** nine small surfers in one coat, pretending to be an adult until they burst out

- **Rubber surfers:** wrapped in thick rubber, so small hits bounce off. Strong hits, burning and the car all work.
- **Surfer leaders:** carry a chest on their back. An unmarked leader loses his prize at the tank. A marked carrier always drops a chest when beaten.
- **Surfer chains:** link arms around your car. Drive through at the weakest spot, or jump over them.

**Ten more are planned,** so that it's about 20. Which ones is our suggestion, not the owner's choice: [new-enemies.md](new-enemies.md).

**You see who's tough.** Stronger surfers wear something you recognize from far away, like helmets or armbands. Weak ones still come in the late waves too, so you notice how strong you've become.

**Some waves have one clear theme,** where a third to half of the crowd is special, like a real goose stampede. An easier wave follows a hard one.

**Bosses**

- **Surf van:** drops off surfers and tries to ram you
- **Kite captain:** flies between roads, so you need jumps or fans to bring him down
- **Board giant:** uses his board as a shield and smashes towers
- **Shark rider:** dives underground and pops up next to towers
- **Surfer king:** the final boss

By the last waves there should be hundreds of surfers and effects everywhere.

## Maps and exploring

1. **The hilly coast:** green hills and cliffs, with a beach where surfers land by ship.
2. **Redwater, the red canyon:** hard ground on the rims, a sea of dunes in between, and a mining town to jump across.
3. **The giant dam:** the last map for now, with the surfer king on the ultimate wave.

Maps are big, with rolling natural hills. They shouldn't be flat with ramps on top, and they shouldn't be one big mountain to climb either. You can drive over most of the land in any direction, and rock and cliffs are only accents. The way to the next map is visible, like a locked bridge that opens when you win.

**Maps are playgrounds for jumping.** After the first test drive, these rules hold for every map:

- **Room to move:** few trees, rocks and houses, grouped into a few dense places with open hills between them.
- **Towns with flat roofs,** close enough together to jump from one to the next.
- **Nothing to get trapped in,** like the space under houses on stilts.
- **Ramps work from every side,** and ramps and bridges are wide.
- **Ships and other big things** are easy to jump onto at full speed, with a way off at the other end.
- **Water looks like water:** clear in the shallows, deeper and bluer farther out. Birds fly.
- **Your car can surf.** At speed it skims over any water on its roof surfboard. When it gets slow, it sinks, and the shore gives it back.

Falling into a gorge or off the edge should never feel like a punishment. There's always a quick and obvious way back.

**The last wave at the giant dam has it all:**

1. **All four old bosses come back** to help their king, each with 30% of their health.
2. **The lake comes back twice,** when the king falls below 66% and 33%. It rises to 9 m within 2 seconds, stays for 8 and drains in 2. That's when you need to surf.
3. **The last ride counts:** along the way there are surfers and rings to collect by steering, all of them extra garage points. You still can't fail.
4. **The dam bursts behind you:** cracks first, then water shoots through, and it breaks as you fly off the top.

Every step of the king's entrance and the last ride is in [art/map-dam/finale.md](../art/map-dam/finale.md).

**Hidden around the map**

- Loot on rooftops, cliffs and islands that need a good jump
- **Risky shrines,** each once per round: the Golden Duck you drive to its pond while it quacks, the Wheel of Misfortune with one blessing and one curse, King of the Sandcastle, and the Leap of Shame through five hoops. Details in the [proposals](proposals.md#d--things-to-find)
- Shortcuts like tunnels and cannons
- **Secrets you find once and keep:** a shopping cart as a car, once you've found all its wheels, and Gnorman the garden gnome as a tower who does nothing at all, until a boss walks past

The best loot appears during waves and disappears after a while, so getting it is a risk.

## Races

A race is its own level between two maps. Beat the surfer gang to the next water tank to unlock that map.

- **Ways to fight:** ram them off the road, land on them, use pickups, or drop parts of the track on them. They can hurt you too.
- **Rivals:** seven racers of three types. Rocket surfboards are fast and easy to knock around, flamingo karts are all-rounders, and shark boats are heavy and ram you back.
- **They're after you:** at most two at a time ram you from the side or from behind, squeeze you to the edge, block you or brake in front of you. Who likes to do what depends on the character. Every attack can be seen coming and dodged, and after a hit you get a short break. Against a brand new car they hold back. The numbers are in `race_rules.csv` and `race_rivals.csv`.
- **Close races:** rivals ahead of you are never faster than you usually are, and rivals behind you may be up to half as fast again. Crash or stop, and they go on a little slower. On the last stretch they get no more help, so good driving wins.
- **First race:** Salt Rush, about 1.9 km from the coast into a red canyon, with three jumps, two shortcuts and three bridges you can drop on racers.
- **Items:** water balloon, banana board, mini wave and seagull thief
- **Points:** stylish hits earn garage points
- **Route:** a clear track with better paths to find, but no skipping most of it

## Art style

Beach Buggy Racing's kind of theme, but modern and much higher quality: chunky shapes, bright colors, worn paint and lots of small details.

- **Main buggy:** yellow-orange and teal, number 05, with huge knobbly tires, a roof surfboard, a cooler, a life ring and a rubber duck on the hood.
- **Car faces:** small hints only. Headlights that feel like eyes and a grille that hints at a grin, but still a cool car.
- **Drivers:** Nana Nitro and Captain Crumbs are done. Each driver needs a head or hat you can recognize from behind, because the seat hides the rest.
- **Surfers:** the basic surfer and the tower breaker are approved as they are. Big heads, hands and feet, bold faces and bright beachwear. All other enemies and bosses follow this style.
- **Towers:** every tower is a character with cartoon eyes and its own mood. The water cannon is approved as it is and sets the style for the rest. It's almost 15 meters tall, about seven times the buggy.
- **The water tank:** a character too. It wears swimming goggles, and the garage is its mouth. It cracks, leaks and cries as it takes damage, then bursts into a flood.
- **Making models:** ready-made packs for trees, rocks and props, and custom work for cars, towers and surfers.

**Screens:** the look and layout of all game screens are approved, including the rubber duck cursor, the title screen and the logo with the goggles.

**Sound:** surf rock and silly, chunky effects, all made by us. The first set for a tower defense round is approved and sets the style for the rest.

## Later

- Car-only survival mode with no towers
- Co-op, maybe

## My guesses, not your decisions

1. Towers earn XP from damage dealt, not last hits, so your car can't steal their upgrades. Towers that slow surfers earn XP when others damage them.
2. Losing or getting wrecked in a race just means trying again.
3. You get some garage points even when you lose a map.
4. The camera sits behind the car while you drive.

## Still to decide

- Everything that's still open is listed in [decisions.md](decisions.md#still-open)

## First playable test

Build it in Unreal on the PC:

- One hilly map with a water tank
- The buggy with its squirt gun
- Two towers: water cannon and freezer
- Basic surfers and five waves
- Pausing to build from the eagle-eye view

**What it should answer:** are driving, fighting and pausing to build fun together?

The older buggy, tower, enemy and map models won't be used, not even as a style reference. They were early prototypes, and the game needs new and much better art.
