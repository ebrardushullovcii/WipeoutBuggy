# Merged towers in the game

The code for all fourteen merged towers, and how to switch it on. How they look and move is in [art/merged-towers](../art/merged-towers), their numbers are in [merged_towers.csv](../data/merged_towers.csv) and [merged_looks.csv](../data/merged_looks.csv).

**Nobody has compiled or played Go With the Flow and Good Coach, Bad Coach yet.** They were written on a machine without Unreal, like the other twelve before them. `MergedMax.cpp` and the other files of the merged towers were checked with Clang against the project's real headers and hand-written stand-ins for the engine, so typing errors and wrong calls into our own code are unlikely. Engine calls, materials, speed and how it feels are untested. The model export and the movement bake did run, for all fourteen.

## Switch it on

1. **The code is hooked in already.** It's part of the `next` branch.
2. **Get the models.** The twelve are in `art/merged-towers`. Go With the Flow and Good Coach, Bad Coach come with pull request 137.
3. **Import the models:** `Game\Tools\Import-Merged.ps1`. `Import-Art.ps1` has to have run once before.
4. **Import what the surfers do in the two with Max Volume:** `Game\Tools\Import-Weapons.ps1`. Until then they fall over instead of drifting, and get hit instead of bumping heads.
5. **Build, press F1 and open the page Merged towers.**
6. **After testing one, set `Ready` to `True`** for it in `merged_towers.csv`. Only then does the build screen offer it. Both of its towers have to be ready too.

Without step 3 a merged tower still works: the two towers stay as they are, and only the new power is added.

### Where it's hooked in

| File | What |
|---|---|
| `GameData.cpp` | `merged_towers` and `merged_looks` in the list of tables, and `MergedTowers::AddTo` before `Load()` returns |
| `TowerAct.cpp` | `FTowerAct::For()` ends with `MakeMerged` |
| `RoundScreens.cpp` | Leaves the merged tower out of the map pins, the counts and the tags, and shows the merge and its price for a finished tower |
| `SoundBoard.cpp` | The sounds of all fourteen, and the music steps back when two towers merge |
| `MaxAct.cpp` | `FMax::Motivate` motivates every tower. No sweatbands on towers that are part of a merge, because their heads are hidden |
| `KickerAct.cpp` | No score of her own when she's in Good Coach, Bad Coach. There they give one together |
| `Crowd.h`, `Crowd.cpp` | Four new moves: `Drift`, `DriftDown`, `WhichWay` and `Bonk` |

### Together with the other new code

- **The new towers** (Gurgle, Glare, Whistler, Max Volume) also add lines to `FTowerAct::For()` and the list of sounds. Keep both. `MakeMerged` belongs at the end.
- **Selling and moving towers in endless mode:** `Buy()` tells `AEndless` what the merge cost, so it comes back when that half is sold. Selling or moving one half splits the merged tower.

## How it works

- **The two towers stay in the round.** They keep shooting, earning XP and upgrading, because a merged tower keeps everything both towers had. They're only hidden, and stand where the model has them.
- **The merged tower is a third tower** at the end of the list, with a character of its own like Kicker. It only adds the new power.
- **They share their health.** One knocked out means all are, and repairing one repairs all.
- **If one of the two disappears, the merge splits.** The other one shows up again.
- **Everyone is hit equally hard.** Only the first ten get the full show, such as a snowman, a cone or a ride. The number is in the F1 menu.

| File | What's in it |
|---|---|
| `MergedTowers` | Merging, splitting, price, attacks, damage, rides and luring. Shared by all |
| `MergedArt` | Draws the models. All of them are plain meshes that one picture of movements bends on the graphics card |
| `MergedShows.cpp` | Slushie Machine, Frankenfridge, Eel of Fortune, Bad Hair Day |
| `MergedCrowds.cpp` | Eight more |
| `MergedMax.cpp` | The two with Max Volume: Go With the Flow and Good Coach, Bad Coach |
| `MergedPage.cpp` | The F1 page |
| `Import-Merged.ps1` | Runs `export_merged.py` in Blender, `bake_merged.py` in Python and `build_merged.py` in Unreal |

### Go With the Flow

- **The attack:** 0.65 seconds in, a calm whirlpool 20 m wide opens in the thickest crowd. Up to twenty surfers get a rubber ring and cucumber on their eyes, drift around it, and go down the plughole one after the other. That's when it hurts them. Everybody else in reach is hit right away.
- **Whoever survives** comes back up out of the hole.
- **Your part:** drift within 10 m of the whirlpool, and everything goes twice as fast for as long as you drift.
- **SHHH!** Max shushes you when something hits the tower, or when you race past it at more than 80 km/h.

### Good Coach, Bad Coach

- **The attack:** after 0.55 seconds she shouts LEFT and he shouts RIGHT, with two arrows on the road. Up to twenty surfers in the thickest crowd hesitate, run into each other in the middle, and fly off in a pile. The others in reach stand there with no idea where to go, and are hit too.
- **Your part:** jump off the ramp. Both hold up a score, and together it's always 16. Then every tower is motivated for 8 seconds, `SixteenSeconds` in `rules.csv`, as strongly as Max's cassettes are at his level.
- **The ramp is 1.35 times as big as Kicker's own,** `Ramp` in `merged_looks.csv`. Her shape for the car grows with it.

### Add another one

1. Put its model in `art/merged-towers` with the clips `Idle`, `Attack` and `KnockedOut`, like the others.
2. Add a row to `merged_towers.csv` and one to `merged_looks.csv`.
3. Add its sounds to `SoundBoard.cpp`. Their names start with `Sound` from `merged_looks.csv`: `SlushieAttack`, `SlushieKnocked`, `SlushieCaught`.

That's enough for a tower that hits, holds, pushes, wets or lures. If it should do something nobody else does, give it a small class in `MergedShows.cpp` or `MergedCrowds.cpp`.

### The columns of merged_looks.csv

| Column | What it is |
|---|---|
| `Sound` | What its sounds in `SoundBoard.cpp` start with |
| `Place1`, `Place2` | Where the two towers stand in the model, in metres from the middle |
| `Gate` | How wide the way through the middle is, in metres. 0 is none |
| `HitSecond` | When the attack hits, in seconds after it starts |
| `Speed` | How fast the hit runs through the crowd, in metres per second. 0 hits everyone at once |
| `Turn` | How far it turns to aim, in degrees |
| `HurtAfter` | Seconds they're stuck before it hurts, so you see them stuck |
| `Frozen` | Whether caught surfers freeze |
| `Clip`, `BigClip` | What caught surfers do, and what big ones do |
| `Ramp` | How big Kicker's ramp is in it, next to her own. 1 for everybody without her |

## Decided by the agent who wrote it

The docs left these open. All are easy to change.

- **Merging has two prices in the rules:** `MergeXp` in endless mode, where every pair can merge, and `MergeRoundXp` in a normal round. At the endless price of 3,500 XP the simulated player won fewer normal rounds with a merge than without: 10 of 42 against 17 of 42 on the same rounds on Medium. It saved about 3.5 waves for it.
- **In a normal round it's something special.** `MergeChance` in `rules.csv` says in how many of 100 normal rounds it's possible, and then only one pair can. It's 20, see [the count](#counted-in-normal-rounds). The round's own seed decides, so a saved round stays what it was, and no other dice change. Without a finished pair side by side, a player never notices.
- **F1, page Merged towers:** the same number and the price live, a line that says whether this round is one of them, and the old switch for merging in every round as often as you like.
- **Two towers fit** when both have a finished main path, stand on linked squares and are at most 22 m apart. When towers can stand anywhere, change `Partner()` in `MergedTowers.cpp`: it goes by the group of the squares.
- **Attacks on a whole road** pick the busiest one and need somebody within 60 m. When enemies walk off the road, it should become the thickest crowd, see [enemies-off-road.md](enemies-off-road.md).
- **It waits for five surfers** before it attacks, or for a boss.
- **Slushie Machine, Snow Globe, Free Samples and Speed Trap hurt later,** 1.5 to 2.4 seconds after they catch somebody. Otherwise most would be gone before you see them stuck.
- **Gusto's wind tunnel** moves to the way through the middle.
- **Driving through the Car Wash** plays only `carwash_wash`, without the usual boost sound.
- **Her score comes from the speed of the jump:** 6 at 50 km/h, 10 at 100 km/h. He gives the rest of 16.
- **The score waits for an attack, and an attack waits for the score.** They can't do both at once.
- **Twice as many get the full show** in the two with Max, because one whirlpool and one crash hold more people. It follows the same number in the F1 menu.
- **Max reaches as far as before the merge.** His half still counts from the place where he stood.
- **The coaches' heads don't stop the car.** Only their legs do, so nobody bumps into them during the jump.

## Counted in normal rounds

26 December, in the harness, with the min-maxing player on all eight maps. Both sides played the same 112 rounds and built for a pair on purpose. "With" means a merge for 1,500 XP was on offer in **every** round, so the real effect at 20 of 100 is about a fifth of this.

| | Won without | Won with | Only with | Only without | Merged in |
|---|---:|---:|---:|---:|---:|
| Medium | 39 of 112 | 34 of 112 | 7 | 12 | 85 rounds |
| Hard | 30 of 112 | 38 of 112 | 19 | 11 | 104 rounds |

| Towers | Medium, without and with | Hard, without and with |
|---|---:|---:|
| Freezer, Lighthouse, Water cannon, Giant fan | 16 and 14 of 32 | 13 and 14 of 32 |
| Whirlpool, Lighthouse, Water cannon, Lightning tower | 9 and 11 of 40 | 5 and 11 of 40 |
| Whirlpool, Lighthouse, Water cannon, Decoy | 14 and 9 of 40 | 12 and 13 of 40 |

- **Neither difference is certain.** A count of 112 rounds is good to about 9 points either way.
- **On Hard the merge comes earlier,** because more surfers bring more XP. Early merges seem to help, late ones don't. If a bigger count confirms that, lower `MergeChance` first, not the price: Hard is only a little harder than Medium already.
- **The Decoy setup on Medium** is the one sign that a merge can cost a round. It becomes the Dunk Tank.
- **At 3,500 XP** Medium went from 17 to 10 of 42 rounds. Only 42 rounds were played, so that number is rough.

## Big enemies and bosses

Four towers use the moves from [art/big-enemy-moves](../art/big-enemy-moves/README.md). Whoever has no model or no move of his own does what `BigClip` in the table says.

| Tower | Tower breaker, crowd carrier, car hunter, kite surfer, small surfer | Bosses |
|---|---|---|
| Snow Globe | Each is stuck in a globe of his own size. The tower breaker and the small surfer can also ride in the big one. | A small globe gets stuck on them and bursts after 4 seconds |
| Car Wash | They ride in front of the brush with a foam hat. The kite surfer goes along for 30 m at most, and only if he hangs over the road. | They wash where they stand, 2.1 seconds |
| Free Samples | They lick, get stuck by the tongue, and come off again. If no ice cream is within 3.5 m of where they would have to stand, they get a cone of their own, up to half of all cones. | They refuse, 3 seconds |
| Speed Trap | A fright, then the guilty look | Nothing new |

- **A boss stops for his joke once per tower,** instead of the short blink that stops him otherwise. After that he only blinks, as before. While he opens doors, charges or smashes, nothing interrupts him.
- **The numbers come from `moves.json`** next to the art: how big each globe is, how far each tongue reaches, and where the hat sits. `bake_reactions.py` puts them into `crowd.json`.
- **Import:** first `Import-Weapons.ps1`, then `Import-Merged.ps1`. Both write the files they need from the art.

## What surfers do

Every merged tower has moves of its own for surfers, and for everybody else with a surfer's body: the leader, the builder, the worried mum and so on. Only the twins don't, because their two halves need clips of their own. `Clip` in the table counts for whoever doesn't have the move.

| Tower | What they do |
|---|---|
| Slushie Machine | The slush stops their legs, then they pull, have a taste and get a brain freeze |
| Car Wash | They ride their board in front of the brush, with a foam hat |
| Eel of Fortune | Three jolts with the board dancing over their head, then they're dizzy, and then they cheer, because they've won |
| Dunk Tank | They throw at the target while they wait. The wave carries them 1.3 m back, and they sit there and sulk |
| Snow Globe | Head over heels in the big globe, knocking on the glass in the small ones |
| Frankenfridge | They wait for the snowman, and he lifts them up while he hugs them |
| Free Samples | They lick, hang there by the tongue and come off again. Everybody gets a free place around the ice cream |
| Bad Hair Day | Charged up, then stiff as a starfish. All five of a clump are zapped at the same moment |
| Wacky Walter | They stop, look up, and dance like him until his hand comes |
| Bug Zapper | Arms out, chin up, towards the light. Close to the lamp they fly. Whoever it beats goes stiff and tips over |
| Flume of Doom | They sit in the ring with their hands up, and somersault out of the megaphone |
| Speed Trap | A fright, then the guilty look |

Decided by the agent who wrote it:

- **Everybody stops for Wacky Walter for 1.6 seconds,** until his hand hits them. Before, they walked on. In 12 rounds with and 12 without it, his damage was the same.
- **Whoever is stuck in slush, in a globe or in front of the camera gets up again** after a push from another tower, and is still stuck. Before, they lay there until it was over.
- **Without own moves everything is as before.** That's a switch in the F1 menu, `Everybody has moves of their own`.

A new move needs its file in `export_weapons.py` and `bake_reactions.py`, a name in `ESurferClip` and one in `ClipNames` in `Crowd.cpp`.

## Still missing

- **Bags for Big Phony's four merges.** The models have the moves and the sounds exist, but throwing waits for Big Phony himself.
- **Flume of Doom, Speed Trap and Big Phony's four** need towers that aren't in the game. Their new power can be tried in the F1 menu.
- **A few sounds for the two with Max.** `FlowFaster`, `FlowShush`, `FlowGone`, `CoachBonk`, `CoachScore` and `CoachBlame` still borrow from Gurgle, Kicker and Max. When each moment happens is in `art/speaker-tower/sounds.md` from pull request 117.
- **Go With the Flow** has only Gurgle's `whirlpool_loop` as its water.
- **Flume of Doom keeps Kicker's own ramp** as its shape for the car.

## What to test

For each tower: put it on a pair of squares, send 40 surfers, start its attack.

- [ ] The model stands in the middle, faces the road and moves
- [ ] The two old towers are hidden but still shoot
- [ ] The attack hits when the picture says so
- [ ] Surfers who ride or are stuck get free again, also when the tower is knocked out or split in the middle of an attack
- [ ] The car drives through the middle, and the camera stays out of the roof
- [ ] Knocking out one part knocks out all, and repairing works
- [ ] Splitting brings back both towers in their old places
- [ ] A new round leaves nothing behind
- [ ] Sounds play, and the loops stop with the tower

Go With the Flow:

- [ ] The whirlpool lies flat on the road, also on a slope and on a bridge
- [ ] The rings sit around the surfers, and the cucumber stays on their eyes
- [ ] Drifting around it speeds up the water and the surfers, and it calms down when you stop
- [ ] Nobody is left in the air when the tower is knocked out in the middle

Good Coach, Bad Coach:

- [ ] Drive over the ramp at 60, 75 and 95 km/h. The car doesn't get stuck, and lands on the road
- [ ] The cards show the same numbers as the text after landing
- [ ] All towers are motivated after the kid turns the board to = 16
- [ ] Both halves of the crowd crash in the middle, on the BONK! in the arrows

Once for all of them:

- [ ] In endless mode the build screen offers the merge, takes the XP and closes
- [ ] The frame rate with three merged towers and 300 surfers
- [ ] On a slope, the tower stands on the blocks and doesn't float
