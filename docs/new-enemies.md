# Ten new enemies

**Decided by the owner on 23 December 2026:** the game gets about 20 normal enemies instead of 10. Later that day the bosses went from five to ten, see [new-bosses.md](new-bosses.md).

**Everything else here is our suggestion:** which ten, their names, waves and every number. Nobody has played with them. The numbers were only tried in the simulation.

The looks, sizes and movements for whoever models them are in [new-enemies/models.md](new-enemies/models.md).

## Is it enough today?

**For bosses yes, for normal enemies no.** There are plenty of outfits, but few different jobs.

| | Coast | Redwater | Giant dam | Endless |
|---|---:|---:|---:|---:|
| Normal enemies with waves | 6 | 6 | 6 | 6 |
| Only on this map | 0 | 0 | 0 | 0 |
| Bosses | 2 | 2 | 2, and four old ones come back | The map's own |
| Outfits for the basic surfer | 6 | 6 | 6 | The map's own |

- **The six:** surfer, small surfer, tower breaker, car hunter, kite surfer, crowd carrier. The small ones only come out of the crowd carrier, or fall off the surfer king.
- **Four more have models, but no waves, numbers or code:** rubber surfer, surfer leader, surfer chain, and tough surfers in gear.
- **All ten together have eight different jobs:** walk and hit (surfer, small and tough ones), smash towers, hunt the car, fly, burst into many, shrug off small hits, carry a prize, trap the car.
- **Seven of those eight walk up to something and hit it.** Nobody attacks from far away, helps the others, takes something from you or switches a tower off.
- **Bosses:** five for six places on the first three maps. The shark rider is Redwater's last boss and also the dam's halfway boss. [new-bosses.md](new-bosses.md) suggests the board giant for the dam instead.

**Next to other games:** Bloons TD 6 has few shapes, but nearly every one [asks for a different answer](https://tvtropes.org/pmwiki/pmwiki.php/Characters/BloonsTowerDefenseBloons): some can't be seen by most towers, some can't be frozen, blown up or pierced, some grow back. Vampire Survivors has [hundreds of enemies](https://vampire-survivors.fandom.com/wiki/Enemies), but most just walk at you, and the crowd is the challenge. This game has both a crowd and towers, so it needs the first kind of variety more than the second.

## The ten, in the order to build them

| | Enemy | What only this one does | How you beat it | First seen |
|---:|---|---|---|---|
| 1 | **Beachcomber** | Takes the XP lying around and runs home with it | Chase him. The sack bursts and gives back a quarter more | Coast, wave 4 |
| 2 | **Melon dad** | Throws from 80 m away | Drive out to him | Coast, wave 9 |
| 3 | **Worried mum** | Makes the others tougher | Get her first | Dam, wave 6 |
| 4 | **Cardboard sneak** | Towers don't see him | Your car exposes him | Redwater, wave 6 |
| 5 | **Hitchhiker** | Rides on your car to the tank | Flip, drift or land hard | Redwater, wave 7 |
| 6 | **Sandcastle builder** | Builds a place that more surfers come out of | Drive through it | Redwater, wave 9 |
| 7 | **Balloon seller** | Every hit takes one balloon, however strong it is | Many small hits | Redwater, wave 11 |
| 8 | **Lullaby singer** | Puts towers to sleep | Drive past them | Dam, wave 9 |
| 9 | **Get-along twins** | One wakes the other up again | Beat both within 4 seconds | Dam, wave 7 |
| 10 | **Tire roller** | Your car can knock him back through the crowd | Ram him from the front | Coast, wave 10 |

1 to 3 are the jobs the game misses most. If time runs out, leave out from the bottom.

**Rules they all follow**
- **The water tank is their goal,** like for everyone except car hunters. The one exception is a beachcomber with a full sack: he runs home.
- **Everybody hits the car when it's in reach,** each with their own damage.
- **They leave the road** like normal surfers, in groups of up to 8. The tire roller too, but he takes the steepest way down.
- **They're drawn in by Big Phony's bag** like normal surfers.
- **No warning for what's near the car.** An arrow is right for what you can't see: melons hitting the tank, a tower that fell asleep far away, a castle that opened.

## What each one does

The first numbers are in [enemies.csv](new-enemies/enemies.csv), with the same columns as `data/enemies.csv`. The special numbers are below. Health grows with the wave, like for everyone.

### 1 · Beachcomber
- **Every half second** he takes all XP on the ground within **8 m**. His sack holds **60 XP** and has four sizes, so you see how much he carries.
- **When it's full** he turns around and runs back the way he came at **7 m/s**. After about 220 m he's gone, and so is the XP.
- **Beaten,** everything in the sack drops, **times 1.25**. So it can be smart to let him fill it.
- He never touches XP you already have.

### 2 · Melon dad
- **Stops 80 m from the tank,** so he passes fewer towers on the way, and throws every **5 s** for **14** damage. The melon flies for 2 seconds in a high arc, so you see where it comes from.
- **If the car is within 35 m** he sometimes throws at it: 6 damage within 3 m of where the car was. Whoever keeps moving is rarely hit.
- The first try, 45 m and 40 health, didn't work: in the simulation he was beaten before he threw more than one melon in a whole round.

### 3 · Worried mum
- **Every 5 s** she dresses the **3** closest normal surfers within **12 m**. Each step gives them **half their full health** on top. Two steps at most, shown with the gear that exists: `tough1`, then `tough2`.
- **Only basic surfers** get dressed, not the special ones. That keeps it readable.
- When she's beaten, the others keep what they wear. Gurgle washes it off.

### 4 · Cardboard sneak
- **Towers can't aim at him** while he has his cardboard. What they fire at others still hits him if he's close, but doesn't expose him.
- **Any hit from the car, or driving past within 4 m,** knocks the cardboard away. So does his first hit on the tank.
- He's slow, 3 m/s, and hides best in a crowd that your towers are busy with.

### 5 · Hitchhiker
- **Jumps on** when the car passes within **5 m** below **13 m/s**. **Four** at most, and each one makes the car **6%** slower.
- **Gets thrown off** by a flip, a landing after more than 0.7 s in the air, or a drift longer than 0.8 s. He takes half his health in damage, and up to four surfers he lands on lose a quarter of theirs.
- **Within 25 m of the tank** he hops off by himself and starts hitting it. So shake him off before you go for repairs.
- He never hurts the car while he rides. It's a joke, not a punishment.

### 6 · Sandcastle builder
- **When he has 170 m left to walk** (110 m was too late, he was beaten first), he stops and builds for **8 s**. Beat him in that time and there's no castle.
- **The castle** lets out a small surfer every **5 s, 12** in all, then it closes and crumbles. It doesn't open when 700 surfers are already on the map.
- **Drive through it at 7 m/s or more** and it's gone. It doesn't slow or hurt the car. Towers ignore it.
- He builds one, then walks on like everyone else. Never on a tower square, a road bridge, a ramp or in water.
- **The wave isn't over while a castle is open.**

### 7 · Balloon seller
- **Eight balloons. One hit pops one,** no matter how strong it is, and at most one every **0.15 s**. Beams and burning count as a hit every half second.
- **When the last one pops** he falls. Everybody within 3 m loses a quarter of their health, and he's beaten.
- **Pulled down by the fan or by a jump,** he's an ordinary weak surfer for as long as he's down.
- He floats about 4 m up at 2.6 m/s, slower than kite surfers.

### 8 · Lullaby singer
- **Stops 45 m from an awake tower** and sings for **3 s**. Then it sleeps for **12 s**: it doesn't shoot, but keeps its XP and its upgrades.
- **Drive past within 15 m** and it wakes up. After waking up, a tower can't fall asleep again for **20 s**.
- One hit on him while he sings isn't enough. Beaten, stunned, frozen or pushed away, he has to start over.
- The first try, 24 m and 50 health, didn't work either: he hardly ever finished a song.

### 9 · Get-along twins
- **Two surfers with 35 health each,** always side by side. In the waves, one counts as one pair.
- **If one is beaten** he hangs in the shirt, can't be hit and doesn't attack. The other drags him along at **60%** of the speed and wakes him after **4 s** with **half** his health.
- **Beat the second one in that time** and both are done. They hug.
- XP and drops come only once per pair, at the end.

### 10 · Tire roller
- **Rolls at 6.5 m/s,** the fastest one on foot except for the car hunters, and still slower than any car.
- **Ram him** and he rolls **30 m** away from the car. Up to **10** surfers in his way lose **35%** of their health and fall over. Then he lies there dizzy for **3 s** and takes half as much damage again.
- He's the only one whom ramming doesn't slow you down for and doesn't hurt the car.
- **If he reaches the tank,** he crashes into it for 10, and again every 2 s.

## What towers and weapons do to them

They all use the crowd's body, so everything works as it does on a normal surfer unless it's listed here. **Taking away what's on the bone `board`** (the evolved seagulls, Finders Keepers) is the funny part:

| Enemy | Frozen or stunned | Pushed, lifted, in a bubble | Robbed by the gulls |
|---|---|---|---|
| Beachcomber | Stops collecting. A full sack stays full | Keeps the sack | Loses his detector and can't collect for 5 s |
| Melon dad | Doesn't throw | Walks back to 80 m first | The gull has his basket. He runs after it, no throws for 5 s |
| Worried mum | Doesn't dress anyone | The same | No bag, no gear for 5 s |
| Cardboard sneak | Still hidden, but he shivers and the cardboard shakes | Loses the cardboard | **Exposed for good** |
| Hitchhiker | Can't jump on | The same. On the car nothing reaches him | Only loses his backpack |
| Sandcastle builder | Building waits | Has to start over in the new place | No spade, building waits 5 s |
| Balloon seller | Hangs still. Freezing pops one balloon | The fan pulls him down, bubbles pop one balloon | **All balloons gone, he falls** |
| Lullaby singer | Has to start the song again | The same | No ukulele, no song for 5 s |
| Get-along twins | Both, always. They share a shirt | Both together | Only a board gone |
| Tire roller | The tire falls over, dizzy for as long | Rolls **twice** as far | Without a tire he's a normal surfer |

- **Turned around** (Superstar): all of them, except a fleeing beachcomber, who's already going that way. The hitchhiker loses interest in the car.
- **Carried off** (Whistler's lifeguards): all of them. The twins count as two, so they need Muscle Beach.
- **The weapons that glue or drag** (sticky ball, washing line, harpoon, conga line) hold them like anybody else. Whoever hangs there doesn't do their job. Twins come as a pair.
- **States in endless** (wet, cold and so on) work like on a normal surfer.

## Waves

The whole list is in [waves.csv](new-enemies/waves.csv), ready to add to `data/waves.csv`. Everything comes **on top** of today's waves.

| Wave | Coast | Redwater | Giant dam |
|---:|---|---|---|
| 4 | **Beachcomber** 3 | | |
| 5 | | | Beachcomber 3 |
| 6 | | **Cardboard sneak** 6 | **Worried mum** 2 |
| 7 | | **Hitchhiker** 5 | **Get-along twins** 6 pairs |
| 8 | Beachcomber 3 | Beachcomber 3 | Sandcastle builder 2 |
| 9 | **Melon dad** 4 | **Sandcastle builder** 2 | **Lullaby singer** 3, worried mum 3 |
| 10 | **Tire roller** 8, beachcomber 4 | Melon dad 4, sneak 10, beachcomber 5 | Lullaby singer 4, sneak 10 |
| 11 | | **Balloon seller** 8, hitchhiker 10 | Tire roller 12, twins 12 pairs |
| 12 | Melon dad 7, beachcomber 6 | Melon dad 5, builder 4 | Worried mum 5, melon dad 5, beachcomber 6 |
| 13 | Tire roller 12 | Balloon seller 12, sneak 12 | Lullaby singer 6, balloon seller 10, hitchhiker 10 |
| 14 | Tire roller 12, beachcomber 7 | Hitchhiker 10, beachcomber 7 | Worried mum 6, twins 14 pairs, tire roller 12 |
| 15 | Melon dad 8 | Builder 3, melon dad 5 | Builder 3 |

- **Each map brings something new:** three on the coast, four on Redwater, three at the dam. The dam meets all ten.
- **At most three of them in one wave,** and a new one comes alone the first time, or with one you already know. On the coast's wave 10 the beachcomber is the known one.
- **Waves 1 to 3 stay as they are,** so a new player learns the basics first.
- **There's room for the four with models:** the coast has gaps in waves 5, 6, 7 and 11.
- **Endless copies waves 12 to 15,** so each map's own enemies come along without extra work. Suggestion: from the fifth extra wave on, two random ones of the other maps join each wave. Then all of them come in endless on every map.

## Does it get too hard?

**No. With all ten, simulated players win about as often as without them.** Everybody roams and towers have the new ranges from [enemies-off-road.md](enemies-off-road.md).

| Simulated wins | Coast | Redwater | Giant dam |
|---|---:|---:|---:|
| Hard, without them | 87% | 85% | 78% |
| **Hard, with them** | 88% | 85% | 87% |
| Medium, without them | 93% | 88% | 87% |
| **Medium, with them** | 97% | 85% | 87% |

60 rounds per number, so each can be off by about 5 points, and differences below 10 points mean nothing. Redwater's beachcombers first came in wave 4. On hard, that wave then beat 9 of 60 players instead of 4, so they start in wave 8 now.

What happens in an average round on hard:

| | Coast | Redwater | Dam |
|---|---:|---:|---:|
| XP picked up by beachcombers | 460 | 320 | 110 |
| XP that got away with them | 50 | 25 | 10 |
| Melons that hit the tank | 7 | 3 | 1 |
| Castles opened, and driven through | | 4.0 and 2.1 | 2.3 and 1.4 |
| Balloons popped | | 120 | 60 |
| Times gear was handed out | | | 260 |
| Twins woken up again | | | 18 |
| Towers put to sleep | | | 3 |

- **Melon dad matters most.** On the coast, the tank ends a round with about 740 health instead of 960. Watch him first when you play.
- **The hitchhiker can't be judged like this.** Simulated drivers hardly ever slow down in a crowd, so he gets on about once in two or three rounds. People stop more often. His weight on the car isn't in the simulation.
- **The tire roller neither:** simulated drivers don't aim him at anybody, they only bump into him by chance.
- **The sneak is easier here than for people,** because simulated drivers see through cardboard.
- **It can't tell whether any of this is fun.**

To try it: apply `sim-roam.patch` as described in [enemies-off-road.md](enemies-off-road.md#files), then `git apply docs/new-enemies/sim-new-enemies.patch`, then `node sim/new-enemies-run.mjs 20 Hard`. It reads both tables in [new-enemies/](new-enemies/). Neither patch changes the game.

## For the code

- **New columns or a small table?** Six of them need numbers nobody else has. Suggestion: a table `enemy_moves` like `boss_moves` (`Name, Enemy, Stat, Value, What`), so `enemies` doesn't get 30 empty columns. The values are above.
- **New kinds** in the column `Kind`: `Thief`, `Thrower`, `Helper`, `Sneak`, `Hitcher`, `Builder`, `Balloon`, `Singer`, `Twin`, `Roller`. The game only asks for `Boss`, and the simulation also for `Small`, so new names don't break anything.
- **Where things go** in `Crowd.cpp`: jobs that make someone stop belong into `Move`, next to the attack on the tank. The sneak is one check where towers choose a target. Balloons and twins are one check each in `Hurt` and `Beat`. Castles can use `Births`, like the crowd carrier.
- **Effort:** the sneak, tire roller, melon dad and beachcomber are the cheapest to build. Hitchhikers need places on every car, sleeping towers a cap on every tower, and twins must always play the same frame.

**F1 menu.** The Round page can already drop in any enemy. Add these ten there, and a new page, **Special enemies:**

| Line | Default |
|---|---:|
| Special enemies in the waves | On |
| How many of them | 1 x |
| How much XP a beachcomber can carry | 60 |
| How far away melon dad stops | 80 m |
| Extra health for each piece of gear | 50% |
| Towers see cardboard sneaks | Off |
| Hitchhikers jump on below | 13 m/s |
| Small surfers from one castle | 12 |
| Balloons | 8 |
| How long a tower sleeps | 12 s |
| Seconds to beat the second twin | 4 |
| How far a rammed tire rolls | 30 m |

## Thought about and left out

- **Another boss for the dam.** The five new bosses belong to the next five maps. If the dam should get its own halfway boss one day: the king's royal taster, who drinks your tank from 50 m away through a giant bendy straw, until you drive through the straw.
- **Surfers under an upside-down rowing boat,** safe from towers until you land on them. Good, but too close to the cardboard sneak and the board giant. The first one to add if there should be an eleventh.
- **Someone who heals others.** The worried mum does the same job, and gear is easier to see than health.
- **Swimmers.** They'd only fit where there's water, and it's still open whether cars keep surfing on all water.
