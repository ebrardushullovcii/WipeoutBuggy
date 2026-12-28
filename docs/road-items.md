# Items you throw from the car

## How they work since version 13.1

**The owner's wish of 28 December 2026:** understand them without reading, look around freely while aiming, and have them matter late in a round. The numbers and the way they grow are agents' suggestions. Where this part and the plan below differ, this part counts.

- **You look around as always while you aim,** also to the back. The ring lies where you look and is pulled up to 6 m toward the thickest crowd there. Looking farther down brings it closer. Stop looking, and it stays with its crowd while the car turns. It only finds a new one when it's out of the picture or out of reach.
- **Grandpa's ring lies ahead of the crowd,** by 60% of the way it still walks. From letting go to his shout takes about 2.6 seconds, and in that time people walk 10 m and more. Without this, half of them had already passed him. The goat runs after them by himself and doesn't need it.
- **The two cameras that don't follow the mouse** still let mouse and right stick move the ring, and the car's turning doesn't drag it along. The old way is a switch in F1.
- **The ring shows what will happen.** Grandpa's shout runs outward again and again. The goats' first targets get a star, and a trail of dots runs to them.
- **People fly.** The shout runs outward at 45 m/s and throws them as it reaches them. Whoever stands on the tank's side flies at most a third as far, so nobody gets a free ride.
- **They grow by themselves,** in [`data/item_steps.csv`](../data/item_steps.csv): one, then three from wave 8, then five Grandpas and six goats from wave 18. After wave 30 they get 2% stronger per wave, up to 50%. The step only depends on the wave, so a saved round needs nothing new.
- **A goat fights where it lands first,** within 18 m of itself, and there it takes whoever is closest to the tank. Only when nobody is left around it does it run farther.
- **In a herd every goat runs right through:** everybody close to the one it butts goes flying too. With every step they are 30% bigger, each stands on a bright mark and leaves a trail of dust, so you find them in a crowd.
- **Ready again** with every new wave, and within a wave after `Recharge` seconds of fighting in [`data/items.csv`](../data/items.csv).
- **The two pictures** show how many will come and what they do: shout waves to both sides, or a star. Ready is a bright disc, waiting is a dark one with a clock around it. For two and a half seconds the last throw's count stands big above them, like "Grandpa: 143 sent flying".

## Do they change who wins?

Not on Medium, and a little on Hard. They're meant to be an extra. Counted with the harness on 28 December 2026 on all eight maps, 128 rounds each on the same seeds, give or take 4 points. The robot throws whenever it makes sense, so a person gets a little less out of them.

| | Medium won | Hard won | People hit in a round, Medium | Share of all damage, Medium |
|---|---:|---:|---:|---:|
| Without items | 59% | 18% | 0 | 0% |
| The items of version 13 | 70% | 17% | 490 | 0.4% |
| **Now** | **70%** | **26%** | **1,780** | **2.7%** |

An earlier count on other seeds had 73% and 70% on Medium and 28% and 32% on Hard, before and now. Both together, Hard is won about 6 points more often. **If that's too much, take it from the goats,** not from Grandpa: he clears the picture, they keep people away from the tank. With 12 butts each instead of 8 and 7 Medium went up to 78%, with 5 and 4 it fell to 62%. So be careful with `Uses`, `ButtReach` and `Recharge`.

# The plan before that

**This is the plan to build from.** It replaces the old one, where items lay on a road and waited. Surfers come from all sides now, so an item that waits in one place mostly waits for nobody.

**Decided by the owner on 23 December 2026:** you throw items from the car, like with a catapult. You see where they will land, and how far they fly depends on the item. You bring two kinds to each map, next to your four towers, and each has its own button.

**Everything else here is our suggestion,** also the first pair, that both are free, the buttons and every number. All of it can change after playing, so it's in the table or in the F1 menu. Nobody has played with it yet.

Nana's Handbag isn't an item anymore. Big Phony throws it, see [big-phony.md](big-phony.md).

## The first two

| | Grandpa's Nap | Angry goat |
|---|---|---|
| **Good for** | One thick crowd, right now | Stragglers everywhere, for half a minute |
| **What it does** | Lands asleep in his deckchair, wakes up and shouts. Everyone around him flies back, and kite surfers fall out of the sky. Then he folds his chair and stomps off | Lands on its feet, looks for whoever is closest to the water tank and butts them back the way they came. Then the next one |
| **How far you can throw it** | 20 m. He's heavy | 30 m |
| **Ring on the ground** | 16 m, the reach of the shout | 3 m, only the landing spot |
| **Gone after** | One shout | 15 butts or 30 s |
| **Damage** | 35% of full health, bosses 3% | 35% of full health for each butt, bosses 2% |
| **Push** | 12 m away from him, then 1.5 s dazed | 10 m back, then 1.5 s dazed |

They go together well: Grandpa is about aiming, the goat finds its own way. Nobody gets hurt. They tumble, sit up and shake their heads.

**Each is free and ready once per wave.** The next wave fills them up again, and unused ones don't add up. In the simulation, players who paid XP for two items won no more often than players without any, because the XP was missing for towers.

## Throwing

### Tap or hold

- **Tap** (shorter than 0.2 s): the item drops right behind the car. No aiming, for when you're in the middle of a crowd.
- **Hold:** a dotted arc and a ring on the ground show where it will land. **Let go** and it flies.
- **Changed your mind?** Press the other item's button while you hold. The item stays ready.

### Nobody can stop to aim

At 17 m/s you pass a spot 20 m ahead after 1.2 seconds. So the ring does most of the work, and you only correct it:

1. **It starts on the thickest crowd** within the item's reach, at most 35° to either side of where the camera looks. That's always inside the picture, also when you're slow and the view is narrower. No crowd there? Then it starts 15 m ahead, or at the item's longest throw if that's less.
2. **It sticks to the crowd** and moves along with it, while you drive and steer as usual. So holding and letting go is already a good throw.
3. **Mouse or right stick move it** along the ground: up is farther, down is closer. When you let it go within 6 m of another crowd, it sticks to that one. Far from any crowd it moves along with the car.
4. **At the longest throw it stops** and slides along the edge. If the crowd falls behind the car, the ring goes to the next one.
5. **It lands exactly where the ring was** when you let go, no matter how fast you drive or whether you're in the air. The ring never lies. No leading either: surfers walk slowly enough that it makes no difference (see [the numbers](#what-the-simulation-says)).
6. **The camera and the steering stay as they are.** The car combat game Wheels of Destruction [tried a camera that turns with the right stick](https://blog.playstation.com/archive/2012/03/08/balancing-control-and-combat-in-wheels-of-destruction). Its makers say people looked sideways, drove into walls and ended up standing in corners to shoot.

Splatoon [shows the path of a bomb while you hold the button](https://splatoonwiki.org/wiki/Sub-weapon) in the same way.

**Time doesn't slow down while you aim.** There's a line for it in the F1 menu, so it's easy to try.

### The ring has to be readable from a low camera

The camera sits about 3 m above the car, so far away the ground looks very flat. Worked out for a 1920 × 1080 picture at full speed:

| Distance | One meter farther is | A 5 m ring is this high | Grandpa's 16 m ring | A surfer |
|---:|---:|---:|---:|---:|
| 10 m | 8 pixels | 92 | 473 | 93 |
| 20 m | 3 pixels | 36 | 166 | 60 |
| 35 m | 1.4 pixels | 15 | 55 | 39 |

- **Move the ring in meters on the ground,** never by pointing at a pixel. Otherwise a tiny move of the mouse is worth 10 m.
- **A thin column of light stands in the ring,** about 6 m high, so you see it over people's heads.
- **Everyone inside the ring gets a bright outline.** That's how you know who it will hit.
- **Red ring:** nothing can stand there, like in water. When you let go, the item lands on the nearest good spot, and the ring shows that before you do.

### Buttons

| | Mouse and keyboard | Keyboard only | Gamepad |
|---|---|---|---|
| Item 1 | Hold the left mouse button | Hold Q | Hold LB |
| Item 2 | Hold the right mouse button | Hold E | Hold RB |
| Move the ring | Mouse | It aims by itself | Right stick |

- **Why the mouse:** the left hand steers with W, A, S and D. Holding Q or E takes a finger away from A or D, so those two are mainly for a quick tap, or for people without a mouse.
- **Why LB and RB:** the left thumb steers, so the D-pad is out. With LB and RB you can drive, steer and hold at the same time.
- **RB is a third button for drifting today,** next to B and X. This plan takes it away from drifting. B and X stay. If that feels wrong, an F1 line gives it back, and item 2 moves to the right side of the D-pad.
- **The trick button** of the cars isn't in the game yet. Keep it away from these: F on the keyboard and the left side of the D-pad are free.

### On the screen

Two round pictures at the bottom, each with its button. Bright means ready, gray means used until the next wave. When a new wave fills them up, they hop once.

## The catapult

A springboard from a swimming pool, folded flat against the car's right side. It suits the beach, it bends far back, and it goes *boing*.

- **Hold:** it folds out in 0.25 s and bends back with the item on it. The farther the ring, the deeper it bends.
- **Let go:** it snaps up, and the item leaves on the 4th frame.
- **Tap:** a short flick to the back.
- **Afterwards** it folds away in half a second.
- **The item sits on it small,** about a quarter of its size, and grows to full size in the first third of the flight. Grandpa's chair is 4.2 m wide and the buggy is 3.2 m long, so there's no other way.
- **It only looks like it pulls on the car.** It has no weight and no kick, so the approved driving stays the same.

### Brief for the model

| | |
|---|---|
| **Look** | White board with a coral edge and a rubber mat, two bent chrome tubes, one fat spring underneath. Worn by the sun, a duck sticker at the end |
| **Size** | Board 1.6 m long and 0.45 m wide. Folded at most 0.25 m thick |
| **Where** | A hinge low on the car's right side, in front of the rear wheel. **It must stay under 2.3 m above the road until you let go.** The camera looks over the car, and anything in the middle and higher than about 2.7 m covers the ring 20 m ahead |
| **Weapons** | It has no place in the weapon lists and takes none away. Try it with [`art/car-places`](../art/car-places/README.md), which knows every part on every car. A few parts can stand on the right running board. If something touches, move the hinge farther back |
| **Cars** | One model for all of them, with its own hinge spot for each car. On the motorcycle it's 0.62 times as big, like the weapons |
| **Bones** | Hinge, three along the board, spring |
| **Clips, 30 fps** | `Board_Out` 1–8, `Board_Hold` loop 48 (a light tremble, fully bent), `Board_Fling` 1–12 (leaves on frame 4), `Board_Flick` 1–10, `Board_Away` 1–15. For shorter throws, mix `Board_Hold` with the straight pose at the end of `Board_Out` |
| **Triangles** | 3,000 / 1,000 / 350 |
| **Sounds** | A creak when it bends, the boing, a whistle in the air |

## The goat

### How it behaves

1. **It lands** on its feet, shakes itself and is furious. 0.5 s.
2. **It picks somebody:** for every surfer on the ground, take the way he still has to the tank plus half his distance to the goat, both in meters. The lowest number wins. So it protects the tank, but doesn't run across the whole map for one step.
3. **It runs there** at 14 m/s, straight. If it doesn't get closer for a second, it picks somebody else.
4. **It butts.** He flies 10 m back the way he came and sits there dazed. After 0.5 s it looks for the next one. Nobody gets butted twice within 3 seconds.
5. **It leaves** after 15 butts, after 30 s or when the wave is over: one last look at everybody, then it trots off and pops away.

It leaves car hunters and kite surfers alone, runs through your car and your towers, and nobody can hurt it. Bosses lose 2% and don't move. When nobody is there, it stands and scrapes the ground.

### Brief for the model

There's no goat in `art/` yet. Same conventions as [the other models](../art/road-items/README.md): one unit is a meter, Z is up, it looks toward −Y, the origin is on the ground between its feet, 30 frames per second.

| | |
|---|---|
| **Look** | A white billy goat with a big round belly, thick curled horns and a beard blown sideways. He was in the middle of eating a beach towel when somebody threw him, so half a striped towel hangs from his mouth and flaps behind him. Eyebrows that say everything. Readable from behind and from 30 m away |
| **Size** | 2.6 m high with the horns, 2.8 m long, 1.3 m wide. Taller than a surfer, so you find him in a crowd, but only half as high as Grandpa under his parasol |
| **Bones** | At most 30, with jaw, ears, eyebrows, and three along the towel |
| **Triangles** | 10,000 / 3,300 / 1,100 |
| **Icon** | 512 × 512, see-through, with the sticker outline of the weapon icons |

| Clip | Frames | What happens |
|---|---|---|
| `Goat_Hold` | loop 48 | Sits on the board, chews, doesn't suspect a thing |
| `Goat_Fly` | loop 24 | Tumbles forward, all four legs rowing |
| `Goat_Land` | 1–16 | Four feet at once, a squash, shakes his head |
| `Goat_Run` | loop 16 | A gallop with big jumps. The game moves him 7.5 m per loop, which is 14 m/s |
| `Goat_Butt` | 1–16 | Head down, **hits on frame 6**, head up. Starts and ends in `Goat_Run` |
| `Goat_Mad` | loop 48 | Nobody there: snorts, scrapes the ground, looks around |
| `Goat_Leave` | 1–45 | Looks at everybody, spits out a thread of the towel, turns and trots off |

**When he hits:** a yellow star and a short *bonk*. The surfer plays the clips he has for being knocked over, and slides on his bottom at the end. For bosses only the star. **Sounds:** an angry bleat, hooves, the bonk, chewing.

Until the model is there, a white box with horns is enough.

## Grandpa, with the model he has

[The model](../art/road-items/README.md) fits as it is. Only the order changes, because he doesn't wait for noise anymore:

- **On the board and in the air:** `Sleep`, small and then growing. He doesn't notice a thing.
- **Landing:** the end of `Drop`, from the moment he touches the ground.
- **Then at once** `Wake` and `Shout`. The crowd flies on **frame 21** of `Shout`, about 1.5 s after he lands.
- **After that** `Fold` and `Stomp`, as before.
- **Fewer than 4 surfers within 16 m when he lands?** He goes on sleeping, so a bad throw isn't lost. He wakes when 4 are within 12 m for a second, or when you boost or land a jump within 8 m of him. If he's still asleep when the wave ends, he leaves.
- **He turns to the camera** when he lands, so you see his face.

## Build sheet

Names as they are on `main` at `12b4fcc`.

### Data

A new table, `data/items.csv`. A new item is a new row. Add the table to the list in [data/README.md](../data/README.md) too, or `check-data.mjs` reports a mistake.

```csv
Name,DisplayName,PerWave,Reach,Ring,WorksAfter,HealthShare,BossShare,PushBack,StopSeconds,Uses,Seconds,Speed,WakeCount,WakeSeconds,WakeReach,What,Ready
Grandpa,Grandpa's Nap,1,20,16,1.5,0.35,0.03,12,1.5,1,0,0,4,1,12,Wakes up and shouts everyone away,False
Goat,Angry goat,1,30,3,0.5,0.35,0.02,10,1.5,15,30,14,0,0,0,Butts back whoever is closest to the tank,False
```

| Column | Unit | What |
|---|---|---|
| `PerWave` | items | How many you get for each wave |
| `Reach` | m | Longest throw. 0 means it can only be dropped |
| `Ring` | m | Radius of the ring on the ground, and of what it does there |
| `WorksAfter` | s | From landing until it does something |
| `HealthShare`, `BossShare` | share | Damage as a part of full health, so it still counts in wave 14 |
| `PushBack`, `StopSeconds` | m, s | How far they fly and how long they sit there |
| `Uses`, `Seconds`, `Speed` | times, s, m/s | How often it works, how long it stays (0 is no limit), how fast it runs |
| `WakeCount`, `WakeSeconds`, `WakeReach` | surfers, s, m | When a sleeping one wakes up after all |

New rows in `rules`: `ItemTapSeconds` 0.2, `ItemFlightSeconds` 0.7, `ItemFlightSpeed` 50 m/s, `ItemAimAngle` 35°, `ItemStick` 6 m. **Time in the air** = `ItemFlightSeconds` + distance ÷ `ItemFlightSpeed`, so 1.1 s for 20 m.

### Code

| Where | What |
|---|---|
| `GameData` | Load the table: `FItemInfo` and `Item(Name)`, like `FTowerInfo` and `Tower(Name)` |
| New `Items.h`, `.cpp` | One actor that owns everything: what's ready, the aim, what's in the air, what's on the ground. `AArsenal` is a good model for it |
| Aim | `AArsenal::Thickest` already finds the thickest crowd. It needs the 35° as well |
| Flight | `AArsenal::MoveBombs` already does this arc: from, to, height, and `Floor` for the ground. Don't correct the aim in the air like the mortar does. Start at the end of the board |
| `EAct` in `GameSettings.h` | `Item1` and `Item2` with Q and E, LB and RB. `ABuggyPawn::MapKeys` only gives RB to the drift while nobody else holds it, so that solves itself. If somebody already uses one of these buttons for something else, theirs stays |
| Mouse buttons | A fixed second button for each, because the settings don't accept mouse buttons (`SMenuScreens::Heard`) |
| `ARoundController` | Press, hold and let go, plus the mouse and the right stick while you hold. While driving, both are free. The game doesn't capture the mouse (`DefaultInput.ini`), so capture it while the ring is out, or it gets stuck at the edge of a window |
| `ARoundGame` | `Fight` moves the items in the same small steps as everything else, `StartWave` fills them up, `Restart` clears them |
| Shout and butt | `ACrowd::Gather`, `Hurt`, `Push` and `Stop`. `Push` doesn't move kites, so use `Ground` for them |
| `SRoundScreens` | The two pictures at the bottom |
| Settings page | Two more rows. The list draws one every 69 pixels, so check that it still fits |

**Watch out for these**

- **`FDamageFrom::IsCar()` is true for everything that isn't a tower.** Without a change, items count as the car's damage and make surfers angry at you. Give it an `Item` name and let `IsCar()` check that too. `SourceOf` needs it as well, so people fly away from Grandpa and not from the car.
- **`Push` and `Stop` have rest times.** Somebody who was just pushed by the water cannon wouldn't move. `Stop` can be forced with `bForce`. `Push` needs the same for items.
- **"Back the way they came"** for the goat means against the direction they walk in, on and off the road. See [enemies-off-road.md](enemies-off-road.md).
- **Everything that stops the game cancels the aim,** without using the item: pause, building, a chest, a wrecked car. `ForgetKeys` already runs when the game stops or a chest opens.
- **While the F1 menu is open,** clicks on it belong to it and don't throw anything.

### The F1 page "Items"

All lines work right away, show their value, can be reset and are saved.

| Line | Default | Range |
|---|---|---|
| Item 1, item 2 | Grandpa's Nap, angry goat | Every item |
| Fill both up (Enter) | | |
| Ready again by itself | Off | Off, right away, after 5 to 60 s |
| How many per wave | 1 | 1 to 10 |
| Take all items away (Enter) | | |
| Longest throw of all items | 100% | 25 to 300% |
| Grandpa's longest throw | 20 m | 0 to 60 m |
| The goat's longest throw | 30 m | 0 to 60 m |
| Time in the air | 100% | 25 to 300% |
| The ring looks for crowds | On | On, off |
| The ring sticks to crowds | 6 m | 0 to 20 m |
| How fast the stick moves the ring | 25 m/s | 5 to 60 |
| How fast the mouse moves the ring | 100% | 20 to 400% |
| Up moves the ring closer | Off | On, off |
| Speed of time while aiming | 100% | 20 to 100% |
| RB throws item 2 | On | On: item 2. Off: drift, and item 2 is on the D-pad |
| Grandpa: reach of the shout, strength, push | 16 m, 35%, 12 m | One line each |
| Grandpa: shouts after | 1.5 s | 0 to 5 s |
| Grandpa: sleeps on when fewer are near than | 4 | 0 to 20 |
| Goat: butts, seconds, speed, strength, push | 15, 30 s, 14 m/s, 35%, 10 m | One line each |
| Show who gets hit by the last throw | Off | On, off |

100% for the mouse is 1.5 cm on the ground for each count the mouse sends. When the page is in, add it to [how-to-run.md](how-to-run.md#the-f1-menu), and the buttons to the table of controls there.

### Order

1. The table, two buttons, tap and hold, the ring and the flight, with a plain box that lands. **This is the part to play first.** If aiming isn't fun, nothing after it matters.
2. Grandpa, with his finished model.
3. The goat, as a white box.
4. The F1 page grows with each of these steps, not at the end.
5. The springboard and the goat's model. Then set `Ready` to `True`.

**It's done when**

- you can throw at full speed without slowing down, with mouse and keyboard, with only a keyboard and with a gamepad.
- somebody who only holds and lets go, and never moves the ring, still hits the crowd in front.
- the item lands inside the ring, also from a jump.
- surfers don't get angry at you because of an item.
- everything is still right after pausing while you aim, a new wave and starting over.

## What the simulation says

**This is only a simulation,** on Hard, with three quarters of the basic surfers off the roads and the new tower ranges. It knows distances and seconds, not whether something is funny. It doesn't know hills, houses or people who can't find the button.

A simulated player drives on, picks a crowd, lets go 0.8 s later and misses by a few meters. 27 rounds for each line, about 250 throws. Differences of about 1.5 surfers can be luck.

| Grandpa | Surfers his shout hits |
|---|---:|
| Dropped at the car | 13.7 |
| Thrown up to 15, 20, 25, 30, 35 m | 14.3, 13.2, 13.1, 13.9, 13.6 |
| Thrown up to 45 m | 12.7 |
| 25 m, aimed at where they'll be, or only at where they are | 13.1 or 14.3 |
| 25 m, missing twice as far, three times as far | 13.2, 11.5 |
| 25 m, twice as long to aim | 14.5 |

**What the longer throw changes, compared with the research before this plan:**

- **Not how many he hits.** 13 to 14, whether you drop him or throw him. The throw makes it more comfortable: you don't have to drive into the thickest crowd to use him. So choose the reach for how it feels and how well you see the ring.
- **Aiming doesn't have to be exact,** because the shout is big. Only throws that miss three times as far get worse.
- **The number 11.5 for "20 m in front of the thickest crowd" is out of date.** That player saw the whole map and Grandpa waited for noise. The ones above replace it.
- **The goat stays at about 13.** It finds people by itself, so the throw only saves it a few steps.
- **Small rings do need care.** A patch of 5 m, like one for toy bricks, reaches 22 when it lands on the crowd, 17 when it lands where the crowd is going to be, and 12 when you miss three times as far.
- **Whole rounds stay the same:** with a thrown Grandpa and a goat players win 48%, with a dropped one 51%, without items 41% (216 rounds each, give or take 3). The last two are from the runs before.

**What it can't tell:** whether 20 m feels far, whether you see the ring in a crowd of hundreds, and whether anybody finds the time to move it.

## Later items, not decided

Don't build these yet, but keep the table open for them. The reach is our first guess.

| Item | What it does | Longest throw |
|---|---|---|
| **Toy bricks** | Barefoot surfers hop on one leg and lose 20%. 40 steps, then they're gone | Tap: they pour out behind the car for 4 s. Hold: a sack flies 35 m and bursts over 5 m |
| **Chewing gum** | Pulls everyone within 20 m into one ball for 3 seconds. Then Grandpa | 25 m |
| **Bubble wrap** | Packs the biggest one for 8 seconds, bosses for 2.5 | 30 m, and the ring jumps to big ones |
| **Tickle feather** | The water tank has to laugh so hard that everyone around it flies back and gets wet | None. You press, and it works from anywhere |

Older ideas: Piggy Bank, and Washing Line for Redwater, which has real narrow spots. The Revolving Door and the Detour Sign are out, because both need a road.

**In endless:** Grandpa leaves surfers **floaty** and the goat leaves them **bonked.** For the [reactions](endless.md#fifteen-reactions), that's a **Home Run.**
