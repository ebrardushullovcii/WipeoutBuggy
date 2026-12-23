# Road items: Nana's Handbag and Grandpa's Nap

**Decided on 23 December 2026:** cheap items that you put down, that do one job and then break. You bring two kinds to a map, next to your four towers. The first two are Nana's Handbag and Grandpa's Nap, see [Items](game-plan.md#items) in the game plan. Points marked *(detail)* are smaller choices that are easy to change.

**Waiting for the new way surfers walk.** Most of them will soon leave the roads and come from all sides, see the [game plan](game-plan.md#enemies). Numbers marked ⏳ depend on that. Build them as values in the table, and expect them to change.

**In one sentence:** the handbag gathers a crowd, the crowd gets loud, and that wakes Grandpa, who blows them all away.

## The two items

### Nana's Handbag: takes the beating

A handbag as big as the buggy, with a clasp for a mouth. Surfers can't leave it alone and fight over what's inside.

1. Everyone nearby drops what they're doing and runs over, **also surfers who are chasing you, and the goose knights.**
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
| Goose knights | Always | From tier 4 on his Superstar path |
| Upgrades | None | Two paths |
| Broken | Gone | You repair him |

If both are in reach, a surfer takes the nearer one *(detail)*.

## The rules

1. **Both are there from the first round.** With exactly two items there's nothing to choose, so the page before a round needs no change yet.
2. **One of each per wave,** and never two of the same kind on the map *(detail)*.
3. **An item stays until it's used up,** also into the next wave *(detail)*.
4. **Placing:** open the building view as always. The two items sit beside the towers. Pick one, click the ground, and it falls from the sky when the game goes on. No new button.
5. **Where** ⏳: anywhere surfers can walk, on or off the road. Not in water, not on a tower square, and not within 25 m of the tank, so it can't be a cork in the bottle.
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
Handbag,Nana's Handbag,10,4,1,250,25,35,15,0,0,0,0,0,0,0,0,25,Surfers stop to fight over it until it bursts,False
Grandpa,Grandpa's Nap,10,4,1,0,0,0,0,8,2.5,12,16,0.35,0.03,12,1.5,25,Wakes up when the crowd gets too loud and shouts everyone away,False
```

| Column | Unit | What | Waits ⏳ |
|---|---|---|---|
| `BuildXp`, `XpPerWave` | XP | Price in wave n: the first plus n times the second | |
| `PerWave` | items | How many of this kind you can put down in one wave | |
| `Health`, `HealthPerWave` | health | Handbag in wave n: the first plus n times the second. All three bags together: 60%, 30% and 10% | ⏳ |
| `Reach` | m | From how far away surfers come over | ⏳ |
| `Holds` | surfers | How many can be busy with it at once, also on the way there. The others walk on | ⏳ |
| `WakeCount`, `WakeSeconds`, `WakeReach` | surfers, s, m | He wakes when this many have been this close for this long | ⏳ |
| `BlastRadius` | m | How far the shout reaches | ⏳ |
| `HealthShare`, `BossShare` | share | Damage as a part of full health, so it still counts in wave 14 | |
| `PushBack`, `StopSeconds` | m, s | How far they fly, straight away from him, and how long they sit there dazed | |
| `FromTank` | m | Smallest distance to the tank | ⏳ |

- **A hit on the handbag** takes `TowerDamage` times the wave's damage, and at least 1. So tower breakers rip it open much faster than normal surfers.
- **The car wakes him** within 8 m, when it boosts or has just landed, if at least one surfer is inside the blast.
- **The noise fades** as fast as it grew when surfers leave.

### Code

Names as they are on `main`. The way surfers walk is being redone, so settle `ACrowd::Move` with whoever does that before you touch it.

| Where | What |
|---|---|
| `GameData` | Load the table: `FItemInfo` and `Item(Name)`, like `FTowerInfo` and `Tower(Name)` |
| New `RoadItem.h`, `.cpp` | One actor for both kinds: health or noise, its stage, its animation. Pauses with the game |
| `ARoundGame` | `CanPlace(Name, Where)` and `Place(Name, Where)` next to `CanBuild` and `Build`. Keep the items in a list like `Towers`. Reset the count per wave in `StartWave`, clear everything in `Restart` |
| `ARoundGame::Fight` | Move the items on in the same small steps as everything else |
| `FSurfer` | `int32 Item`, which handbag he's busy with |
| `ESurferMood` | A new `HitItem`. It works like `HitTower`: walk there, swing, and go on when it's gone |
| `ACrowd::Move` | Look for a handbag **before** the part "after the car". Otherwise angry surfers and goose knights never see it. When somebody goes over, set `AngryUntil` to 0 |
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
- Handbag: pulls goose knights: on
- Grandpa: wakes from 8 surfers, after 2.5 s, within 12 m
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
5. A test drive, then the ⏳ numbers.

**It's done when**

- you can put both down with mouse and gamepad, and never where they aren't allowed.
- somebody who's chasing you lets go of you and runs to the handbag, and so does a goose knight.
- the crowd at the handbag wakes Grandpa without your help.
- surfers don't get angry at you because of the shout.
- everything is still right after pausing, a new wave and starting over.

## What the simulation says

**This is only a simulation.** It knows damage and seconds, not whether something is funny.

**On the road, the way it is today.** Two towers, one crowd, no buggy. How many surfers get past, on average over 40 tries:

| | Wave 3, 90 come | Wave 8, 183 come | Wave 14, 103 come |
|---|---:|---:|---:|
| No item | 15 | 30 | 82 |
| Handbag | 5 | 18 | 78 |
| Grandpa | 5 | 28 | 62 |
| **Both** | **3** | **17** | **54** |

- **With 250 health plus 25 for each wave,** the handbag lasts 11 to 13 seconds here. With a fixed 300 it lasted 12 seconds in wave 3 and only 5 in wave 14.
- **Whole rounds stay as they are.** On hard with a new buggy, players win 49% without items and 50% with both, over 390 rounds each. Differences up to about 7 points can be luck.
- **Items can't replace towers.** Without any towers, players win 2% on hard, and 3% with both items.

These runs used the first numbers for Grandpa: noise that adds up, and a blast of 14 m.

**Spread out, a first guess.** 80 surfers in 40 seconds, up to 60 m to each side, with wave 8 strength. No towers and no buggy, 40 tries:

- **The reach matters less than expected,** because only 15 fit at the handbag. It's full with a reach of 20, 35 or 50 m, and lasts 23 to 26 seconds. 35 m is a middle value to start from. A smaller crowd will need it more.
- **Noise mustn't add up over time.** With the first version, a few surfers walking by were enough to wake Grandpa, and his shout hit 9. When 8 have to be close at the same moment, it hits 12, with the same blast.
- **Without the handbag he sleeps on** when surfers spread that far. Then only your car wakes him. That's fine for the pair, but keep it in mind when more items come and somebody brings him alone.

**What it can't tell:** the simulated players almost never woke Grandpa with the car, and how surfers will really spread isn't known yet.

## More ideas, not decided

Toy Bricks, Chewing Gum, Revolving Door, Bubble Wrap, Washing Line, Piggy Bank and Detour Sign. Don't build them yet, but keep the table open for more rows.
