# What tower upgrades cost, and towers that upgrade themselves

*27 December 2026. The owner decided that every upgrade has a fixed price, that higher ones cost more, and that a tower can work towards an upgrade by itself. How it works in detail is agents' choice, and the owner hasn't played it yet.*

## Prices

Every tower has the same prices, on both paths. They're `XpCost` in `data/tower_upgrades.csv`.

| Tier | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| XP | 30 | 50 | 90 | 200 | 350 | 600 |

## Savings

- **A tower saves what it earns by fighting,** for any of its upgrades. The bar on its tag shows how far that gets it towards the next step.
- **Its savings pay first,** and the player's XP pays the rest. What's left over stays with the tower, so paying never costs anything extra.
- **Before,** a full bar was one free upgrade of any size, and paying emptied the bar. The table `tower_bars` is gone.
- **Free upgrades** only come from the King of the Sandcastle's crown and from Clamantha's Dividend Day. They're still good for any open tier and leave the savings alone.
- **Old saved rounds** lose nothing: a waiting free upgrade is still one of any size, and the bar becomes savings.
- **In endless,** savings count for all twelve upgrades. Selling a tower only pays back what the player paid, not its savings.

## Goals

- **Right-click any upgrade** in the upgrade panel, or press G, or X on a gamepad. The same again removes the goal. Beside the upgrades, the right mouse button still goes back.
- **The tower buys every step there** as soon as its savings and the player's XP are enough together. One step every half second, and the tower that needs the least XP goes first.
- **The player's XP is only spent by itself for goals the player set,** and never on Clamantha's credit.
- **Nothing is bought while the building view is open,** so a wrong click can be taken back.
- **A goal stays** through saving and going on, moving and towing. A knocked-out tower waits with it. When its tower gets merged it waits too, and comes back if the two are split again.
- **A goal ends** when it's reached, or when the other path goes past tier 2 and closes the way.
- **A free upgrade waits for the player** and isn't used for a goal. Only the last upgrade a tower can get takes Clamantha's, because nobody could use it afterwards.
- **The "Build" sign on the screen** says how many towers have saved enough. Towers with a goal don't count, because nobody has to stop for them.

## Trying it

F1, page **Round**: the price of each tier, whether goals may spend your XP, how much they always leave you, 100 XP of savings for every tower, and a goal for all towers at once.

## Tests

- `python3 harness/harness.py risk` has `tower_savings_and_goals`, `goal_buttons` and `tow_truck_hook_and_move`.
- `python3 harness/harness.py saves` has `continue_tower_savings`, with an old round whose free upgrade still waits.
- `python3 harness/harness.py run harness/scenarios/tower-prices.txt` plays the whole rounds below.
- Where else it counts: the random player sets goals now and then, and the robots let a tower save when it can pay alone within about a wave.

## Before and after

Still being counted.
