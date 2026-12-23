# Five more effects

**Decided by the owner on 23 December 2026:** the game goes from 15 effects to 20.

**Everything else here is our suggestion:** which five, their names and every number, the second keys for merges, and how effects look on the car. Nobody has played with them. The numbers were only tried in the simulation.

What to model and draw is in [more-effects/models.md](more-effects/models.md).

## The five

Each one has a job that none of the 15 does.

| | Effect | Its job | Level 1 | Level 2 | Level 3 | Goes well with |
|---:|---|---|---|---|---|---|
| 1 | **Wet socks** | Slows down whoever you hit, for 3 s | 12% | 20% | 30% | Personal wave, seagulls, everything that hits many |
| 2 | **Grudge** | Every hit on the same enemy makes the next one stronger | +6%, up to +60% | +10%, up to +100% | +15%, up to +150% | Laser, saw wheels, octopus. The one for bosses |
| 3 | **Show-off** | A landed flip or a long drift reloads weapons, and all weapons do more for 5 s | 1 weapon, +40% | 3 weapons, +70% | All, +100% | Whale, coconut mortar, everything slow |
| 4 | **Snacks** | Beaten surfers sometimes drop a hot dog that repairs the car | 5% chance, 4% repair | 8%, 6% | 12%, 8% | Everything that clears crowds |
| 5 | **Cactus hug** | Whoever hits the car hurts themselves and stumbles | 30% of their own full health | 60% | 100% | Flamingo, crabs, everything close up |

### Wet socks
**The joke:** nothing in the world is worse than wet socks. The surfers were barefoot. Now they aren't.

- The slowdown follows the same limit as all others, `MostSlow`. It doesn't add up with itself, a new hit only starts the 3 seconds again.
- It works on bosses as much as frost does, not more.

### Grudge
**The joke:** the car writes everything down.

- Counts for each enemy separately, at most one step every **0.5 s**, so a beam doesn't fill it in a moment. Only the car's own hits count.
- When the enemy is beaten the note is torn up. Nothing carries over.

### Show-off
**The joke:** you can't stop showing off, and the weapons are your biggest fans.

- **What counts:** a cleanly landed flip, a clean jump of at least 1.4 s, or a drift longer than **1.5 s**. At most every **3 s**.
- **Reload** means that the weapon goes off right now. The one with the longest wait goes first.
- The 5 seconds start again with each trick, they don't add up.

### Snacks
**The joke:** surfers never go anywhere without lunch.

- A hot dog lies there like XP, for `XpDropSeconds`, and the magnet pulls it in. A full car leaves it lying there for later.
- **At most 8 drop in a wave,** so it never replaces driving into the tank for repairs.
- Only from surfers beaten by the car, not by towers.

### Cactus hug
**The joke:** the car only wants a hug. Nobody ever hugs it twice.

- **A share of the attacker's own health,** so it stays useful in every wave. Our first version did a fixed 30, 70 and 150 damage, and late in a round that was nothing.
- **Bosses feel only 3%** of that. The same enemy is pricked at most once a second.
- The stumble lasts 0.5 s and follows the usual rest after a stun. The hit on the car still counts.

## A second job for effects that no merge needs

Today four of the 15 effects aren't needed by any merge: Lucky, big tank, armor and last stand. With five more it would be nine. So **nine merges get a second key: either effect opens them.** The first key stays as it is.

| Merge | Key today | Second key | Why |
|---|---|---|---|
| Fire tornado | Longer lasting | **Big tank** | More fuel |
| Pinball | Bounce | **Lucky** | It's a gambling machine |
| Dance floor | Bigger area | **Last stand** | The last one standing is still dancing |
| Nuclear ducks | Chain reaction | **Armor** | Somebody has to wear the protective suit |
| Tsunami | Bigger area | **Wet socks** | Obviously |
| Kraken | Giant mode | **Grudge** | It has eight arms and forgets nothing |
| Meteor shower | Air time | **Show-off** | It all comes down when you land |
| Flamingo blender | Critical hits | **Snacks** | It's a kitchen appliance |
| Crab bombers | Faster firing | **Cactus hug** | They pinch back |

Sharknado, Ghost army, Storm grid, Alien abduction and Slip and slide keep one key.

- **Mini evolutions follow by themselves.** The rule is that a weapon evolves with the same effect it needs for merging. So the two weapons of a merge accept both of its keys. The tornado is in two merges and gets three: longer lasting, more at once and big tank.
- **That's why evolutions shouldn't have their own list of keys.** [weapon-evolutions.md](weapon-evolutions.md) plans `Effect` and `Effect2` for each weapon. It's safer to work them out from the merges when loading, so the two can't disagree.
- **The recipe book** shows both icons with "or" between them. A question mark covers each until you've had it once.

**Does it make merges more common? No, and that's fine.** In the simulation, 70% of the winners who aim for a merge get one with 20 effects, and 72% with second keys. With 15 effects it's 75%. Differences that small could be chance. What the keys really do is give every effect a second reason to be picked.

## How effects look on the car

Weapons already fill the car. All 41 parts have carefully tested places on six cars, so effects can't take up space there.

**Our suggestion: every car gets one small aerial, and each effect hangs on it as a little charm.** Six hooks for six effects. The higher the level, the bigger the charm. The more you carry, the more ridiculous it looks, and it swings and rattles while you drive. That needs one tested spot per car instead of twenty.

| Effect | Charm |
|---|---|
| Wet socks | Two striped socks that never stop dripping |
| Grudge | A tiny notepad, full of tally marks |
| Show-off | A judge's card. 6.5 |
| Snacks | A hot dog on a string |
| Cactus hug | A small cactus with its arms wide open |

The other 15 can follow later. Their charm is what's on their icon: the flip-flop for bounce, the dentures for critical hits, the sausages for chain reaction.

**You also see it on the enemies,** otherwise nobody knows that it works:

- **Wet socks:** dark, dripping socks on their feet and wet footprints.
- **Grudge:** at half of its limit a sticky note appears on their back: KICK ME. At the limit there are three.
- **Cactus hug:** three spines in the bottom, and they hop once.
- **Show-off:** a card with a score pops up over the car for a moment. It's 6.5, however good the trick was. Only a double flip gets a 7.

Only for the 40 enemies closest to the car, so it stays cheap.

## Numbers from the simulation

Hard, the new buggy, 3 ways of playing. Everyone starts with one effect on level 3 and finds the rest as usual. "Nothing" starts without one. **Differences below about 8 points can be chance.**

| Starts with | Rounds won | Car wrecked | Rounds |
|---|---:|---:|---:|
| Nothing | 62% | 26% | 540 |
| The 15 of today | 59 to 78% | 9 to 29% | 240 each |
| Wet socks | 70% | 18% | 240 |
| Grudge | 70% | 20% | 300 |
| Show-off | 66% | 24% | 300 |
| Snacks | 70% | 18% | 300 |
| Cactus hug | 73% | 14% | 540 |

- **All five land in the same range as today's.** The strongest of the old ones is more at once with 78%, the weakest is longer lasting with 59%.
- **Four of them are stronger than our first try.** Show-off, Grudge and Snacks made no real difference at first, and neither did the fixed damage of the cactus hug.
- **Show-off came around 78 times a round,** about once every ten seconds. Only flips and drifts counted there, not big jumps, and simulated drivers don't do tricks on purpose. A player who tries will get more out of it. Look at this one first when you play.
- **Snacks:** 3.4 hot dogs eaten in each wave on average.
- **Cactus hug** does only 3 to 4% of the car's damage. What helps is the stumbling.

**To repeat it:** `git apply docs/more-effects/sim-effects.patch`, then `node sim/effects-run.mjs 80` for the table and `node sim/merges-run.mjs 50` for the merges. The patch changes `sim` and `data` only to try things out, so don't commit it as it is.

**Not to mix up:** [merge effects](merge-effects.md) are what a finished merge does to the whole round. This page is about the effects you pick from a chest.

## Build sheet

**Rows for `data/effects.csv`** are in [more-effects/effects.csv](more-effects/effects.csv). **Add them together with the code, not before,** otherwise a chest offers an effect that does nothing.

**New stats** in `FPower` (`Loadout.h`) and where they're read from the table (`Loadout.cpp`): `HitSlow`, `GrudgePerHit`, `GrudgeMost`, `TrickReload`, `TrickDamage`, `SnackChance`, `SnackHeal`, `Thorns`. `GrudgeMost`, `TrickDamage` and `SnackHeal` sit in `Stat2`.

| Effect | Where |
|---|---|
| Wet socks | Where the car's weapons hurt a surfer. Use the slowdown that frost uses |
| Grudge | Two values for each enemy: steps, and the time of the last one. It joins the sum in `AArsenal::Boosted()`, but it needs to know who is hit |
| Show-off | `ARoundGame`, where a landed trick is worked out and `News.Trick` is set, plus the end of a drift. The bonus goes into `Boosted()` |
| Snacks | `AArsenal::SurferBeaten()`, next to the chain reaction. The hot dog is an XP drop with a repair instead of XP |
| Cactus hug | `ARoundGame::HurtCar()`. Today it only gets the attacker's name, so it needs the attacker as well |

**Three rows for `data/rules.csv`:**

```csv
SnackMost,8,hot dogs,Most hot dogs that drop in one wave
ThornBossShare,0.03,share,How much of the cactus hug a boss feels
ThornRestSeconds,1,seconds,The same enemy is pricked at most this often
```

**Second keys:** one new column `Effect2` in `data/super_weapons.csv`, `None` for the five with one key. `FRecipe` in `Loadout.h` needs it too, also in `Has()`. In `sim/check-data.mjs`, `partOf` has to know the column. When both effects are on the car, the higher level counts.

**F1 menu:** the five appear in the list of effects by themselves. Also add: show numbers for grudge above enemies, drop 5 hot dogs, hang all 20 charms on the aerial in turn, and one switch for second keys.

**Sounds:** a wet squelch for the socks, a pencil scratch for each step of the grudge, a bored cough and one clap for show-off, a bite for the snack, a squeak and an "ow" for the cactus.

**To build first:** cactus hug and snacks. They need the least code and you notice them right away. Then wet socks, show-off and grudge.
