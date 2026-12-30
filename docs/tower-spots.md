# Up to eight kinds of towers

On 24 December 2026 the owner said: "i think i want more towers per map btw maybe up to 8". Until then you brought four kinds to a round. Now you can bring up to eight.

Only "more, maybe up to 8" is the owner's. How you get there, the numbers and the screens are agents' choices, and all of it is easy to change.

![Five spots: four filled, one free, three still locked](tower-spots/picking-five.jpg)

![All eight spots filled](tower-spots/picking-eight.jpg)

## How spots open

You start with four spots, as before. Stars open the others.

| Spot | Stars | Towers you own by then |
|---|---|---|
| 1 to 4 | 0 | 4 |
| 5 | 3 | 8 |
| 6 | 6 | 12 |
| 7 | 10 | 15 |
| 8 | 14 | 15 |

Why not eight from the start:

- **The pick stays a choice.** A new player owns four towers. With eight spots there would be nothing to pick for a long time.
- **A new player's build menu stays small.** The owner felt overwhelmed in his first round, so the first rounds don't get eight cards to read.
- **Stars keep opening something.** The last tower comes at 9 stars. Spots 7 and 8 come after that, out of the 32 stars there are.

You may bring fewer kinds than you have spots, but at least one. The button says how many spots are still free and starts the round anyway.

The stars are the `TowerSpot` rows in `data/unlocks.csv`. The most is `TowerKinds` in `data/rules.csv`. Set the four rows to 0 stars and everybody has eight from the start.

## Tower choices for each map

Choosing a difficulty brings back that map’s towers in number-key order. A map without a saved team starts with your latest choice. Starting a round or leaving the picker with a changed, nonempty team remembers it. An empty selection keeps the last good team. The tutorial leaves your picks alone. Play again uses the team from the round.

The profile keeps the existing ordered `lastChoice.towers` and adds `towersByMap`, an object with one array per remembered map. An older save supplies the first list from its last map. Missing or locked towers are skipped and the list fits the available spots. A temporary F1 limit leaves the longer saved list intact until you change the team. Switching **Remember towers for each map** off in F1 → Round uses the shared choice and keeps the map lists for later.

## What changed

- **Picking screen:** one row with all eight spots. Up to four they're as big as before, more of them move together. A free spot shows a question mark, a locked one its lock and its stars.
- **After a round:** when your stars open a spot, the results say so, like they do for a tower.
- **Build menu:** up to five kinds keep the big cards. From six on the cards are slim: picture, price, name and a number. The tower's one-line job shows above the card you're on. Endless brings every kind you own, so there the cards stand in two rows.
- **Keys:** 1 to 9 and 0 take the tower with that number while you build. LB and RB step to the next tower you can pay for. Everything that worked before still works.
- **Upgrades and the upgrade book** needed nothing. They never counted on four.
- **Merging** needed nothing. Merges between two kinds only happen in endless, and there you already have every kind.

![The build menu with eight kinds](tower-spots/build-menu.jpg)

The world behind the build menu is black here because the cloud takes these pictures without drawing it.

## Saved games

- An old save with four towers loads as it is. Nothing is added to your pick.
- A pick with more towers than you have spots is cut to your spots. That happens when F1 lowers the number.
- A round you left keeps all its kinds, also when it has eight.
- "Unlock everything" in F1 opens every spot too.

## In the F1 menu

All on the page "Round". They work right away, and the picking screen follows while it's open.

| Line | What it does |
|---|---|
| Most kinds of towers you can bring | 1 to 12, starts at the 8 from the table |
| Every tower spot is open, without stars | For trying eight on a fresh save |
| Tower spots | Shows how many are open and how many kinds this round has |
| Tower parts in view | Shows how many parts all towers show and how many are different. Enter writes it to the log |
| Kinds of towers in a round without the menu | For rounds started with `-Round`. It was the old line and no longer cuts what you picked in the menu |

## Balance

Eight kinds make a good player a little stronger on medium, and the difference is inside what 72 rounds can show. No balance number was changed for this. The numbers stay with the threads that tune them.

The simulator played the same 72 medium rounds twice with the game's own code: Coast, Redwater and Dam, 24 each, with the player who plans well from [harness.md](harness.md#thousands-of-mixes) (`--only good`). Once with his four kinds, and once with eight: both towers that hold surfers in front, a decoy, and four kinds that do damage behind them. He builds the same 35 towers either way, spread evenly over his kinds.

| | Won of 72 | Coast | Redwater | Dam |
|---|---|---|---|---|
| 4 kinds | 24 | 6 | 8 | 10 |
| 8 kinds | 29 | 10 | 8 | 11 |

- **Round by round it goes both ways.** 9 rounds are won with both, 15 only with four kinds and 20 only with eight.
- **More kinds don't add towers or XP.** You pay for every tower as before. What you gain is the choice during a round.
- **A real player picks, and the simulated one doesn't.** He spreads his towers evenly over whatever he brought. Somebody who brings eight and builds the four that fit the map does at least as well as with four. So the real gain is likely bigger than these 5 rounds, and only play can say by how much.
- **Not measured:** an average player, easy and hard, six kinds, and the five new maps.

The rounds ran on the balance thread's numbers from 24 December, with the settings of its last report: `MIX_MAPS="Coast Redwater Dam"`, good player, medium. That report has 30 of 72 for four kinds where this run has 24. The rounds don't match seed by seed, so something differs between the two runs, and the two rows above are only comparable with each other.

## Speed

The speed test already builds 45 towers of all kinds, so its worst case didn't change. What does change is how many different parts are in view. Counted in the real game with 30 towers, half of them finished, like a full map before its last wave:

| Towers | Parts shown | Different parts |
|---|---|---|
| The four lightest kinds | 531 | 109 |
| Four heavy kinds | 1,407 | 272 |
| The first eight kinds | 803 | 335 |
| The eight heaviest kinds | 1,319 | 503 |

- **How many parts there are depends on which kinds you build,** not on how many kinds. Four heavy kinds show more parts than eight mixed ones.
- **How many different parts there are goes up about three times** with the kinds you'd normally bring, and about two times in the worst case.
- **With [pull request 241](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/241) most of this goes away.** There every finished tower is one mesh, so 30 finished towers are 30 meshes whatever their kinds, instead of hundreds of parts.

The cloud has no real graphics card, so there is no frame time here. On the PC, F1 > Round > "Tower parts in view" shows the same count in any round.

## Tested, and not

- `-MenuTest=spots` plays all of this in the real game in the cloud: the picking screen with four, five, six and eight spots, fewer than the spots, none, the F1 number, the build menu with its keys and shoulder buttons, endless, a saved round with eight kinds, and the count above. 27 of 27 stops pass.
- It has never run on the PC, and no person has played it yet.
- Whether eight slim cards read well at a glance is a question for the owner's eyes.
