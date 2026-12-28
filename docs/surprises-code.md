# The runaway chest, the tank's hats and Dustin: how they work

The chest with legs and the nine hats, as planned in [more-surprises.md](more-surprises.md). What they look like, every clip and the places they sit in come with the [chest's](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/149) and the [hats'](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/140) models.

**This code has never been compiled in Unreal, and nobody has played it.** It was written without Unreal at hand. A normal compiler read the new files and the changed ones together with the game's real headers, with a hand-written stand-in for the engine, so expect a few things to fix in the first build. The chase was tried out in a small simulation on the real walking grids of the coast, Redwater and the dam.

## What's new

| File | What's in it |
|---|---|
| `Surprises.h`, `Surprises.cpp` | What they share, and the few questions the rest of the game asks |
| `RunawayChest.h`, `RunawayChest.cpp` | The chest: sits, notices, runs, skids, trips, digs itself in |
| `TankHats.h`, `TankHats.cpp` | The hats: which ones you have, how you win them, where they sit, the bounce |
| `MenuHats.cpp` | The sign in the garage where you pick a hat |
| `SurprisesPage.cpp` | The F1 page "Surprises" |
| `SurprisesCues.inl` | Their sounds |
| `data/surprises.csv` | Every number |
| `data/tank_hats.csv` | The nine hats, the newer maps' hats and what each one wants from you |

## Hook it in

**The chest and the hats are in the game.** The six small surprises have a page of their own: [small-surprises-code.md](small-surprises-code.md).

**Sounds.** None of these moments has its own sound yet, so they borrow from others. When there are real ones, put their names into `SurprisesCues.inl`.

## How it works

**The chest.** Once per round, from wave 6 on, one of the normal chests is not one. It keeps the same light and the same marks, so nothing gives it away. It notices you from 18 m, or 1.6 seconds before you'd arrive if you're fast. Then it leaves the list of chests and runs. Several times per second it looks in 24 directions and takes the one with the most room and the biggest gap to where your car is about to be. So it runs while you're far away and jumps to the side when you're close. It gets tired, and looks around less often towards the end. In the simulation a car that steers straight for it caught it after about 3 to 8 seconds.

**Caught.** The game pauses for the choice as soon as the car touches it, as with every chest. Behind the cards it still trips and spills everything. You pick twice, "GOT IT! PICK ONE!" and "AND ONE MORE!".

**Got away.** After 20 seconds it digs itself in, waves with one foot and leaves 30 XP.

**Where it won't show up:** waves with a boss or moving water, and spots it can't run from, like roofs and small islands. That's four of the twelve spots on the coast, two in Redwater and two at the dam.

**Saved rounds.** The save knows whether it already came, whether one is sitting there, and how many picks you still get. A chest that was running when you saved goes on running from the same place, with the seconds it had left.

**The hats.** You win each one for one silly thing in one round, and only once. The ones you get for winning a round need at least 10 waves. The first hat goes on the tank right away, and new ones show up in the results. In the garage, a small sign lets you pick one, or none. The hat sits on the bend of the right pipe, slips over the eye when the tank gets worried, and falls to the ground when it bursts. Every hit bounces it. The collection has its own file, `Hats.json`, so it doesn't touch the profile.

| Hat | How you win it | Works now |
|---|---|---|
| Sun hat | Win on the coast without a hit on the tank before wave 5 | Yes |
| Ice cream cone | Land ten flips in one round on the coast | Yes |
| Moon cheese | Get 10 points from the Big Cheese | Yes, in the storm tide, see [water-shows.md](water-shows.md) |
| Cowboy hat | Bump 25 tumbleweeds in one round in Redwater | Yes |
| Cactus | Win in Redwater with the Cactus hug on level 3 | Yes |
| Shark fin | Beat Joanie in Redwater without being wrecked once | Yes |
| Hard hat | Beat 20 surfers while they queue for the inspection | Yes, once the inspection's patch is in, see [small-surprises-code.md](small-surprises-code.md) |
| Shower cap | Get spat out by the Plughole five times in one round | Yes |
| King Kelvin's crown | Beat King Kelvin at the dam | Yes |
| Farmer's foil hat | Get 8 points or more for a crop circle | Yes |
| Hen's nest | Beat Big Brenda | Yes |
| Hay bale | Let the combine bale 25 surfers in one round | Yes |

A hat whose `Ready` is False in the table stays hidden in the garage. Since 26 December all nine can be won.

## Test it

F1, page **Surprises**.

1. **First of all:** the game starts, no table is reported missing, and a normal round plays as before, also without the models.
2. **The chest:** "put one 30 m ahead", then drive at it. Does it look like any other chest until it gets up? Do its feet touch the ground, also on slopes? Do they slide?
3. **The chase:** is it fun, and can you catch it? "Seconds to catch it", "speed" and "slower when it's tired" are the ones to try first.
4. **Caught:** two picks one after the other, and the round goes on after the second one. Also when all your slots are full.
5. **Got away:** wait 20 seconds. The foot waves, then the 30 XP are there.
6. **Saving:** quit while it runs, while it sits there, and between the two picks. Continue each time.
7. **Every clip:** "show this in front of the car".
8. **Hats:** "try one on", through all nine, with every state of the tank. Is the hat on the pipe, over the eye, on the ground? Does it turn along with the face?
9. **Bounce:** let something hit the tank, and with a big crowd too.
10. **Winning one:** "have this one, or give it back" for the sign in the garage. For real, the crown and the cowboy hat are the quickest.
11. **Garage:** the sign fits, also in a narrow window, with mouse, keys and gamepad.

## Decided while writing

The plan left these open. They're the simplest choice each time, and the numbers are in the table.

- **It comes in one of the waves 6 to 9.** With a fixed wave everybody would know after two rounds.
- **A fast car is noticed earlier.** At 18 m a car at full boost would be there before the chest is on its feet.
- **No arrow,** as the plan says. The F1 menu has a switch for it.
- **Shots and towers go through it,** and surfers ignore it.
- **It throws sand in the color of the coast,** on all maps. The other colors need a second model.
- **The F1 menu's "End this round: win" counts as winning,** so it can bring a hat too.

## Dustin

The owner's idea from 23 December 2026: once in a while, something on the map collects all the XP. A magnet already exists as an effect, so this is a vacuum cleaner. His name is **Dustin**, he wears goggles and a swim ring, and his model is in [art/finds/dustin](../art/finds/dustin/README.md).

**Nobody has seen him in the game yet.** The game's own test robot met him in rounds on all three maps, [without Unreal](harness.md) and without pictures. A first version compiled in Unreal 5.9.

1. **He comes from wave 5 on.** Each wave he has a 25% chance. After a visit he rests for six waves. That makes two or three visits in 30 waves, never two close together, and you can't know when.
2. **He falls from the sky 5 to 30 seconds into the wave** and lands beside a road that's already open. Never near the tank, near you, on a tower's square or close to a chest, and only on flat, dry ground that surfers can walk on, so a car gets there too. A pink light, his face on the minimap and an arrow show where.
3. **He waits 60 seconds.** The clock only runs while there's a fight.
4. **Touch him** and he hops on your roof. For 3 seconds every star on the map streams to his hose in big curves, the closest ones first. You keep driving. Each gulp sounds a little higher, and he gets fatter, but never so much that his belly gets between you and the road 12 m ahead.
5. **He also brings back a tenth of the XP that had faded** since his last visit, because stars only lie there for a while. That way it's a big stream even when you've just collected everything yourself. The faded stars rise from where they lay.
6. **Then he burps,** says how much it was, and flies off like a balloon somebody let go.

Hot dogs stay where they are, and he brings no XP of his own.

**What it's worth:** see [balance.md](balance.md#dustin-the-xp-vacuum).

**Saved rounds** know when he was last here, whether he's waiting and where, how long he still stays, and what had faded. If you save while he's sucking, you get the rest right away when you go on.

| File | What's in it |
|---|---|
| `Dustin.h`, `Dustin.cpp` | Everything he does |
| `DustinPage.cpp` | The F1 page "Dustin, the XP vacuum" |
| `data/surprises.csv` | His numbers, the rows that start with Dustin |
| `sim/dustin.mjs` | The same rules in the simulation |

### The little ones

Dustin comes two or three times in a round and empties the whole map. In between, little ones (28 December) stand on the map from wave 2 on, about twelve in a round. Drive over one, and every star within 110 m flies to the car. What has already faded stays gone.

They bring more XP. So that Medium and Hard stay as hard as they were, a surfer's star is worth 92% of its number there (`StarXp` in `data/difficulties.csv`). Easy keeps the whole star.

- **Where:** beside a road, never at the spot of the last few, more than 35 m from the tank, and always where a car can get to. From wave 14 on two wait at once, far apart. They're on the small map, pink with a white star.
- **How long:** 90 seconds, without the time between two waves.
- **Where in the code:** `LittleDustins.h` and `LittleDustins.cpp`. Their numbers are the rows that start with `Little` in `data/surprises.csv`, and their lines are on Dustin's F1 page.

**Try him:** F1, page "Dustin, the XP vacuum". Scatter 100 stars, put him 25 m ahead and drive into him. Do the stars reach his hose, also at full speed and in the air? Does he sit well on every car? Then "Let him come where he would" about ten times: can you always get there?

**He's the only thing that moves every star at once,** so look at the frame time with 400 stars in the air. The faded ones are bundled, so it's about 420 at most, unless more than that are lying there already.

## Not in here

- **The golden hat** for the twelfth star.
