# What tower upgrades cost, and towers that upgrade themselves

*27 December 2026. The owner decided that every upgrade has a fixed price, that higher ones cost more, and that a tower can work towards an upgrade by itself. How it works in detail is agents' choice, and the owner hasn't played it yet.*

## Prices

Every tower has the same prices, on both paths. They're `XpCost` in `data/tower_upgrades.csv`.

| Tier | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| XP | 30 | 50 | 100 | 240 | 430 | 750 |
| Before 27 December | 30 | 50 | 90 | 200 | 350 | 600 |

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

## A goal for several towers

Select a tower and choose **Select all**, or right-click its tray card. Pick one of the twelve numbered tiers. A purple outline and flag show which towers would get the goal. The sign shows how many would change an existing goal and how much of your XP they could spend. Confirm to set the goals or cancel to leave them all alone. A tower already going there keeps that goal.

Each tower covers its own steps from its savings. The preview allows for a temporary coupon going away and for the special last step of a tower with a free upgrade waiting. A crown remains available to the player. A knocked-out or towed tower waits, and a merged pair keeps its original goals. The order never borrows on Clamantha's credit.

## Trying it

F1, page **Round**: the price of each tier, whether goals may spend your XP, how much they always leave you, 100 XP of savings for every tower, and a goal for all towers at once.

## Build view illustrations

The build camera uses the same whole figures as the upgrade cards. After changing the pictures in `art/screens/unreal/towers`, run `python Game/Tools/figure_bounds.py` with Pillow. It measures the visible part of each picture and traces its outline into `BuildFigureBounds.inl`. This keeps the figures the same size despite transparent margins, without reading pixels back from the GPU.

## Tests

- `python3 harness/harness.py risk` has `tower_savings_and_goals`, `goal_buttons` and `tow_truck_hook_and_move`.
- `python3 harness/harness.py saves` has `continue_tower_savings`, with an old round whose free upgrade still waits.
- `python3 harness/harness.py run harness/scenarios/tower-prices.txt` plays the whole rounds below.
- Where else it counts: the random player sets goals now and then, and the robots let a tower save when it can pay alone within about a wave.

## Before and after

Towers should be about as strong as before, and the final balance comes later. Counted on 27 December with `harness/scenarios/tower-prices.txt`: 48 whole rounds for each line, the same seeds, on the coast only. "Before" is `next` at 10683e1c. The value of all upgrades that stand at the end is measured at the old prices for all three.

| | Upgrades before | New rules, old prices | New rules, new prices | Finished towers after wave 20, before and now | Last wave, before and now | Won, before and now |
|---|---:|---:|---:|---|---|---|
| Easy, mixed | 12,886 | 15,428 | 13,976 | 1.5 and 1.4 | 30.0 and 29.9 | 48 and 47 |
| Medium, mixed | 15,440 | 20,411 | 17,679 | 4.7 and 5.1 | 24.4 and 25.7 | 5 and 3 |
| Medium, mostly towers | 10,788 | 14,997 | 12,897 | 5.1 and 5.2 | 18.3 and 19.6 | 0 and 0 |
| Medium, expert | 17,358 | 22,997 | 18,937 | 4.7 and 5.0 | 25.8 and 26.3 | 6 and 4 |
| Hard, expert | 17,986 | 22,781 | 19,438 | 5.8 and 6.1 | 24.1 and 24.5 | 1 and 2 |

- **With the old prices towers got clearly stronger,** because paying no longer throws away what a tower has earned. So tiers 3 to 6 cost more, and the first two stayed.
- **With the new prices they're still a little ahead:** 8 % more upgrades on Easy, where every round goes to the end. On Medium and Hard 8 to 20 % more, partly because those rounds last up to 1.3 waves longer. The difference in wins, 9 instead of 12 of 192 on Medium and Hard, is too small to mean anything.
- **Dearer still was tried too:** 30, 60, 110, 260, 460 and 800 give the same value on Easy (12,954), but Hard ends 1.4 waves earlier and the first tiers cost more, which is the opposite of what the owner wants.
- **What isn't counted:** the other seven maps, endless, and a player who uses goals. The robots buy by themselves every few seconds, much like goals do.
