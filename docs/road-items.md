# Road items: Nana's Handbag and Grandpa's Nap

**Nana's Handbag is not an item anymore.** Decided on 23 December 2026: Big Phony throws it, see [big-phony.md](big-phony.md). Everything about the handbag below is out of date.

**On hold since 23 December 2026:** the items are being rethought, because surfers come from everywhere now. Please don't build them yet.

**Decided on 23 December 2026:** cheap items that you put down, that do one job and then break. You bring two kinds to a map, next to your four towers. The first two are Nana's Handbag and Grandpa's Nap, see [Items](game-plan.md#items) in the game plan. Points marked *(detail)* are smaller choices that are easy to change.

**The numbers fit surfers who walk off the roads,** as measured in the simulation on 23 December. Nobody has played with them yet, so they need a test drive. All of them are values in the table.

**In one sentence:** the handbag gathers a crowd, the crowd gets loud, and that wakes Grandpa, who blows them all away.

## The two items

### Nana's Handbag: takes the beating

A handbag as big as the buggy, with a clasp for a mouth. Surfers can't leave it alone and fight over what's inside.

1. Everyone nearby drops what they're doing and runs over, **also surfers who are chasing you, and the car hunters on their geese.** While they're busy with it, they leave your car alone *(detail)*.
2. They hit it until it bursts. A smaller handbag is inside, and inside that one a tiny purse.
3. When the purse gives up, only her false teeth are left. They chatter away across the ground and are gone.

### Grandpa's Nap: one big blast

Grandpa sleeps in a deckchair, with a newspaper on his belly. He snores.

1. Surfers near him make noise. He mumbles, and one eye opens.
2. When enough of them are close at the same time, he sits up and shouts. Everyone around him flies back, and kite surfers fall out of the sky.
3. He folds up his chair and stomps off, grumbling.

**Your car wakes him too:** boost past him or land a jump beside him. That's how you use him when the crowd is too small, or when you don't want to wait.

Nobody gets hurt. They tumble, sit up and shake their heads.

### Not the same as Big Phony

| | Nana's Handbag | Big Phony |
|---|---|---|
| Where | Wherever you put it | On a tower square |
| What it does | Holds one crowd until it's broken | Fools surfers all round long, and falls on them |
| Car hunters | Always | From tier 4 on his Superstar path |
| Upgrades | None | Two paths |
| Broken | Gone | You repair him |

If both are in reach, a surfer takes the nearer one *(detail)*.

## The rules

1. **Both are there from the first round.** With exactly two items there's nothing to choose, so the page before a round needs no change yet.
2. **One of each per wave,** and never two of the same kind on the map *(detail)*.
3. **An item stays until it's used up,** also into the next wave *(detail)*.
4. **Placing:** open the building view as always. The two items sit beside the towers. Pick one, click the ground, and it falls from the sky when the game goes on. No new button.
5. **Where:** anywhere surfers can walk, on or off the road. Not in water, not on a tower square, and not within 25 m of the tank, so it can't be a cork in the bottle. On or right beside a road is best, because that's where most surfers still pass.
6. **Price:** 10 XP plus 4 for each wave. That's 22 in wave 3 and 66 in wave 14. A tower costs 60 to 70. Before a wave starts, the price is the one of the coming wave.
7. **No upgrades and no repairs.** They grow with the waves by themselves.
8. **Your car can't break them** and drives straight through.
9. **Bosses walk past the handbag.** Grandpa's shout stings them a little, but doesn't move them.
10. **Kite surfers in the air ignore the handbag.**
11. **Surfer chains ignore the handbag** *(detail)*. They only want your car, and they already have their weak spot.

## Build sheet

### Data

New table `data/items.csv`. A new item is a new row. Add the table to the list in [data/README.md](../data/README.md) too, or `check-data.mjs` reports a mistake. Otherwise it accepts the table.

```csv
Name,DisplayName,BuildXp,XpPerWave,PerWave,Health,HealthPerWave,Reach,Holds,WakeCount,WakeSeconds,WakeReach,BlastRadius,HealthShare,BossShare,PushBack,StopSeconds,FromTank,What,Ready
Handbag,Nana's Handbag,10,4,1,170,17,35,15,0,0,0,0,0,0,0,0,25,Surfers stop to fight over it until it bursts,False
Grandpa,Grandpa's Nap,10,4,1,0,0,0,0,6,2.5,12,16,0.35,0.03,12,1.5,25,Wakes up when the crowd gets too loud and shouts everyone away,False
```

| Column | Unit | What |
|---|---|---|
| `BuildXp`, `XpPerWave` | XP | Price in wave n: the first plus n times the second |
| `PerWave` | items | How many of this kind you can put down in one wave |
| `Health`, `HealthPerWave` | health | Handbag in wave n: the first plus n times the second. All three bags together: 60%, 30% and 10% |
| `Reach` | m | From how far away surfers come over |
| `Holds` | surfers | How many can be busy with it at once, also on the way there. The others walk on |
| `WakeCount`, `WakeSeconds`, `WakeReach` | surfers, s, m | He wakes when this many have been this close for this long |
| `BlastRadius` | m | How far the shout reaches |
| `HealthShare`, `BossShare` | share | Damage as a part of full health, so it still counts in wave 14 |
| `PushBack`, `StopSeconds` | m, s | How far they fly, straight away from him, and how long they sit there dazed |
| `FromTank` | m | Smallest distance to the tank |

- **A hit on the handbag** takes `TowerDamage` times the wave's damage, and at least 1. So tower breakers rip it open much faster than normal surfers.
- **The car wakes him** within 8 m, when it boosts or has just landed, if at least one surfer is inside the blast.
- **The noise fades** as fast as it grew when surfers leave.

### Code

Names as they are on `main`. The way surfers walk is being redone too, so settle `ACrowd::Move` with whoever does that before you touch it. Big Phony needs the same check for things that attract surfers, so build it once for both.

| Where | What |
|---|---|
| `GameData` | Load the table: `FItemInfo` and `Item(Name)`, like `FTowerInfo` and `Tower(Name)` |
| New `RoadItem.h`, `.cpp` | One actor for both kinds: health or noise, its stage, its animation. Pauses with the game |
| `ARoundGame` | `CanPlace(Name, Where)` and `Place(Name, Where)` next to `CanBuild` and `Build`. Keep the items in a list like `Towers`. Reset the count per wave in `StartWave`, clear everything in `Restart` |
| `ARoundGame::Fight` | Move the items on in the same small steps as everything else |
| `FSurfer` | `int32 Item`, which handbag he's busy with |
| `ESurferMood` | A new `HitItem`. It works like `HitTower`: walk there, swing, and go on when it's gone |
| `ACrowd::Move` | Look for a handbag **before** the part "after the car". Otherwise angry surfers and car hunters never see it. When somebody goes over, set `AngryUntil` to 0 |
| `ACrowd::Swing` | `HitItem` hurts the item where `HitTower` hurts the tower |
| Shout | `Gather` around him, then `Hurt`, `Push` away from him and `Stop`. `Push` doesn't move kites, so use `Ground` for them |
| `ABuggyPawn` | `OnLanded` for landings, `GetState()` for boosting |
| `SRoundScreens` | Two cards next to the towers in `Cards`. Today a click always means a square, so this needs a click on free ground: from the mouse to the ground, then `CanPlace` |

**Watch out for these**

- **`FDamageFrom::IsCar()` is true for everything that isn't a tower.** Without a change, Grandpa's shout counts as the car's damage and makes surfers angry at you. Give it an `Item` name and let `IsCar()` check that too. `SourceOf` needs it as well, so surfers fly away from him and not from the car.
- **`Push` and `Stop` have rest times.** Somebody who was just pushed by the water cannon wouldn't move. Stopping can be forced with `bForce`. Pushing has no such switch yet, so add one for the shout.
- **Gamepad:** there is no mouse to point with. Keep the item in the middle of the picture and move the view with the right stick, then A puts it down.
- **While you choose a place:** a see-through item, a circle for its reach like the towers have, and red where it can't go. For Grandpa, show the blast.

### The F1 page

A new page, **Items.** All lines work right away, show their value and can be reset.

- Handbag in front of the car, for free (Enter)
- Grandpa in front of the car, for free (Enter)
- Take all items away (Enter)
- Price: 100%
- How many of each kind per wave: 1
- Handbag: health 100%, reach 35 m, room for 15 surfers
- Handbag: pulls surfers off your car: on
- Handbag: pulls car hunters: on
- Grandpa: wakes from 6 surfers, after 2.5 s, within 12 m
- Grandpa: reach of the shout 16 m, strength 35%, push 12 m
- Grandpa: the car wakes him: on
- Wake Grandpa now (Enter)
- Show the reach of every item: off

When it's in, add the page to [how-to-run.md](how-to-run.md#the-f1-menu).

### What it needs from art and sound

The two models are being made separately. The code needs these from them:

| | Handbag | Grandpa |
|---|---|---|
| Parts | Handbag, smaller handbag, purse, teeth | Grandpa, deckchair, newspaper |
| Moves | Lands, wobbles when hit, bursts open, teeth chatter and run | Lands asleep, snores, one eye opens, shouts, folds the chair, stomps off |
| Sounds | Clasp, thump, burst, chattering teeth | Snoring, mumbling, the shout, grumbling |
| On the ground | | A ring for the shout, like the one from the loud speakers |

Until they're ready, plain shapes are enough to test everything.

### Later, in endless

For the [reactions](endless.md#fifteen-reactions), the handbag leaves surfers **bonked** when it bursts, and Grandpa leaves them **floaty.** Together that's a **Home Run.**

### Order

1. The table, placing an item, and the F1 page, with plain shapes.
2. The handbag, with its three stages.
3. Grandpa, woken by noise and by the car.
4. The models and sounds. Then set `Ready` to `True`.
5. A test drive, then the numbers again.

**It's done when**

- you can put both down with mouse and gamepad, and never where they aren't allowed.
- somebody who's chasing you lets go of you and runs to the handbag, and so does a car hunter.
- the crowd at the handbag wakes Grandpa without your help.
- surfers don't get angry at you because of the shout.
- everything is still right after pausing, a new wave and starting over.

## What the simulation says

**This is only a simulation.** It knows damage and seconds, not whether something is funny.

**When everybody stays on the road.** Two towers, one crowd, no buggy. How many surfers get past, on average over 40 tries:

| | Wave 3, 90 come | Wave 8, 183 come | Wave 14, 103 come |
|---|---:|---:|---:|
| No item | 15 | 30 | 82 |
| Handbag | 5 | 18 | 78 |
| Grandpa | 5 | 28 | 62 |
| **Both** | **3** | **17** | **54** |

- **The handbag's health has to grow with the waves.** With a fixed 300 it lasted 12 seconds in wave 3 and only 5 in wave 14.
- **Whole rounds stay as they are.** On hard with a new buggy, players win 49% without items and 50% with both, over 390 rounds each. Differences up to about 7 points can be luck.
- **Items can't replace towers.** Without any towers, players win 2% on hard, and 3% with both items.

These runs used the first numbers: more health for the handbag (250 plus 25 for each wave), a reach of 14 m, and for Grandpa noise that adds up and a blast of 14 m.

**When most surfers leave the road.** A quarter stays on the road and the others walk in small groups. Half of them stay within about 6 m of the road and 90% within 35 m, which is what the tests of the new walking measured. Both items stand on the road. No towers and no buggy, so nobody gets beaten on the way. 120 to 150 tries each:

| | 16 surfers | 40 surfers |
|---|---:|---:|
| Come to the handbag | 13 to 14 | 15 |
| It lasts, in waves 3 to 14 | 19 to 21 s | 14 to 16 s |
| Grandpa's shout hits, with the handbag beside him | 9 | 11 |

- **Reach 35 m** covers 90% of the surfers who pass. More brought hardly anyone extra. That also keeps it well below Big Phony, who is meant to reach much farther.
- **Less health than first planned:** 170 plus 17 for each wave. Thinner crowds hit it less, and with 250 plus 25 one handbag kept them busy for up to 27 seconds.
- **Grandpa wakes from 6 surfers.** With 8, a thin crowd of 16 woke him in only 35% of the tries when he was alone. With 6 it's 77%, and beside the handbag he nearly always wakes. Your car can do the rest.
- **Noise mustn't add up over time.** Otherwise a few surfers walking by one after the other wake him, and the shout is wasted.

**What it can't tell:** the simulated players almost never woke Grandpa with the car. Packs of car hunters at the handbag weren't tested either. They could fill all 15 places at once, so try that first in the game.

## More ideas, not decided

Toy Bricks, Chewing Gum, Revolving Door, Bubble Wrap, Washing Line, Piggy Bank and Detour Sign. Don't build them yet, but keep the table open for more rows.
