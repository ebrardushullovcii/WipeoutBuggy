# Does the game tell the truth?

A check of what a player reads against what the tables and the code do, on `next` at `6804cbad`, 25 December 2026. Findings by an agent, not decided by the owner.

Four earlier checks had already gone through most texts line by line: [game-texts.md](game-texts.md), [upgrade-cards.md](upgrade-cards.md), [cars-and-drivers.md](cars-and-drivers.md) and [tables-against-code.md](tables-against-code.md). So this one did three things: it looked at what is still open from them, at every table and text that changed since, and at the places they had not covered. Nothing was played, it was read and counted.

## In short

- **Six texts were wrong and are corrected** in the pull request that brings this document. The game did what was meant, or changing the game would change the balance.
- **Seven things are written down** because repairing them changes the balance.
- **Everything else that was checked holds**, and the list is at the end.

## Corrected texts

| Where | It said | The game does | Now |
|---|---|---|---|
| Chest card "Longer lasting" (`effects.csv`) | Sharks, ducks, trails and tornadoes stay longer | Only trails, pools and tornadoes last longer. Sharks, gulls, crabs and others get more damage, ducks reach farther, and 11 weapons get nothing (`weapons.csv`, column `LongerLastingStat`) | Trails, pools and tornadoes stay longer. Many other weapons hit harder |
| Ghost cars, level 4 (`weapon_levels.csv`) | Ghosts shoot farther | Ghosts don't shoot. Their "boo" ring grows from 5.2 to 6.1 m | Their boo reaches farther |
| Personal wave, level 4 (`weapon_levels.csv`) | Surfers ride it and get carried away | They are carried from level 1 on. Level 4 pushes harder, 2.5 to 3.5 | Stronger waves that carry surfers farther away |
| Clamantha, Dividend Day (`tower_upgrades.csv`) | The least upgraded tower gets its next upgrade for free | Only an upgrade of up to 400 XP (`ClamAct.cpp:304`), so never a tier 6 | ...gets an upgrade of up to 400 XP for free |
| Clamantha, Hostile Takeover (`tower_upgrades.csv`) | Takes a tenth of the strongest surfer | A tenth of a surfer, 3% of a boss (`ClamAct.cpp:159`) | ...and a little of a boss |
| Garage, armor fully upgraded (`MenuPrep.cpp:148`) | Fully upgraded: damage taken | Armor gives car health and ramming. It never lowers the damage taken | Fully upgraded: car health and ramming |

## Written down, because a repair changes the balance

1. **Longer lasting and the pets.** The game plan says "trails, tornadoes and pets stay longer". Sharks, ducks and the other pets don't: they get damage or reach instead. The text now says what happens. Making pets last longer is a balance change.
2. **Dividend Day gives tier 5.** [new-towers.md](../new-towers.md) says it "never gives tiers 5 or 6". Tier 5 costs 350 XP today and the limit is 400, so it does give tier 5. Either the limit goes below 350 or the document changes.
3. **Max Volume, Live on Air, is a step down.** Tier 6 sets `TapeDamage` to 0.65, tier 5 has 0.75 (`tower_stats.csv:469` and `:472`). The upgrade for 600 XP makes the nearby towers hit less hard. Still open from upgrade-cards.md.
4. **Black hole drain above level 2 doesn't slow more.** Its `Slow` goes to 0.65 and 0.7, and the rule `MostSlow` stops every slow at 0.55. Level 4 says "Pulls harder". Still open from upgrade-cards.md.
5. **"More at once" and the laser headlights.** The laser shows half its count, rounded down (`WeaponLaserHeadlights.cpp:98`), so the first and the third level of that card add no beam. Still open.
6. **"Faster firing" does nothing for meteor landing and tornado drift.** They go off on a landing and on a drift, not on a clock. The card says "Weapons go off more often". Still open.
7. **Tires and mud.** Some cars' tire upgrades say "Mud and water too" where the lowest speed is already reached, so nothing changes there. The numbers for sand were made new since and are right. Still open.

## Small things, left as they are

- **Surf Van tip:** "Hit it while its doors are open". Open doors mean it stands still and unloads (`Bosses.cpp:147`). It takes no extra damage then, which the tip may seem to promise.
- **"More kite surfers"** is the name of wave 9 in Redwater, the dam and the moon, and each brings one kite. "More car hunters" on wave 11 brings four.
- **Frost exhaust, level 5:** "Two exhausts and a long freeze". The second pipe is there to see. The cloud is one, and wider.
- **Medium shows "Their health +5%"** on the difficulty page, because the table says 1.05. That is true, and it may change with the harder Medium.

## Checked and found true

- **Difficulty page.** Surfers, their health, their hits and garage points are printed from `difficulties.csv`. The words fit: Easy has half the surfers, Hard has 20% more who hit 60% harder.
- **Wave names** of all eight maps and the short first round against `waves.csv` and the roads that open: first tower breakers, kites, car hunters, carriers and chains come in the wave that says so. The themed waves (air raid, goose stampede, demolition crew, everything bounces off) bring what they name.
- **The result cards.** "Two bosses" in the full round of Sunbreak Cay, one in the short first round, "five more waves bring a star", seven rivals in a race.
- **Boss tips** against `boss_moves.csv`: the giant's shield in front, the shark rider under the ground, the king's wave that does nothing to a car in the air, Thermidor on his back, the kite captain brought down by a fan or a jump.
- **Merged towers.** "A whole road" for the four that work on a road, the Car Wash filling the boost, drifting around Go With the Flow, the jump at Good Coach, Bad Coach.
- **Stars, spots and unlocks.** Tower spots 5 to 8 at 3, 6, 10 and 14 stars, 12 chest slots, the off-path stop at tier 2.
- **Garage texts.** The 30 tire lines that changed since the last check were made new together with their numbers.
- **Lifeguard post, Life jackets** now says 35%, as the table does. The Flamingo's first levels no longer speak of pecking.
- **"How to start".** F3 and its zip on the desktop, what the zip holds, "already running", the names of the settings pages, where the save is.
- **Towers and flyers.** `tower_flyers.csv` has its own test.
