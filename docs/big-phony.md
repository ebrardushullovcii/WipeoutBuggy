# Big Phony throws Nana's Handbag

**Decided by the owner on 23 December 2026,** see [decisions](decisions.md): Big Phony is the taunt tower. He throws Nana's Handbag into the thickest crowd near him, and surfers stop to fight over it. The bag is not an item anymore.

**Everything else here is a suggestion by agents.** That's all numbers, the bag that grows, the car's part, the new last upgrades and what the merged towers get. It's fine to build on and easy to change. Nobody has played it yet.

**In one sentence:** he "borrowed" the handbag from Nana as a film prop, throws it to the surfers, and while they fight over it, they don't walk to your tank.

He isn't in the game at all yet, so this covers the whole tower. The look of his upgrades stays as in the [tower designs](tower-designs.md#05--big-phony-the-decoy), and his model is finished in [art/decoy-tower](../art/decoy-tower/README.md).

## What he does

1. **He fools surfers himself.** Up to 7 at once come over from 75 m, because they think he's the water tank. After 4 seconds they notice the plywood and leave.
2. **He throws the handbag** into the thickest crowd within 75 m. Everyone within 20 m of it runs over and fights over it, until it's full.
3. **The bag bursts.** Inside is a smaller one, then a purse, then only Nana's false teeth, which run away.
4. **25 seconds later** he takes out the next one.

**Your car's part:** drive past him with at least 5 enemies after you, and he throws the bag at them. They let go of you. He works without you too.

## The rules

### The throw

1. **He waits with the bag in his hand** when it's ready, so you can see it from far away.
2. **He only throws at a real crowd:** at least 4 surfers within 12 m of each other, who can be fooled right now.
3. **He picks the thickest crowd.** With two alike, the one closer to the tank.
4. **He aims ahead.** From the start of the throw until the bag lies there takes about 3 seconds, and a surfer walks 12 m in that time. So aim at where the crowd will be, and correct it until he lets go.
5. **Where it may land:** only where surfers can walk (the [walking grid](../data/README.md#walking-grids)), at least 25 m from the tank and 10 m from him. If the spot is bad, take the nearest good one within 6 m, or else the next crowd.
6. **Each Big Phony has one bag at a time.** Two bags never land within 40 m of each other.
7. **He turns to the crowd first,** the whole tower, in about half a second. All his throws go to his front.
8. **Knocked out or toppling with the bag in his hand:** that bag is gone, and he takes out a new one as soon as he stands again, without waiting. A bag that's already lying there stays.

### The bag

1. **It pulls from the moment it lands.** Whoever comes is busy with it and leaves your tank, your towers and your car alone.
2. **There's only so much room,** counting those on the way. Everybody else walks on.
3. **A hit** takes the enemy's `TowerDamage` times the wave's damage, and at least 1. So tower breakers rip it open much faster.
4. **It's gone after 12 seconds at the latest,** counted from landing. Then the bag that's lying there bursts and only the teeth come out.
5. **Your car drives straight through it** and can't break it. Weapons and towers don't hurt it either.
6. **It does no damage.** Its job is to keep a crowd in one spot for everything else you have.
7. **He earns XP from it** the way the freezer does: a share when others hurt somebody who's busy with his bag.

**It grows with him.** The higher of his two paths counts:

| His highest tier | What he throws | Room for | Health in wave 3 | In wave 14 | How the health is split |
|---|---|---:|---:|---:|---|
| 0 to 2 | The purse | 8 | 55 | 101 | All in one |
| 3 and 4 | The smaller handbag, with the purse inside | 12 | 101 | 187 | 75% and 25% |
| 5 and 6 | The big handbag, with everything inside | 15 | 156 | 288 | 60%, 30% and 10% |

### Who falls for it

| | Big Phony himself | The bag |
|---|---|---|
| Surfers and small surfers | Yes | Yes, also those who are after your car |
| Tower breakers | Yes, he looks like the tank they want | Yes |
| Crowd carriers | Yes, for a few seconds. Then they go back to their road | The same |
| Car hunters | From Superstar 4 on | When he throws it at whoever is chasing you, and always from Superstar 4 on |
| Kite surfers | Yes | Not in the air. On the ground, yes |
| Surfer chains | No, they only want your car | No |
| Bosses | Never | Never |

If both are in reach, a surfer takes the nearer one.

### Nobody is held forever

**Whoever was fooled can't be fooled again for 12 seconds,** by any Big Phony or any bag. It starts when they leave him or when the bag is gone. That's `DecoyRestSeconds`, one timer for each surfer, and it counts for all of them together. So building ten Big Phonys doesn't freeze a crowd.

### How he survives

- **420 health,** about four times a water cannon, and he heals 10 a second.
- **Crash helmet** nearly halves the damage he takes.
- **At zero he's knocked out** like any other tower, with his opera death. He fools nobody and throws nothing until you repair him: park next to him, or pay XP.

## His upgrades

Names, prices and looks stay. **Bold** is new.

| Tier | Superstar: turn them around | Stuntman: fall on them |
|---|---|---|
| 1 | Spotlights: fools them from 95 m, and one fan in four runs back | Boxing gloves: whoever pokes him gets punched. **He punches the bag into the crowd** |
| 2 | Autographs: room for 14 fans, who stay longer, and more run back | Crash helmet: takes much less damage, and room for more fans |
| 3 | Paparazzi: flashes hurt and stun. **He throws the smaller handbag** | Wobble man: topples onto the biggest bunch, or when you ram him. **He throws the smaller handbag** |
| 4 | Fan club: car hunters visit too, **and fall for every bag** | Ten-ton bottom: swings both ways |
| 5 | Souvenir shop: fans drop XP. **He throws the big handbag** | Firework shorts: burns. **He throws the big handbag** |
| 6 | World Premiere, see below | Blockbuster, see below |

**World Premiere:** every 20 seconds, the thickest crowd he can see and everyone within 26 m of it gets hurt and runs back to put on something nice. **The false teeth run after them and snap at their heels.** The teeth are only for show.

**Blockbuster:** he rockets into the sky and lands on a crowd. **If his bag is lying there, he lands on everybody who's fighting over it.** That counts anywhere on the map, because at this tier he throws the bag as far as he likes:

1. When the bag has been lying there for 3 seconds and the rocket is ready, he starts. Otherwise the rocket goes to the biggest crowd, as planned before.
2. He lands on the bag. It bursts all at once, and the teeth fly out.
3. While he's in the air, he fools nobody and throws nothing.

The rocket is ready every 14 seconds and the bag about every 35, so roughly every second or third landing hits a bag.

**If you ram him from Stuntman 3 on with enemies behind you,** he topples onto them. The bag follows once he stands again.

**Running back is decided, but not in the tables or the simulation yet.** The rules are in the [proposals](proposals.md#h--four-paths-four-jobs): about 80 m, at most twice for each surfer, never bosses, and nobody when a wave is nearly over. The rows for it are below.

## The four merged towers

Each merged tower keeps everything both had, so **he keeps throwing the bag, always the big one.** On top of that, the bag gets one twist from his partner:

| Merged tower | How the bag comes out | What's new about it |
|---|---|---|
| **Wacky Walter** (with the giant fan) | One of his long arms whips it away | **It flies up to 120 m.** When it bursts, everyone at it is blown 20 m back the way they came |
| **Dunk Tank** (with the water cannon) | It splashes out of his basin, dripping | **Everyone who fights over it gets wet,** which lightning loves |
| **Free Samples** (with the freezer) | It slides out of the freezer with frost on it | **When it bursts, they lick the frozen purse** and walk at half speed for 4 seconds |
| **Bug Zapper** (with the lightning tower) | It pops out of the lamp, glowing | **The last burst goes bzzt:** a shock of 4,000 for everyone within 6 m |

- **The merge powers themselves stay** as they are in `data/merged_towers.csv`.
- **Bag, merge power, rocket and premiere** each keep their own timer. If two rules say how far he throws, the longer one counts.
- **For the four models:** they only need one clear opening or arm where the bag comes out. No hand has to hold it. The flying, landing and bursting bags are the same as his.

**Next to other towers:** [Max Volume](max-volume.md), the support tower, makes his topple, flashes and rocket hit harder. Nobody is held longer because of it.

## Build sheet

### Data

**New rows for `data/tower_stats.csv`.** The two range rows replace today's, together with the other [new tower numbers](enemies-off-road/new-tower-numbers.csv).

```csv
Name,Tower,Path,Tier,Stat,Op,Value
Decoy_Base_0_Range,Decoy,Base,0,Range,Set,34
Decoy_Base_0_LureRange,Decoy,Base,0,LureRange,Set,75
Decoy_Base_0_BagEvery,Decoy,Base,0,BagEvery,Set,25
Decoy_Base_0_BagReach,Decoy,Base,0,BagReach,Set,75
Decoy_Base_0_BagPull,Decoy,Base,0,BagPull,Set,20
Decoy_Base_0_BagSeconds,Decoy,Base,0,BagSeconds,Set,12
Decoy_Base_0_BagLeast,Decoy,Base,0,BagLeast,Set,4
Decoy_Base_0_BagChased,Decoy,Base,0,BagChased,Set,5
Decoy_Base_0_BagCarReach,Decoy,Base,0,BagCarReach,Set,14
Decoy_Superstar_1_TurnShare,Decoy,Superstar,1,TurnShare,Set,0.25
Decoy_Superstar_2_TurnShare,Decoy,Superstar,2,TurnShare,Set,0.4
Decoy_Superstar_6_PremiereRadius,Decoy,Superstar,6,PremiereRadius,Set,26
Decoy_Stuntman_6_BagReach,Decoy,Stuntman,6,BagReach,Set,999
Decoy_Stuntman_6_RocketBagWait,Decoy,Stuntman,6,RocketBagWait,Set,3
```

| Stat | Unit | What |
|---|---|---|
| `BagEvery` | s | From the moment a bag is gone until he takes out the next |
| `BagReach`, `BagPull` | m | How far he throws, and from how far away surfers come to the bag |
| `BagSeconds` | s | The longest a bag lies there |
| `BagLeast` | surfers | The smallest crowd he throws at |
| `BagChased`, `BagCarReach` | enemies, m | How many must be after your car, within 25 m of it, and how close you have to pass |
| `TurnShare` | share | How many of his fans run back when they leave him |
| `PremiereRadius` | m | How wide the crowd is that runs back |
| `RocketBagWait` | s | How long the bag lies there before he lands on it |

**New table `data/handbags.csv`,** because the higher path decides the size. With rows in `tower_stats`, a finished Superstar who gets Stuntman 3 in endless would throw a smaller bag again. Add the table to the list in [data/README.md](../data/README.md) too, or `check-data.mjs` reports a mistake.

```csv
Name,FromTier,Holds,Health,HealthPerWave,Shares
Purse,0,8,42,4.2,1
HandbagSmall,3,12,78,7.8,0.75;0.25
HandbagBig,5,15,120,12,0.6;0.3;0.1
```

Health in wave n is `Health` plus n times `HealthPerWave`. `Shares` splits it over the bags inside each other, from the outside in.

**One row goes:** `Decoy_Superstar_6_PremiereSeconds`, because the crowd runs back now instead of standing around him.

**New rows for `data/rules.csv`:** `TurnBackMeters` 80 and `TurnBackMost` 2, for everybody who makes surfers run back.

**The merged towers** need four new columns in `data/merged_towers.csv`, 0 for all the others: `BagReach` (Wacky Walter 120), `BagPush` (Wacky Walter 20), `BagSlowSeconds` (Free Samples 4, at half speed) and `BagShock` (Bug Zapper 4000, within 6 m). For the Dunk Tank, the column `Wet` counts for the bag too.

### Moves and models

**No new model is needed.** The bags, the teeth and the surfers who tug at them are in [art/road-items](../art/road-items/README.md). His moves with the bag are being made there now and come with their own pull request. If a name or a time in that folder differs from this table, the folder is right.

| When | Clip | Lets go of the bag at |
|---|---|---:|
| With hands: takes it out, waits | `BagTake` or `PurseTake`, then `BagHold` or `PurseHold` | |
| With hands: throws the handbag | `BagThrow`, 2.1 s | 1.40 s |
| With hands: throws the purse | `PurseThrow`, 1.3 s | 0.63 s |
| Boxing gloves, Stuntman 1 and up | `BagPunch`, 1.7 s. He can't hold the bag before, so it does it all | 1.07 s |
| Superstar 6, his hands hold the statue | `BagShop`, 1.6 s. It shoots out of the souvenir shop | 0.80 s |

- **The flight:** the game moves the bag along an arc for 1.6 s. That's two loops of its `_Fly` clip, so two somersaults.
- **Then** `_Land` → `_Idle` until the first surfer arrives → `_Tug` → `_Strain` when little of this bag's health is left → `_Burst`. The next one pops out on frame 9 of the burst. The last one lets out `Teeth_PopOut`, `Teeth_Chatter` and `Teeth_Gone`.
- **With gloves or at Superstar 6 he can't show a waiting bag.** Then a small handbag sign over his XP bar says that it's ready.
- **Sounds:** a grunt for the throw, the clasp, a thump, ripping cloth, the pop, chattering teeth.

### Code

Names as they are on `main`. Free walking changes `ACrowd::Move` at the same time, see [enemies off the road](enemies-off-road.md#how-to-build-it), so settle the order with whoever builds that.

| Where | What |
|---|---|
| New `PhonyTower.cpp` | `ATowerActor::ThinkDecoy`, next to `StormTowers.cpp`. `RUN.Decoy` in `sim/more-towers.mjs` shows fooling, flashes, toppling and the rocket |
| New `Handbag.h`, `.cpp` | One actor for a thrown bag: which tower it belongs to, flight, stage, health, clips. It pauses with the game |
| `GameData` | Load `handbags.csv`, and the new columns of the merged towers |
| `ARoundGame` | A list of bags beside the towers, moved in the same small steps in `Fight`, and cleared in `Restart` |
| `FSurfer` | `int32 Lure` for the tower or bag, whether it's a bag, `double FooledRest`, and how often they ran back |
| `ESurferMood` | A new `Fooled`. It works like `HitTower`: walk there, swing, go on when it's over |
| `ACrowd::Move` | **One check for him and the bag,** before the part "after the car". Otherwise surfers who are after the car never see it. Whoever goes over gets `AngryUntil` 0 |
| `ACrowd::Swing` | `Fooled` hurts the bag, or him with `HurtTower` |
| `GetUp` in `ACrowd::Move` | Somebody who was knocked over goes back to the bag if it's still there, as with `HitTower` |

**Watch out for these**

- **Don't look through all surfers every frame.** Look for the thickest crowd only when a bag is ready, at most twice a second.
- **Walking around things:** the bag can lie behind a house. If the straight way is blocked, surfers follow the walking grid, or don't count as in reach.
- **Damage from the toppling tower and the Bug Zapper's bag** has to come from the tower in `FDamageFrom`. Otherwise it counts as the car's, and surfers get angry at you.
- **A knocked-out tower's bag** still needs its owner, for the XP and the size. Don't delete one before the other.

### The F1 page

A new page, **Big Phony.** All lines work right away, show their value, can be reset and are saved.

| Line | Default | Range |
|---|---|---|
| Big Phony on the nearest square, for free | Enter | |
| Throw a bag now | Enter | |
| Throw a bag at whoever is chasing me | Enter | |
| Which bag | By his tier | By his tier, purse, small, big |
| Seconds between bags | 25 | 2 to 60 |
| How far he throws | 75 m | 20 to 150 |
| The bag pulls from | 20 m | 5 to 50 |
| Room at the bag | 100% | 25 to 300% |
| Health of the bag | 100% | 25 to 400% |
| Longest time a bag lies there | 12 s | 3 to 30 |
| Smallest crowd he throws at | 4 | 1 to 20 |
| Only one bag on the whole map | Off | |
| Car hunters fall for it | From Superstar 4 | Never, from Superstar 4, always |
| How far he fools surfers himself | 75 m | 20 to 150 |
| Rest before somebody is fooled again | 12 s | 0 to 30 |
| Show his reach and the bag's | Off | |

His reach is also planned for the page "Crowd" in [enemies off the road](enemies-off-road.md#f1-menu-new-page-crowd). Keep it in one place, here. When the page is in, add it to [how-to-run.md](how-to-run.md#the-f1-menu).

### Order

1. Big Phony without the bag: fooling, his health, being knocked out, his F1 page.
2. The bag with plain shapes: throw, landing, pulling, health, time limit.
3. The car's part.
4. The models, moves and sounds.
5. Upgrades 1 to 6 on both paths. Then set `Ready` to `True`.
6. The merged towers, when their models are there.
7. A test drive, then the numbers again.

**It's done when**

- the bag never lands in water, on a roof or beside the tank.
- somebody who's chasing you lets go of you and runs to the bag.
- no surfer is fooled twice within 12 seconds, also with five Big Phonys side by side.
- everything is still right after pausing, a new wave and starting over.

## What the simulation says

360 rounds for each line, on hard, on all three maps, with three in four surfers off the roads and the new tower ranges. Simulated players built about four taunt towers each round.

| | Wins | Towers knocked out in a round |
|---|---:|---:|
| Other towers instead, no taunt | 64% | 4.4 |
| Big Phony, reach 75 m | 58% | 2.5 |
| **Big Phony who throws the bag** | **61%** | **2.6** |
| Half Big Phonys, half a second taunt tower that holds more | 61% | 2.9 |

- **None of them clearly wins more often.** Differences up to about 7 points can be luck. So he's there for the fun and to protect your other towers, not to make you win.
- **On average, 8 to 9 surfers came to a bag,** and it lasted 10 seconds.
- **More pull isn't the way to make him stronger.** An earlier test with a reach of 100 m, or room for more fans, didn't win more rounds either.

**What it can't tell:** whether it's fun. These parts weren't simulated at all: running back, the new last upgrades, the four merged towers, and car hunters falling for every bag. Simulated drivers almost never came by with enemies behind them, so the car's part is untested too. If several bags at once look messy, try the F1 line for only one on the map.

**To run it yourself:** [`sim-bag.patch`](big-phony/sim-bag.patch) goes on top of the [patch for free walking](enemies-off-road.md#files). Apply both in a copy, then `N=20 S=100 node sim/taunt-run.mjs`.
