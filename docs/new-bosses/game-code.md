# The five new bosses in the game

**Written by agents on 23 December 2026. Never compiled in Unreal, and nobody has played it.** What was checked is [at the end](#whats-checked). What the bosses do and why is in [new-bosses.md](../new-bosses.md).

## Put it in

1. Merge the pull request. The new files do nothing until step 2, so it can't break a build.
2. `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-bosses/hooks.patch`
3. Compile, press F1, turn to **Lord Thermidor** and press Enter on "Bring one in ahead of you". No model is needed: a giant surfer and simple shapes stand in.

The patch fits before or after the map tricks (pull request 175), the older bosses' moves (183) and the balance numbers (182).

| File | What's in it |
|---|---|
| `FreshBosses.h`, `FreshBosses.cpp` | What all five share: entrance, damage steps, warnings on the ground, hits, packed towers, drawing |
| `FreshFights.cpp` | The five fights, one after the other |
| `FreshBossPages.cpp` | Five pages of the F1 menu. Every row of `data/boss_moves.csv` becomes a line by itself |
| `FreshBossCues.inl` | Their sounds. Until they have their own, sounds of others stand in at another pitch |
| `BossForces.h` | What a boss does to the car: grip, speed, a push |

**What the patch does:** the crowd owns one `FFreshBosses` and asks it in ten places. For these five it skips `MoveBoss`, so the older bosses don't change at all. The car gets one more set of forces, which does nothing while no boss uses it.

## Which boss comes where

Put these into the new maps' rows of `data/maps.csv`:

| Map | MidBoss | EndBoss |
|---|---|---|
| Ship | KiteCaptain | LordThermidor |
| Corn | SurfVan | BigBrenda |
| Airport | BoardGiant | ExcessBaggage |
| Ski | SharkRider | CuckooKlaus |
| Moon | SurferKing | PlanetGouda |

## What the maps add

These come by themselves once the map tricks are in. Without them, the bosses fight the same way on any map.

| Boss | Map | What happens |
|---|---|---|
| Lord Thermidor | Ship | Rolls about 14 m to the low side in a few long pushes when the deck leans 6 degrees |
| Big Brenda | Corn | Drive one full circle around her, and a UFO lifts her up and drops her. Once per wave |
| Excess Baggage | Airport | Stands still on a belt and lets itself be carried. The middle one gets off a belt that runs back, the small one runs against it |
| Cuckoo Klaus | Ski | An avalanche stops his clock for 8 seconds |
| Planet Gouda | Moon | Floats when gravity stops, and takes one and a half times the damage. King Kelvin flies around her |

**Not in yet:** Brenda's flapping doesn't flatten the corn, because the corn has no way to be told so yet.

## The models

**Bodies** go through the crowd like every other boss, with the names `LordThermidor`, `BigBrenda`, `ExcessBaggage`, `CuckooKlaus` and `PlanetGouda` and the clip names of the briefs. Looks are 0 to 3, as in the briefs. For the suitcase they are big, middle, small and beaten.

**Loose pieces** go into `Content/Data/boss_props.json`, baked with `bake_props.py` like the weapons' pieces. A piece that's missing is drawn as a simple shape.

| Boss | Pieces |
|---|---|
| Lord Thermidor | `Thermidor_Butter` (10 m wide), `Thermidor_Band` (the rubber band of a claw), `Thermidor_Tray`, `Thermidor_BowTie`. The last two sit on normal surfers |
| Big Brenda | `Brenda_Egg`, `Brenda_Egg_Cracked` (their middle at 0), `Brenda_Shell`, `Brenda_Omelette`, `Brenda_Feather`, and `Brenda_Judge` with his clip `Judge`, who takes her rosette while she loses |
| Excess Baggage | `Baggage_Case` (around a tower), `Baggage_Flying`, `Baggage_Sock`, `Baggage_Shell_Big`, `Baggage_Shell_Middle` |
| Cuckoo Klaus | `Klaus_Hand_Big`, `Klaus_Hand_Small` (they point up, and 0 is the middle of the face), `Klaus_Number_Seven`, `Klaus_Spring` |
| Planet Gouda | `Gouda_Ring_` and then `Cheese_A`, `Cheese_B`, `Cheese_C`, `DeckChair`, `ParkingMeter`, `Surfer`, `PedalBoat`, `Popcorn`, `Satellite`, `Goldfish`. Also `Gouda_Ring_Crumbs`, a straight 5 m strip that fills the circle between them |

**Lord Thermidor beaten:** in step 3 the hidden trolley waits 60 m behind him. Set the bounds of that mesh by hand, or he may switch to his simpler versions at the wrong distance.

**Klaus's hands** show the real time to the next strike, so they can't be part of a baked movement. The code hangs them on his face, measured from the place of his hat. If they sit wrong, two lines on his F1 page move them.

## What's checked

- **The stand-in compiler** finds no mistakes in the new files, for Windows and for the editor too. It's a copy of Unreal's names written by hand, so the real one may still complain.
- **25 test fights** against simple stand-ins for the car, towers and surfers, with checks for bad numbers and broken memory. All moves start and end, and nobody gets stuck. They found four mistakes, all fixed: water cannons could hold Thermidor in place forever, his waiters could heal him faster than you hurt him, he twitched when a wall stopped him, and nobody could drive between Klaus's legs.
- **The tables** fit together: `node sim/check-data.mjs`.

**What only the real game can show:** whether the fights are fun, how hard they are, how the ramp of the empty suitcase drives, and what all of it costs per picture. Test the car's forces first (butter, wind, Gouda's breath), because they push the real physics.
