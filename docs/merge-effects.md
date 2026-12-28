# One crazy effect for every merged weapon

**These are suggestions from agents.** The owner asked for merges that are "pretty crazy" and change the whole round, see [decisions](decisions.md). He hasn't seen these 16 yet and can turn any of them down. Each one can be built, switched off or dropped without touching the others. All numbers are starting values.

**The idea in one sentence:** every merge breaks one rule of the game, and it stays broken for the rest of the round.

More damage doesn't make a merge crazier, because a wave only has so much health. A broken rule does. And you can tell a friend about it in one breath: "Then nobody could come out of the harbor anymore."

| Merge | Its effect | The rule it breaks |
|---|---|---|
| **[Storm grid](#storm-grid-everybody-plugged-in)** | Everybody plugged in | Towers only shoot at what's near them |
| **[Kraken](#kraken-the-bouncer)** | The Bouncer | Surfers come from everywhere |
| **[Tsunami](#tsunami-the-big-one)** | The Big One | Whoever got close stays close |
| **[Ghost army](#ghost-army-the-babysitter)** | The Babysitter | You can only be in one place |
| **[Alien abduction](#alien-abduction-mum-tidies-up)** | Mum tidies up | Armored surfers are armored |
| **[Crab bombers](#crab-bombers-pit-stop-for-the-big-ones)** | Pit stop for the big ones | Bosses are too heavy |
| **[Flamingo blender](#flamingo-blender-smoothie)** | Smoothie | Beaten surfers are gone |
| **[Nuclear ducks](#nuclear-ducks-foam-party)** | Foam party | A blast is over after the blast |
| **[Slip and slide](#slip-and-slide-your-own-bobsleigh-run)** | Your own bobsleigh run | The map decides where the roads are |
| **[Sharknado](#sharknado-shark-moat)** | Shark moat | The tank can't defend itself |
| **[Meteor shower](#meteor-shower-moon-gravity)** | Moon gravity | What goes up comes down soon |
| **[Dance floor](#dance-floor-the-drop)** | The Drop | Everything has to reload |
| **[Fire tornado](#fire-tornado-olé)** | Olé! | You have to drive there |
| **[Pinball](#pinball-jackpot)** | Jackpot | The game decides when a chest comes |
| **[Drive-in](#drive-in-now-showing)** | Now showing | Surfers only ever want your tank |
| **[Fire Brigade](#fire-brigade-bucket-chain)** | Bucket chain | The tank never heals |

## Rules for all of them

- **On top of what the merge does today.** Its attack and its numbers stay.
- **Bosses feel it, but never lose to it alone.** The final boss is what you prepare for.
- **No wave stands still.** Whoever gets dazed, slowed down or sent back can still be hurt, and always comes back.
- **Nothing takes the car away from you.** Only Olé! moves it, and only if you drive into her.
- **No warning for things you can see.** The Big One gets a sound, because you may be looking the other way.
- **It has to look like it matters.** Whoever watches for ten seconds should know which merge you have.

## The 16 effects

"Surfers" means everybody who isn't a boss, so special surfers too. Where a number belongs to a boss, it says so.

### Storm grid: Everybody plugged in

**Every tower can shoot out of every other tower.**

- **What you see:** a tower with nothing to do sends its shot off as a fat lump through the lightning wool. The storm cat chases the lump, and the shot comes out of a tower across the map. A coconut flies out of a fire tower, and the whole map fights where the crowd is.
- **What it does:** no tower stands around anymore. One good corner is enough, and against a boss all of them join in.
- **Today's model:** has the towers tied together, the wool and the cat.
- **New to make:** one lump for the wool. Small.

| | |
|---|---|
| **Trigger** | A tower has nobody in its own range. Knocked-out towers neither send nor receive |
| **Where it comes out** | The tower with the most enemy health around it, measured with the range of the tower that shoots |
| **Seconds** | Picks again every 1 s. It reloads as usual |
| **Reach** | The whole map between towers, then its own range |
| **Damage** | 100% of the tower's own |
| **How many** | All towers at once |
| **Bosses** | Full effect. Idle towers count here too, and that's the best part |

### Kraken: The Bouncer

**One landing place is closed. Nobody gets in.**

- **What you see:** giant arms stand at one landing place like doormen at a nightclub, with their dachshunds on a chain as guard dogs. "Not with those flip-flops." The surfers turn around and try the next one, while the octopus reads his newspaper.
- **What it does:** you defend one side less, and everyone from there runs into your best towers. That's about 390 surfers per round.
- **Today's model:** `KrakenArm` has the arm, the chain and the dog. But it only comes up, walks the dog and is gone after 2 s.
- **New to make:** one loop where the arm just stands there and looks strict. A rope and a sign would be nice.

| | |
|---|---|
| **Trigger** | Every wave start, if at least two landing places are open |
| **Which one closes** | The one with the fewest towers: count 1 plus its upgrades for each working tower within 45 m of that road |
| **Where they go** | The one that counts highest |
| **Seconds** | They come out 6 s later than planned. It stays closed for the whole wave |
| **Damage** | None |
| **How many** | Everyone from that landing place |
| **Bosses** | Not affected. "You're on the list." |

### Tsunami: The Big One

**Once per wave, everybody gets washed back to the beach together.**

- **What you see:** a siren, then a wave as wide as the map with the ten Flos on it, now giant. All surfers ride the crest and cheer. They land in one big heap, soaked, and look around, dizzy.
- **What it does:** it saves a wave that was going wrong, and gives you the biggest pile of surfers in the game right in front of your best towers.
- **Today's model:** the Flos (`FloWave`) and the cheering surfers (`Surfer_StadiumWave`) exist.
- **New to make:** a wide wave, or many of today's side by side.

| | |
|---|---|
| **Trigger** | Once per wave, whichever comes first: everybody has landed and more than 40 are alive, or the tank lost more than 20 health in this wave |
| **Reach** | The whole map |
| **Where they land** | The first 14 m of the road with the most towers, counted as for the Kraken. From there they walk along this road |
| **Seconds** | Dizzy for 4 s, no attacks for 20 s, and only half the damage to the tank and the car for 30 s |
| **Damage** | None of its own. But whoever is soaked takes 50% more damage from everything for 20 s |
| **How many** | Everybody, up to a whole wave |
| **Flyers** | Pushed out to 140 m from the tank and on the ground for 6 s |
| **Bosses** | Lose 20 m of their road. Flying bosses don't care |

**The 20 calm seconds matter.** Without them, a heap of 200 surfers wrecks the car if you drive in too early.

### Ghost army: The Babysitter

**You're in two places at once.**

- **What you see:** the six babies climb on top of each other under one quilt and pretend to be a grown-up, 17 m tall. It stands guard where your car isn't, and your own weapons fire out of its sleeve. In the end it falls apart with a BOO-HOO, and everyone runs.
- **What it does:** somebody looks after the other side. You can leave the tank without losing it.
- **Today's model:** everything is there, in [pull request 76](https://github.com/ebrardushullovcii/wipeoutbuggy/pull/76). It walks for 12 s, reads well from 100 m, and has a bone called `shot` for the weapons.
- **New to make:** nothing.

| | |
|---|---|
| **Trigger** | Every 20 s, if there are surfers |
| **Where** | Next to a boss, if one is more than 60 m from your car. Otherwise at the surfer closest to the tank who is that far from you. If there's none, 45 m from the tank on the far side from you |
| **Seconds** | Stands for 12 s, then 8 s with the babies behind your car again |
| **What fires there** | All your other weapons with 100% damage. They reload separately, so your car keeps firing too. Weapons that need a landing don't count |
| **Its own damage** | 660 every 0.6 s to everyone within 18 m. That's the six babies together |
| **The BOO-HOO** | Everyone within 40 m goes back 70 m and is dizzy for 1.5 s |
| **Bosses** | Take the damage. The BOO-HOO doesn't send them or flyers back |

**While it stands, no babies follow the car.** In the simulation they also kept shooting there, so the real thing is a little weaker than its numbers below.

### Alien abduction: Mum tidies up

**Nobody keeps their stuff.**

- **What you see:** wherever an alien mum tidies up, pots, noodles and oven gloves fly off the surfers and up into her bag. Whoever came as a kitchen knight walks on in swimming trunks.
- **What it does:** the hardest surfers become the weakest ones, and every weapon you own gets better against them.
- **Today's model:** the loose parts exist in [art/new-enemies](../art/new-enemies/README.md): `loose_pot`, `loose_noodle`, `loose_mitt`, `loose_wing`, `loose_grate`.
- **New to make:** nothing. `bag_1` to `bag_3` can make her bag fuller.

| | |
|---|---|
| **Trigger** | A mum hits somebody, at most once per second |
| **Reach** | 25 m around that hit |
| **What happens** | One layer comes off: kitchen gear, then noodles, then nothing. His health drops to what the lighter surfer has |
| **Seconds** | 3 s before the same surfer loses the next layer. It never comes back |
| **How many** | Everyone in reach who still wears something |
| **Bosses** | Lose a hat or a shoe and take 35% more damage from everything for 12 s |

**Gurgle's Heavy duty washes armor off too.** That's one tower in one place. This goes wherever the mums go.

### Crab bombers: Pit stop for the big ones

**Nobody is too heavy. Bosses become racing cars too.**

- **What you see:** every crab that hits the boss bolts something onto him: four wheels, one after the other, and then a rear wing. GO! He shoots off backwards down his road, straight through his own surfers.
- **What it does:** the boss gets sent back again and again, and clears his own way while he's at it.
- **Today's model:** the crabs and the small racing cars exist.
- **New to make:** four giant wheels and a wing. The Crab bombers thread is on it. Bosses need no new movements.

| | |
|---|---|
| **Trigger** | A crab hits a boss, at most one part every 1.2 s. The fifth part starts him |
| **Reach** | 120 m back along his road |
| **Seconds** | Dizzy for 3 s where he stops, then 20 s before the next part sticks |
| **Damage to bosses** | 10% of his full health per run, at most three runs per boss |
| **Damage to surfers** | Whoever stands within 5 m of his way loses 35% of their full health |
| **Flying bosses** | Only while they're on the ground |

**It makes the final fight longer,** because he has to walk back every time. In return he hardly ever reaches the tank.

### Flamingo blender: Smoothie

**Nothing goes to waste. Everyone you blend ends up in the boss's face.**

- **What you see:** a jug on your car fills up, glass by glass. When you get close to a boss, all of it goes over him in one big pink splash. It's fruit, flip-flops and sunscreen, nothing worse.
- **What it does:** the waves before a boss finally count for something. A merge that was weak against one big enemy now saves up for him.
- **Today's model:** the blender (`MusicBlender`) is there.
- **New to make:** a jug that fills up, and one big splash.

| | |
|---|---|
| **Trigger** | 25 surfers beaten by the ring fill one glass. The jug holds 12 and keeps them between waves |
| **Pouring** | On its own, with a boss within 20 m and at least one full glass |
| **Damage** | 3% of the boss's full health per glass, so 36% at most |
| **Surfers** | Nothing extra |

### Nuclear ducks: Foam party

**The foam stays. All round long.**

- **What you see:** every blast leaves a patch of foam. After two waves, half the map is a bubble bath. Then the boss steps in, and one patch after the other goes up.
- **What it does:** you can prepare a road for a boss. Surfers wade through, slowly. Something heavy sets it off.
- **Today's model:** the ducks and the blast are there. `FoamDuck` is only the blast, over after 1.4 s.
- **New to make:** a flat foam patch that stays, light enough for 40 at once. Foam for the ground is already being made for the game's effects, so check that first.

| | |
|---|---|
| **Trigger** | Every blast leaves one, if there's none within 7 m |
| **Reach** | 8 m per patch, 40 patches at most |
| **Seconds** | Stays until it goes off. It's ready 1 s after it lands |
| **Surfers** | Everyone on foot is 35% slower inside |
| **What sets it off** | A boss, a carrier or a breaker. Every patch within 20 m joins in, and so on |
| **Damage** | 1,200 to surfers |
| **Bosses** | 3% of their full health for each patch they stand in, and never more than 30% per chain. The simulation didn't have this limit |

### Slip and slide: Your own bobsleigh run

**You build a road.**

- **What you see:** the ice behind your car doesn't melt. It's a long bobsleigh run right where you drove, and whoever steps in races off in a coffin.
- **What it does:** you decide where surfers end up. Drive straight out from the tank, and you've built a slide back to the beach.
- **Today's model:** the run (`IceRun`, 10 m wide with walls) and the coffins are there.
- **New to make:** nothing. At 180 m it's about 90 tiles, so use the light versions for the far ones.

| | |
|---|---|
| **Trigger** | Somebody steps within 4.5 m of the run |
| **How long the run is** | The last 180 m you drove. The oldest part melts as you drive on |
| **Where they go** | Up to 75 m along it, towards the end that's farther from the tank. If that isn't farther than where they are, nothing happens |
| **Seconds** | Dizzy for 2.5 s, then 12 s before it catches them again |
| **Damage** | 10% of their full health |
| **Bosses** | Slip back 12 m and lose 2%, at most every 25 s |

### Sharknado: Shark moat

**The tank has a moat, and it has teeth.**

- **What you see:** the shark tornado drops sharks everywhere it goes. They swim circles around the tank, through the grass, with only their fins showing. Now and then one jumps up and snatches a kite.
- **What it does:** the tank finally bites back while you're away.
- **Today's model:** the shark pack's shark swims and bites (`Shark_Swim`, `Shark_Bite`), with a ring of splashes around it.
- **New to make:** nothing.

| | |
|---|---|
| **Trigger** | 3 sharks stay behind every 5 s, up to 24. They stay for the round |
| **Reach** | 45 m around the tank |
| **Damage** | One bite each every 2 s for 420, the healthiest enemy first |
| **How many** | One enemy per shark, so 24 at most |
| **Seconds** | Whoever gets bitten stops for 1 s. Flyers are on the ground for 3 s |
| **Bosses** | The same 420, and they don't stop |

### Meteor shower: Moon gravity

**The moon is so close that everybody floats.**

- **What you see:** every half minute, all surfers hop along in slow motion, and your jumps go on forever.
- **What it does:** a breather for the towers, and stunts you can't do otherwise.
- **Today's model:** the meteors are there.
- **New to make:** nothing.

| | |
|---|---|
| **Trigger** | Every 30 s with more than 10 enemies |
| **Seconds** | 8 s |
| **Reach** | The whole map |
| **Surfers** | 70% slower. They hop, but still count as on the ground |
| **Your car** | Half the gravity in the air. The bonus from Air time counts the whole time, even on the ground. The simulation only knows the bonus |
| **Damage** | None of its own |
| **Bosses** | Not affected. Far too heavy |

### Dance floor: The Drop

**Everything you own fires on the beat.**

- **What you see:** the music builds up for 3 s. Then the bass drops, and every tower and every weapon goes off at once, while the whole map bounces in time.
- **What it does:** you gather a crowd for the drop. Slow, heavy towers gain most.
- **Today's model:** everything is there, in [pull request 75](https://github.com/ebrardushullovcii/wipeoutbuggy/pull/75): `Star_BuildUp` for 3 s, then `Bass_Drop`. The light shafts `DanceShaft_1` to `DanceShaft_5` run across the map.
- **New to make:** nothing. The bounce is a stretch in code.

| | |
|---|---|
| **Trigger** | Every 20 s with enemies on the map, 3 s of build-up included |
| **What fires** | Every tower that isn't knocked out and every weapon, once for free. Afterwards they reload from zero |
| **Reach and damage** | Their own |
| **Bosses** | Full effect |

### Fire tornado: Olé!

**She throws your car across the map.**

- **What you see:** drive into the flamenco dancer, and she spins you around and tosses you over the houses, right into the thickest crowd. Olé!
- **What it does:** a taxi with an explosion at the end.
- **Today's model:** the dancer is there.
- **New to make:** nothing.

| | |
|---|---|
| **Trigger** | Your car within 12 m of a dancer, at most every 12 s |
| **Where to** | The thickest crowd within 250 m that's more than 45 m away. If there's none, nothing happens |
| **Seconds** | Flies at 40 m/s. Nothing can hurt the car on the way and for 3 s after |
| **Damage** | 600 to everyone within 9 m of the landing |
| **Dizzy** | Everyone within 12 m, for 1.5 s |
| **Bosses** | Take the 600. They don't get dizzy |

**The landing has to miss houses and water.** Use the free spots that the chests use.

### Pinball: Jackpot

**You earn your own chests.**

- **What you see:** the slot machine on your car counts every hit. At 2,500 the reels go wild, bells ring, and a chest pops out in front of you.
- **What it does:** more loot than anybody else, so the rest of your build gets crazy too.
- **Today's model:** has the reels, `reel_1` to `reel_5`, and they can already show the real count.
- **New to make:** nothing. Towers can light up like bumpers when a ball flies past, but only for show.

| | |
|---|---|
| **Trigger** | Every 2,500 hits with a ball |
| **What comes** | One normal chest, 8 m in front of the car. At most two per wave |
| **Seconds** | It stays for 45 s |
| **Damage** | None of its own |
| **Bosses** | Hits on them count too |

### Drive-in: Now showing

**There's a film on. The attack can wait.**

- **What you see:** a cinema screen on two legs gets up behind a crowd, far away from your car. Everybody in front of it sits down and eats. 3, 2, 1, and a giant flip-flop chases somebody very red across the beach. THE END, and all the popcorn blows up at once.
- **What it does:** it stops the thickest crowd for a moment, on a side of the map where you aren't.
- **It keeps out of your way:** never close to the car, never on the road right ahead, one at a time, and it folds up when you drive up to it.

| | |
|---|---|
| **Trigger** | Every 20 s, as soon as 12 surfers stand close together, at least 20 m from the car |
| **Reach** | 12 m around the middle of that crowd. Whoever is behind the screen sees nothing and walks on |
| **Seconds** | 5 s. After that nobody can be caught again for 6 s, like with the evolutions |
| **How many** | At most 40 |
| **Damage** | 900 to everybody who watched, at the end |
| **Bosses** | Don't sit down. They walk 40% slower while it runs |

### Fire Brigade: Bucket chain

**Whoever they beat fills up your tank.**

- **What you see:** a red bucket with a face and two small wings flies from the crowd to the water tank, splash. If the tank is fine, it comes to your car instead.
- **What it does:** it's the only way in the game to get back what the tank has lost. That's strong, so there's a limit per wave.

| | |
|---|---|
| **Trigger** | 10 surfers beaten by the Fire Brigade fill one bucket |
| **What comes** | 5 health for the tank, or 3 for the car if the tank is full. If both are full, the bucket waits |
| **How many** | At most 20 health per wave, 60 until 24 December. The tank has 1,000, and a good player on medium loses 35 to 50 of them per wave near the end. With `TankHealth` at 0, all buckets go to the car |
| **Damage** | None of its own |
| **Bosses** | Count as one surfer |

## Build sheet

### The table

**`data/merge_effect_stats.csv`**, built like `tower_stats`. **`On` is the veto switch:** 0 turns one effect off, and the merge works as it does today.

```csv
Name,Weapon,Stat,Value
StormGrid_On,StormGrid,On,1
StormGrid_PickSeconds,StormGrid,PickSeconds,1
StormGrid_DamageShare,StormGrid,DamageShare,1
Kraken_On,Kraken,On,1
Kraken_LateSeconds,Kraken,LateSeconds,6
Kraken_CoverMetres,Kraken,CoverMetres,45
Tsunami_On,Tsunami,On,1
Tsunami_Enemies,Tsunami,Enemies,40
Tsunami_TankLost,Tsunami,TankLost,20
Tsunami_HeapMetres,Tsunami,HeapMetres,14
Tsunami_DizzySeconds,Tsunami,DizzySeconds,4
Tsunami_CalmSeconds,Tsunami,CalmSeconds,20
Tsunami_SoakedTaken,Tsunami,SoakedTaken,1.5
Tsunami_SoakedSeconds,Tsunami,SoakedSeconds,20
Tsunami_WeakShare,Tsunami,WeakShare,0.5
Tsunami_WeakSeconds,Tsunami,WeakSeconds,30
Tsunami_FlyerMetres,Tsunami,FlyerMetres,140
Tsunami_FlyerSeconds,Tsunami,FlyerSeconds,6
Tsunami_BossMetres,Tsunami,BossMetres,20
GhostArmy_On,GhostArmy,On,1
GhostArmy_Every,GhostArmy,Every,20
GhostArmy_StandSeconds,GhostArmy,StandSeconds,12
GhostArmy_AwayMetres,GhostArmy,AwayMetres,60
GhostArmy_WeaponShare,GhostArmy,WeaponShare,1
GhostArmy_BabyDamage,GhostArmy,BabyDamage,660
GhostArmy_BabyEvery,GhostArmy,BabyEvery,0.6
GhostArmy_BabyRadius,GhostArmy,BabyRadius,18
GhostArmy_BooRadius,GhostArmy,BooRadius,40
GhostArmy_BooMetres,GhostArmy,BooMetres,70
GhostArmy_BooSeconds,GhostArmy,BooSeconds,1.5
AlienAbduction_On,AlienAbduction,On,1
AlienAbduction_Every,AlienAbduction,Every,1
AlienAbduction_TidyRadius,AlienAbduction,TidyRadius,25
AlienAbduction_RestSeconds,AlienAbduction,RestSeconds,3
AlienAbduction_BossTaken,AlienAbduction,BossTaken,1.35
AlienAbduction_BossSeconds,AlienAbduction,BossSeconds,12
CrabBombers_On,CrabBombers,On,1
CrabBombers_Parts,CrabBombers,Parts,5
CrabBombers_PartEvery,CrabBombers,PartEvery,1.2
CrabBombers_BackMetres,CrabBombers,BackMetres,120
CrabBombers_DizzySeconds,CrabBombers,DizzySeconds,3
CrabBombers_RestSeconds,CrabBombers,RestSeconds,20
CrabBombers_Runs,CrabBombers,Runs,3
CrabBombers_BossShare,CrabBombers,BossShare,0.1
CrabBombers_WayMetres,CrabBombers,WayMetres,5
CrabBombers_WayShare,CrabBombers,WayShare,0.35
FlamingoBlender_On,FlamingoBlender,On,1
FlamingoBlender_PerGlass,FlamingoBlender,PerGlass,25
FlamingoBlender_Glasses,FlamingoBlender,Glasses,12
FlamingoBlender_PourMetres,FlamingoBlender,PourMetres,20
FlamingoBlender_BossShare,FlamingoBlender,BossShare,0.03
NuclearDucks_On,NuclearDucks,On,1
NuclearDucks_FoamRadius,NuclearDucks,FoamRadius,8
NuclearDucks_FoamApart,NuclearDucks,FoamApart,7
NuclearDucks_FoamCount,NuclearDucks,FoamCount,40
NuclearDucks_FoamSlow,NuclearDucks,FoamSlow,0.35
NuclearDucks_ChainMetres,NuclearDucks,ChainMetres,20
NuclearDucks_ChainDamage,NuclearDucks,ChainDamage,1200
NuclearDucks_BossShare,NuclearDucks,BossShare,0.03
NuclearDucks_BossMost,NuclearDucks,BossMost,0.3
SlipAndSlide_On,SlipAndSlide,On,1
SlipAndSlide_RunMetres,SlipAndSlide,RunMetres,180
SlipAndSlide_CatchMetres,SlipAndSlide,CatchMetres,4.5
SlipAndSlide_SlideMetres,SlipAndSlide,SlideMetres,75
SlipAndSlide_DizzySeconds,SlipAndSlide,DizzySeconds,2.5
SlipAndSlide_RestSeconds,SlipAndSlide,RestSeconds,12
SlipAndSlide_Share,SlipAndSlide,Share,0.1
SlipAndSlide_BossMetres,SlipAndSlide,BossMetres,12
SlipAndSlide_BossShare,SlipAndSlide,BossShare,0.02
SlipAndSlide_BossRest,SlipAndSlide,BossRest,25
Sharknado_On,Sharknado,On,1
Sharknado_StayEvery,Sharknado,StayEvery,5
Sharknado_StayCount,Sharknado,StayCount,3
Sharknado_Most,Sharknado,Most,24
Sharknado_MoatMetres,Sharknado,MoatMetres,45
Sharknado_BiteEvery,Sharknado,BiteEvery,2
Sharknado_BiteDamage,Sharknado,BiteDamage,420
Sharknado_StopSeconds,Sharknado,StopSeconds,1
Sharknado_FlyerSeconds,Sharknado,FlyerSeconds,3
MeteorShower_On,MeteorShower,On,1
MeteorShower_Every,MeteorShower,Every,30
MeteorShower_MoonSeconds,MeteorShower,MoonSeconds,8
MeteorShower_Enemies,MeteorShower,Enemies,10
MeteorShower_Slow,MeteorShower,Slow,0.7
MeteorShower_CarGravity,MeteorShower,CarGravity,0.5
DanceFloor_On,DanceFloor,On,1
DanceFloor_Every,DanceFloor,Every,20
DanceFloor_BuildUpSeconds,DanceFloor,BuildUpSeconds,3
FireTornado_On,FireTornado,On,1
FireTornado_CatchMetres,FireTornado,CatchMetres,12
FireTornado_Every,FireTornado,Every,12
FireTornado_FarMetres,FireTornado,FarMetres,250
FireTornado_NearMetres,FireTornado,NearMetres,45
FireTornado_Speed,FireTornado,Speed,40
FireTornado_LandDamage,FireTornado,LandDamage,600
FireTornado_LandRadius,FireTornado,LandRadius,9
FireTornado_DizzyRadius,FireTornado,DizzyRadius,12
FireTornado_DizzySeconds,FireTornado,DizzySeconds,1.5
FireTornado_SafeSeconds,FireTornado,SafeSeconds,3
Pinball_On,Pinball,On,1
Pinball_Hits,Pinball,Hits,2500
Pinball_PerWave,Pinball,PerWave,2
Pinball_ChestSeconds,Pinball,ChestSeconds,45
DriveIn_On,DriveIn,On,1
DriveIn_PopRadius,DriveIn,PopRadius,3
DriveIn_PopShare,DriveIn,PopShare,0.6
DriveIn_Every,DriveIn,Every,20
DriveIn_Enemies,DriveIn,Enemies,12
DriveIn_AwayMetres,DriveIn,AwayMetres,20
DriveIn_SeatRadius,DriveIn,SeatRadius,12
DriveIn_Seats,DriveIn,Seats,40
DriveIn_FilmSeconds,DriveIn,FilmSeconds,5
DriveIn_EndDamage,DriveIn,EndDamage,900
DriveIn_BossSlow,DriveIn,BossSlow,0.4
FireBrigade_On,FireBrigade,On,1
FireBrigade_SteamEvery,FireBrigade,SteamEvery,1
FireBrigade_SteamRadius,FireBrigade,SteamRadius,4.5
FireBrigade_SteamShare,FireBrigade,SteamShare,6
FireBrigade_PerBucket,FireBrigade,PerBucket,10
FireBrigade_TankHealth,FireBrigade,TankHealth,5
FireBrigade_CarHealth,FireBrigade,CarHealth,3
FireBrigade_MostPerWave,FireBrigade,MostPerWave,20
```

The `Pop…` and `Steam…` rows belong to the attacks of the Drive-in and the Fire Brigade, so they count even with the effect off.

Add the table to the list in `data/README.md`, or `check-data.mjs` complains.

### Code

Names as they are on `main`. Keep each effect in its own part of its weapon's file, so dropping one is easy.

| Effect | Where to start |
|---|---|
| **Storm grid** | `ATowerActor::Think`. If `Gather(Me, Range())` is empty, look again from the other towers. The shot also has to start at that tower, so `Muzzle()` needs the same switch |
| **Kraken** | `ARoundGame::StartWave`, where `Queue.Add` gets its road. Change the road and add the seconds, then sort again |
| **Tsunami** | Built, in `WeaponTsunami.cpp`. A siren for 3 s, then the wave takes 5 s from behind the tank to the beach of the road with the most towers. `ACrowd::Hold` carries everybody on its crest, `Ground` is for flyers, and bosses go back with `FSendBackAct::GoBack` on a short wave of their own. The wave is one model, `BigWave` from `art/super-weapons/big-one.blend`, laid end to end twelve times so it follows the ground. Whole whales burst out of its face, the one closest to the car just as the wave gets there, and the last one belly flops beside the heap |
| **Ghost army** | `AArsenal::CarAt()` and `CarFlat()`. Run `Advance` a second time with another place and its own timers. That's the biggest job of them all, because 68 places ask where the car is |
| **Alien abduction** | `FSurfer`: change what kind he is, lower his health, stop drawing the gear |
| **Crab bombers** | `ACrowd::Push` moves a boss back along his road. Parts go on as extra meshes |
| **Flamingo blender** | Count where the ring beats somebody. Keep the count in `AArsenal`, not in the weapon's timer |
| **Nuclear ducks** | A list of places in `AArsenal`, `ACrowd::Chill` for whoever stands in one |
| **Slip and slide** | A list of points behind the car, `ACrowd::Hold` while they race, `Push` for bosses |
| **Sharknado** | Counts for the round, so not in the tornado's own data. `Gather` around the tank, `Stop`, `Ground` |
| **Meteor shower** | `Chill` for everyone and `AirGravity` in `BuggySim` for the car. Put it back to its old value, not to 1 |
| **Dance floor** | Set the timers of all weapons and working towers to zero |
| **Fire tornado** | `ABuggyPawn::LaunchFrom`, as the geyser does it |
| **Pinball** | Built, in `WeaponPinball.cpp`. The machine goes wild for 2.4 s, as long as in its sound, then `ALootField::Drop` puts the chest in front of the car. A jackpot that is full after the wave's two chests waits for the next wave |
| **Drive-in** | Built, in `WeaponDriveIn.cpp` |
| **Fire Brigade** | Built, in `WeaponFireBrigade.cpp`. The tank gets its water from `ARoundGame::FillTank` |

**In endless mode,** swapping the merge out ends its effect right away: the foam, the sharks and the run disappear, and the jug is gone.

### F1 lines

All lines work right away, show their value and can be reset. On a new page, **Merge effects:**

- All merge effects: on
- One line per merge: on or off
- One line for each number in `merge_effect_stats`
- Start the effect of every merge on the car now (Enter)
- Fill the smoothie jug (Enter)
- Cover the map in foam (Enter)
- Set the ball hits to 2,490 (Enter)

When it's in, add the lines to [how-to-run.md](how-to-run.md#the-f1-menu).

### Order

1. **Storm grid, Kraken, Tsunami and Ghost army.** These merges change a round the least today. Kraken is the quickest to build, Ghost army takes longest.
2. **Alien abduction, Flamingo blender, Nuclear ducks, Crab bombers,** for the boss.
3. The other six. Slip and slide helps most there, Olé! and Jackpot are mostly fun.

**It's done when**

- you can switch each effect off alone, and the merge still works.
- someone who doesn't know the game can say after ten seconds what's different.
- no wave gets stuck because everyone keeps getting sent back.
- the final boss still gets to fight, with any of the 14.

## What the simulation says

**This is only a simulation.** It doesn't know if something is fun, and it drives worse than you.

Whole rounds on the coast on hard, with surfers coming from all sides and today's upgraded buggy. Each round starts the merge in wave 11, once without its effect and once with it. **All enemies had three times their health,** because otherwise 90 to 100% of the rounds are won anyway and no effect can show. 72 rounds per row, 144 for Tsunami and Ghost army. Rounds that were lost before wave 11 don't count.

| Merge | Rounds won | Health the tank loses per wave | What else changed |
|---|---:|---:|---|
| **Storm grid** | 63 → 85% | 30 → 9 | |
| **Kraken** | 85 → 89% | 25 → 15 | About 380 surfers per round have to walk around |
| **Tsunami** | 62 → 69% | 51 → 31 | Waves are over after 85 s instead of 116 s. But 14 cars got wrecked instead of 6 |
| **Ghost army** | 70 → 77% | 52 → 44 | Waves are over after 100 s instead of 125 s |
| **Alien abduction** | 90 → 93% | 27 → 18 | |
| **Crab bombers** | 98 → 98% | 5 → 0 | The final boss takes 152 s instead of 131 s, because he keeps getting sent back |
| **Flamingo blender** | 86 → 98% | 36 → 13 | The final boss falls after 131 s instead of 145 s |
| **Nuclear ducks** | 91 → 97% | 26 → 7 | The final boss falls after 116 s instead of 141 s |
| **Slip and slide** | 56 → 75% | 78 → 59 | |
| **Sharknado** | 75 → 78% | 45 → 46 | |
| **Meteor shower** | 100 → 98% | 0 → 3 | |
| **Dance floor** | 69 → 73% | 45 → 40 | |
| **Fire tornado** | 88 → 83% | 34 → 40 | The car gets hit half as often |
| **Pinball** | 85 → 86% | 31 → 24 | 5 more chests per round |

- **Differences of up to about 10 points can be luck,** for Tsunami and Ghost army about 8. So only Storm grid, Slip and slide and Flamingo blender clearly win more rounds. For the others, the tank's health and the length of the waves say more.
- **Olé!, Jackpot, Moon gravity and the Shark moat don't make you win more.** They're there because they're fun. If one of them feels weak in real play, turn up its numbers first.
- **The simulated driver takes every ride with Olé!,** also away from a tank that needs help. A person would choose.
- **It drives straight into the heap after the Big One.** That's where the extra wrecks come from. Watch this one when you play it.
- **Not simulated:** the limit of 30% for a foam chain, the car's own moon gravity, and the babies staying away from the car while the Grown-Up stands. Houses in the way of a shot or a slide aren't in it either.
