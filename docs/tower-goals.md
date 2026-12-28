# What tower upgrades cost, and towers that upgrade themselves

*28 December 2026. Each tower can work toward a goal on each path. Automatic purchases use only the tower’s own XP unless the player switches on top-ups. The switch applies to every tower and carries over to later rounds.*

## Prices

Every tower has the same prices, on both paths. They're `XpCost` in `data/tower_upgrades.csv`.

| Tier | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| XP | 30 | 50 | 100 | 240 | 430 | 750 |
| Before 27 December | 30 | 50 | 90 | 200 | 350 | 600 |

## Savings

- **A tower saves what it earns by fighting,** for any of its upgrades. The bar on its tag shows how far that gets it towards the next step.
- **For manual buys,** savings pay first and the player's XP pays the rest. What's left over stays with the tower, so paying never costs anything extra.
- **Before,** a full bar was one free upgrade of any size, and paying emptied the bar. The table `tower_bars` is gone.
- **Free upgrades** only come from the King of the Sandcastle's crown and from Clamantha's Dividend Day. They're still good for any open tier and leave the savings alone.
- **Old saved rounds** lose nothing: a waiting free upgrade is still one of any size, and the bar becomes savings.
- **In endless,** savings count for all twelve upgrades. Selling a tower only pays back what the player paid, not its savings.

## Two goals

- **Right-click a tier** on either path, or focus it and use G or pad X. Repeat to clear that path. Each path gets its own goal. The two rows on the card mark goals with gold stars.
- **Pick the main path** by setting a goal above tier 2. A conflicting goal on the other side drops to 2, or clears if it is already there. A notice tells you which goal changed. Once a tower actually owns tier 3, the opposite path stops at 2. Endless normally allows 6 and 6.
- **Cheaper next step first.** One tower has one savings balance. With two goals the tower prefers its cheaper next step, then the lower tier, then the top row. Across the map the tower needing the least player XP buys first, one step per half second. Purchases wait while building. Clearing or finishing one path leaves the other in place.
- **Choose who pays.** The switch on either panel, P or pad L3 changes all goals. The same choice is under Comfort in Settings and Round in F1. Tower XP only is the default, including when loading an older round. Also your XP lets towers pay the difference from your wallet while you drive. They never borrow on Clamantha’s credit and respect the reserve set in F1. Manual purchases still show what you will pay.
- **Keep both goals** across saves, moves and towing. A knocked-out tower waits and a merged pair keeps each half’s goals until it splits. Older saves with one goal still load. A free upgrade waits for the player. The last possible step can take Clamantha’s dividend, while a crown remains available to other towers.

## Undo during a visit

Use Z, View + X or the Undo button under the wallet. Each press takes back one placement, purchase, repair, merge or sale in reverse order. Undo uses the wallet and tower balance at the time of the action. It restores a shared crown to its original recipients, returns a bank deposit to the bank and brings both members of a sold pair back together. A sale at a loss can be undone for its original price. History ends when driving resumes.

## Group goals

Choose **Group goals** or right-click the tray card to select a type. Hold Shift to see the whole map, then click individual towers or use arrows and Enter. On a controller, hold View and use the stick and A. Release to see the group card. A mixed group lists the path names and counts for each type. Pick a tier on one or both paths, then confirm or cancel. The purple outlines show eligible towers. The count excludes towers that cannot follow the order. Leaving a path blank preserves its compatible goals. Already reached tiers stay bought.

The preview includes retained goals, counts each tower’s savings just once, allows temporary coupons to expire and never transfers surplus savings from one tower to another. With tower XP only it shows **0 of your XP**. Changing the wallet switch changes the policy for all goals immediately, independently of confirming an order.

## Selling in a normal round

Choose **Sell**, Delete or pad R3. The offer shows the amount you get back. Confirm separately or use Esc or pad B to keep the tower. A confirmed sale frees the spot and tower slot immediately. It cannot be undone. The command is for a single tower or a merged pair, never a group. Put a towed tower down first. Damage and knockouts do not change the price.

The normal refund is 30% of the XP the player actually paid, rounded once. A 50 XP cannon and a 30 XP upgrade with 17 saved cost the player 63 XP. Selling returns 19 XP. Coupons, free upgrades and tower savings never turn into a refund. A merge includes both towers and its fee. The pair goes together. Clamantha returns the separate contents of her vault as usual. XP goes back into the same wallet, including any outstanding debt. Endless retains its separate full-refund swap screen.

The sold tower loses its goals, unused dividend and remaining savings. A shared crown stays with the other recipients or returns through the usual gift queue. The round log records a sale and the amount paid and refunded. Saves remember actual spending and keep the previous price adjustment for older files.

## Trying it

F1 → Build view adjusts the normal sale percentage, figure height and the size of close neighbours. F1 → Round sets upgrade prices, the wallet switch, a reserve, extra savings and test goals.

## Build view illustrations

The build camera uses the same whole figures as the upgrade cards. Point at a buy button or a tier to preview the model, description, current ratings and gold gains without opening All tiers. The artwork on the map stays at the owned tier and its feet stay on the ground. After changing the pictures in `art/screens/unreal/towers`, run `python Game/Tools/figure_bounds.py` with Pillow. It measures the visible part of each picture and traces its outline into `BuildFigureBounds.inl`. This keeps the figures the same size despite transparent margins, without reading pixels back from the GPU.

## Medium with manual spending, 28 December

Use `player: goal builder` in a harness scenario for a mixed driver at skill 0.6. The robot chooses a mix of towers, assigns goals to its own purchases and spends the wallet on new towers and affordable upgrades between waves. It saves for an offered merge. In the actual game the player chooses goals explicitly for each tower or group.

The two runs used the same 32 seeds, 1 through 32, on Coast with the version 13 balance tables, Medium and an empty garage. The version 13 comparison uses one goal and wallet top-ups. The new default uses two goals paid from tower savings. Both use the same manual shopping routine.

| Scenario in harness/scenarios | Wins | Towers at finish | Upgrades per tower | Average player XP left |
|---|---:|---:|---:|---:|
| goal-version-13.txt | 12/32 (38%) | 28 | 6.8 | 155 |
| goal-breaks.txt | 17/32 (53%) | 29 | 6.3 | 1,567 |

The new default won five more rounds. With 32 trials each, the estimates remain uncertain. The interval for the new win rate is 36–69%. This is a comparison of goal settings within the same build, before tuning the rest of 13.1.

## A small Medium comparison, 28 December

Eight matching Coast seeds per setting, Medium, empty garage and the mixed driver at skill 0.6. Run `python3 harness/harness.py run harness/scenarios/goal-wallet.txt` to repeat it. This player gives new towers goals and leaves paid upgrades to them. It still builds, collects, repairs and accepts free upgrades. There are no sales in this comparison.

| Goal plan | Wins | Towers at finish | Upgrades per tower | Player XP left |
|---|---:|---:|---:|---:|
| One goal, player XP allowed | 2/8 | 28 | 6.4 | 170 |
| Two goals, player XP allowed | 7/8 | 30 | 6.8 | 218 |
| Two goals, tower XP only | 2/8 | 23 | 2.2 | 13,110 |

The default and the former plan won equally often in this small sample. The savings-only player left much more XP unused and finished with fewer upgrades. A person spending the difference manually may do better. The two-goal plan with top-ups won more often. Eight seeds cannot establish a stable win rate. No difficulty values changed.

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
