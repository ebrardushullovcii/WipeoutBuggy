# Endless mode: crazy mixes

**Decided on 23 December 2026.** Endless is the place to experiment. Weapons can be replaced, but you never carry more than the normal limit, and a replaced weapon starts at level 1. Points marked *(detail)* are smaller choices that are easy to change.

The waves, points and stars stay as they are in the [proposals](proposals.md#g--endless-mode).

The code is written but not hooked in yet, see [endless-code.md](endless-code.md).

**Since [nonstop waves](nonstop-waves.md):** swapping, selling and moving work at any time, because the world stands still while you do it. With "start each wave yourself" it's between waves, as written here.

**In one sentence:** after a win you can swap anything between waves, towers can finish both paths, and mixed weapons and towers set off silly reactions.

## The rules

### Weapons and effects
1. **Six weapons and six effects,** like in a normal round.
2. **Between waves you can replace any of them** with any other finished one, as often as you like. No timer, no price.
3. **The new one starts at level 1.** The old one is gone. If you bring it back later, it starts at level 1 too. Effects work the same way *(detail)*.
4. **Undo is free until the next wave starts** *(detail)*.
5. **Super weapons can't be picked.** You bring in the two weapons and the effect, and level them until they merge, like always. That frees a place, as in a normal round.
6. **Replacing a super weapon** loses it. Its two weapons can then come back at level 1. After a win, weapons that went into a super weapon are no longer blocked *(detail)*.

### Chests
7. **Chests keep giving levels,** with the usual chance for two or three at once.
8. **Chests work like always.** The game pauses as soon as you touch one, you pick something, and it goes on where it left off.
9. **If everything is full,** a chest has three other cards, like in a normal round: XP for towers, garage points or repairs. One of them can be taken without asking for the rest of the round.
10. **No extra help for new weapons.** There are about 3 to 4 chests per wave, so one new weapon is nearly full after one wave. Doubling the levels made no real difference, so it's left out.

### Towers
11. **Every type you've unlocked** can be built, not only the four you brought.
12. **Sell or move a tower between waves and get all the XP back that you spent on it:** building, the upgrades you paid for, and the 1,500 XP of a merge. What the tower paid from its own savings, free upgrades and what Clamantha's coupon saved don't come back, or selling and building again would make XP out of nothing.
13. **Both paths can reach tier 6,** at normal prices, and the tower's savings count for all twelve upgrades.
14. **Looks:** the tower keeps the shape of its first finished path and gets a gold crown. No new models.

### Reactions
15. **Only in endless** for now. See below.

## Fifteen reactions

Every weapon and tower leaves a surfer in one of six states for about four seconds. If a **different** state arrives, something silly happens.

| State | From, for example |
|---|---|
| **Wet** | Personal wave, sharks, octopus, whale, water cannon, whirlpool |
| **Cold** | Frost exhaust, freezer, slip and slide |
| **Hot** | Fire trail, meteor landing, laser headlights, lighthouse |
| **Zappy** | Lightning link, loud speakers, disco ball, lightning tower |
| **Floaty** | Tornado, UFO, bubbles, black hole, seagulls, fan, ramp tower |
| **Bonked** | Beach ball, coconuts, ducks, crabs, flamingo, saw wheels, decoy, lifeguards |

| Mix | Name | What you see |
|---|---|---|
| Wet + cold | **Popsicle** | He freezes into a giant ice pop on a stick, and others bump into him |
| Wet + hot | **Geyser** | A steam fountain shoots him into the sky |
| Wet + zappy | **Conga Shock** | The shock hops from one wet surfer to the next, and they all dance in a line |
| Wet + floaty | **Bubble Trouble** | He drifts off in a huge bubble that pops over the crowd |
| Wet + bonked | **Belly Flop** | He lands flat and the splash knocks everyone over |
| Cold + hot | **Ice Crack** | The ice bursts and cubes fly everywhere |
| Cold + zappy | **Brain Freeze** | Stars around his head, and everybody near him stops |
| Cold + floaty | **Hail Yes** | He turns into a hail cloud over his friends |
| Cold + bonked | **Curling** | He slides back down the road like a curling stone |
| Hot + zappy | **Popcorn** | He pops and jumps, and sets off the ones beside him |
| Hot + floaty | **Hot Air Balloon** | His shorts puff up, he rises, then drops on the crowd |
| Hot + bonked | **Hot Potato** | He's tossed from surfer to surfer |
| Zappy + floaty | **Thundercloud** | A small angry cloud follows him and zaps his neighbours |
| Zappy + bonked | **Magnetic Personality** | Everyone nearby sticks to him in one big ball |
| Floaty + bonked | **Home Run** | He flies out over the sea with a crack of the bat |

- **Each reaction works once per surfer.** So five different ones beat the same one five times. That's the whole reason to mix.
- **The share is fixed:** a reaction takes a tenth of a surfer's full health, plus a little from those beside him. It still counts in wave 40. Bosses lose far less.
- **Six states instead of rules for every pair** means nearly any strange mix does something, and new weapons fit in by getting one state.
- **On screen:** only the biggest reaction nearby gets its name in big letters, with a chain counter. Smaller ones just play.
- **Faces stay clean:** no steam, ice, foam or soot around the mouth. Nobody gets hurt.

Reactions start **only in endless**, so normal rounds and their balance stay as they are. If they turn out great, some can move into normal rounds later.

## Build sheet

### Data

| Table | New | Values |
|---|---|---|
| `weapons` | Column `Leaves` | `Wet`, `Cold`, `Hot`, `Zappy`, `Floaty` or `Bonked`, from the list below. Super weapons too |
| `towers` | Column `Leaves` | The same |
| `reactions` (new table) | `Name, DisplayName, State1, State2, DamageShare, NeighborShare, Radius, BossShare, Ready, What` | 15 rows. All start with 0.1, 0.04, 4 m and 0.015 |
| `rules` | `StateSeconds` 4, `ReactionRestSeconds` 0.75 | How long a state stays, and the shortest time between two reactions on one surfer |
| `rules` | `EndlessOffPathTiers` 6, `EndlessRefundShare` 1, `ReplacedLevel` 1 | |

**Who leaves what**

| State | Weapons | Towers |
|---|---|---|
| Wet | PersonalWave, SquirtGun, SharkPack, GiantOctopus, WhaleDrop, SunscreenSlick, Tsunami, Kraken, FireBrigade | WaterCannon, Whirlpool |
| Cold | FrostExhaust, SlipAndSlide | Freezer |
| Hot | FireTrail, PopcornCannon, MeteorLanding, LaserHeadlights, FireTornado, MeteorShower | Lighthouse |
| Zappy | LightningLink, LoudSpeakers, DiscoBall, StormGrid, DanceFloor | LightningTower |
| Floaty | TornadoDrift, UFO, BubbleBlower, BlackHoleDrain, SeagullSwarm, Sharknado, AlienAbduction | GiantFan, RampTower |
| Bonked | BeachBall, FlipFlopLauncher, CoconutMortar, RubberDuckArmy, BoomerangSurfboard, GhostCars, RoofTower, HarpoonChain, SawWheels, CrabCrew, InflatableFlamingo, Pinball, GhostArmy, NuclearDucks, CrabBombers, FlamingoBlender, DriveIn, and ramming | Decoy, LifeguardPost |

These states are separate from today's wet, frozen and burning, so the freezer, storm and burning rules don't change.

### Code

Names as they are on `main`. Endless itself isn't on `main` yet, so this goes on top of the version that's being written.

| Where | What |
|---|---|
| `ACrowd::Hurt` in `Crowd.cpp` | The one place every hit passes through. Look up `Leaves` from `FDamageFrom` (weapon name or tower index), compare it with the surfer's other fresh states, set off a reaction, then remember the new state. Guard it, so a reaction's own damage can't start another one |
| `FSurfer` in `Crowd.h` | Six times (one per state), a 15-bit mask of reactions already used, and the rest time |
| `FLoadout` in `Loadout.h` | `Replace(Old, New)` puts `New` in at `ReplacedLevel`. `Roll` skips everything in `Merged`, so clear that set at the win |
| `ATowerActor::CanUpgrade` | Read `EndlessOffPathTiers` instead of `OffPathTiers` once the round is won |
| `ATowerActor::Upgrade` | Above 6+2, call `ShowTiers` with the first finished path at 6 and the other at 2, and add the crown. The part lists only know those mixes |
| `ARoundGame` | `Sell(ATowerActor&)` and `Move(ATowerActor&, Site)` next to `PayUpgrade`, only between waves. Then `LinkTowers()` |
| `RoundScreens` | The swap screen: its own button beside "next wave", car on the left, towers on the map. While you choose, show which reactions the new piece opens |

### F1 lines

A new page, **Endless:**
- Start endless right now
- Reactions in normal waves too: off
- Strength of reactions from the buggy: 100%
- Strength of reactions from towers: 100%
- How long a state lasts: 4 s
- Set off a reaction on the surfers ahead (pick one of 15, Enter)
- Both tower paths to tier 6: on
- Level of a replaced weapon: 1
- XP back when selling: 100%
- Size of the reaction's name on screen: 100%

### The first five reactions

The damage is what counts for balance. The show comes on top and uses `Stop`, which already keeps surfers from being held forever.

| | States | What happens | Can use |
|---|---|---|---|
| **Conga Shock** | Wet + zappy | A bolt hops to up to five surfers nearby. They all dance for a second | `Stop` with a dance clip, `Zap` |
| **Home Run** | Floaty + bonked | A crack of the bat. If the hit beats him, he flies far out over the sea with a splash. Otherwise he tumbles | `Kick`, `KnockDown`. Not `BlowToSea` for survivors, because starting the road again would be a much bigger effect than tested |
| **Popsicle** | Wet + cold | He turns into a giant ice pop for a second, then it bursts over the ones beside him | `Stop`, `IceBurst`, one new mesh |
| **Curling** | Cold + bonked | He slides a few meters back down the road on his belly and knocks others over | `Push`, slide clip |
| **Popcorn** | Hot + zappy | He pops up three times, and the ones beside him hop along | Hop on hot ground, `KnockDown` |

The first four work with the weapons and towers that are ready today. Popcorn needs the first hot weapon, so keep its `Ready` at `False` until meteor landing or fire trail is in.

Bosses take the damage and get the splash, but don't dance or fly. Faces stay clean: no ice, steam or soot around the mouth.

### Order

1. Replacing weapons, selling and moving towers.
2. The six states and the first five reactions.
3. Both paths to tier 6.
4. Fifteen reaction stickers, the other ten reactions, saved mixes and the picture at the end. Loading a saved mix brings missing weapons in at level 1, like any other swap.

## Is trying something new still worth it?

**Yes.** About 1,900 simulated endless runs in total, mostly on medium and the coast. Every run starts from a real simulated win with everything unlocked. Numbers are extra waves on average.

| | Extra waves |
|---|---:|
| Today's rules, winning build kept | 13 |
| **New rules with level 1** | |
| Winning build kept | 17 |
| One random new weapon every wave | 17 |
| Two random new weapons every five waves | 19 |
| Always working toward the next super weapon | 18 |
| Whole car and all towers replaced by a random mix | 15 |
| Whole car and all towers replaced by a good mix (the best eight of 48, played again with new luck) | **21** |

- **Swapping a weapon now and then costs nothing** on average, even if you pick at random.
- **Throwing everything away is a real gamble:** about two waves worse with a random mix, about four better with a good one. That's how it should be.
- **Super weapons don't take over.** Players who chased them made about eight in a run and lasted no longer than the others.
- **The fourth star stays reachable.** Even with everything replaced at once, 134 of 144 runs survived five extra waves.
- **Other maps and hard** were only tested with the earlier version, where weapons came in at full level. It worked on all of them.

## What to watch

- **Several lifeguard posts are too good.** They were in six of the eight best mixes, and each one can rescue a wrecked car every four waves. Decided for now: at most as many of them as the map has entrances, and each one keeps its own cooldown. The simulation doesn't have this limit yet. What was tested is one shared rescue for all of them: good mixes then last 18 waves instead of 21.
- **The buggy does only about a third of the damage,** and the goal late in a round is about half. The second tower paths add to that. In similar games, players turned against the mix when one half stopped mattering. Tune this when the new weapon numbers are final, first with the two F1 lines for reaction strength.
- **Differences of two waves or less can be luck.**
- **The simulation knows reactions only as damage.** Dancing and sliding surfers will change the numbers a bit.
- **Not simulated:** getting the XP of a merge back.
- **Frost exhaust is the only normal weapon that leaves cold.** Good to know for future weapons.

## In the simulation

The trial isn't in `sim/`, because its numbers were written into the code instead of `data/`. Once the new columns exist, these are the places:

- `hit` in `game.mjs`: states and reactions, like `ACrowd::Hurt`
- `play` in `game.mjs`, before `brain.between`: replacing weapons, selling towers and building again
- `next` and `nextFree` in `players.mjs`: the second path up to tier 6 after a win

Start every run from saved wins and compare the same wins with and without a change. That needs far fewer runs than playing whole rounds.
