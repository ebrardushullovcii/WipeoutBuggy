# The five new bosses in the game

**Written by agents on 23 December 2026. Never compiled in Unreal, and nobody has played it.** What was checked is [at the end](#whats-checked). What the bosses do and why is in [new-bosses.md](../new-bosses.md).

## Put it in

1. Merge the pull request. The new files do nothing until step 2, so it can't break a build.
2. `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-bosses/hooks.patch`
3. Compile, press F1, turn to **Lord Thermidor** and press Enter on "Bring one in ahead of you". No model is needed: a giant surfer and simple shapes stand in.

The patch fits before or after the map tricks (pull request 175), the older bosses' moves (183) and the balance numbers (182).

**Merging all of them:** the pull requests add lines at the same spots of `data/enemies.csv`, `data/boss_moves.csv`, `Crowd.cpp` (one include), `docs/decisions.md` and `docs/how-to-run.md`. Keep the lines of both sides. In `enemies.csv`, take the five older bosses from 182. That one also raises the XP of a boss to 2.3 times, and it doesn't know these five yet, so raise theirs too:

| | KillXp | DropXp |
|---|---:|---:|
| LordThermidor, BigBrenda | 205 | 370 |
| ExcessBaggage | 230 | 415 |
| CuckooKlaus | 255 | 460 |
| PlanetGouda | 370 | 690 |

| File | What's in it |
|---|---|
| `FreshBosses.h`, `FreshBosses.cpp` | What all five share: entrance, damage steps, warnings on the ground, hits, packed towers, drawing |
| `FreshFights.cpp` | The five fights, one after the other |
| `FreshBossPages.cpp` | Five pages of the F1 menu. Every row of `data/boss_moves.csv` becomes a line by itself |
| `FreshBossCues.inl` | Which sound belongs to which event. The loops, steps and swings are in `FFreshBosses::Sound()` |
| `BossForces.h` | What a boss does to the car: grip, speed, a push |

**What the patch does:** the crowd owns one `FFreshBosses` and asks it in twelve places. For these five it skips `MoveBoss`, so the older bosses don't change at all. The car gets one more set of forces, which does nothing while no boss uses it.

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
| Excess Baggage | `Baggage_Case` (around a tower), `Baggage_Flying`, `Baggage_Sock`, `Baggage_Shell_Big`, `Baggage_Shell_Middle` (both are ramps), and `Granny` with her leash and the clip `Granny_Fetch`, who comes for it at the end |
| Cuckoo Klaus | `Klaus_Hand_Big`, `Klaus_Hand_Small` (they point up, and 0 is the middle of the face), `Klaus_Number_Seven`, `Klaus_Spring` |
| Planet Gouda | `Gouda_Ring_` and then `Cheese_A`, `Cheese_B`, `Cheese_C`, `DeckChair`, `ParkingMeter`, `Surfer`, `PedalBoat`, `Popcorn`, `Satellite`, `Goldfish`. Also `Gouda_Ring_Crumbs`, a straight 5 m strip that fills the circle between them |

**Lord Thermidor beaten:** in step 3 the hidden trolley waits 60 m behind him. Set the bounds of that mesh by hand, or he may switch to his simpler versions at the wrong distance.

**All five models were opened and compared with the code** on 23 December: every clip and loose piece that the code asks for is there, and sizes, reach and the frames of the hits fit. They're in pull requests 187, 188, 190, 192 and 195.

**Klaus's hands** show the real time to the next strike, so they can't be part of a baked movement. The code hangs them on his face, measured from the place of his hat. If they sit wrong, two lines on his F1 page move them.

## For the export

What the baking scripts have to know about these five. The numbers were read from the finished files.

- **Keep the clip names.** The code asks for `Roll`, `Tick`, `Bounce_Walk` and `Walk` by these names, so nothing goes into `NAMES`.
- **Loops:** `Roll`, `Slide_L`, `Slide_R`, `Belly_Loop`, `Bath_Loop`, `Stare_Loop`, `Tick`, `Stopped`, `Bounce_Walk`, `Inhale_Loop`, `Air`, `Float`, `Tiny_Loop`, `Belt`, `Timber_Loop`, `Mid_Roll`, `Mid_Stunned`, `Small_Run`, `Small_Hang`, `Small_Stunned`, `Souvenir`, `Wash`, `Mid_Souvenir`, `Mid_Wash`, and `Walk` and `Stunned` as before. `Cuckoo` is no loop, the code starts it again for each punch.
- **Looks:** four each, `#*0` to `#*3`. **The suitcase is different:** its plasters are called `EB_D1_S0_Big`, `EB_D1_S1_Middle` and `EB_D1_S2_Small`, and `#*1` would put all three on the middle one. Leave them out of looks 0 to 3, and add looks 4, 5 and 6: the same as 0, 1 and 2 with their own plasters. Without looks 4 to 6 the game simply shows no plasters.
- **Bones scale unevenly** in Gouda (`squash`, `belly`) and Klaus (`arm_1` to `arm_4`), and small parts hide by shrinking to almost 0. The bake keeps whole matrices, so that works as long as nothing drops the scale keys.

**Places,** at rest, in metres and Blender's axes. They're for `HATS` in `bake_reactions.py` and for `moves.json`. Klaus needs his hat place with **no nod**, because the hands of the clock hang on it. The suitcase's hat, foam and globe are those of the big one, and the middle one has its own in `Mid_Point_…`.

**In the middle suitcase's own clips** foam and globe need two more entries in `wears`: `MidFoam` with a place for every frame of `Mid_Wash`, and `MidGlobe` with one for every frame of `Mid_Souvenir`. Without them it simply wears nothing there. Hats follow the frame of the boss's own clip, so `hats` needs a place for every frame of every clip. The small suitcase gets a small hat from the code.

| | Hat: bone and place | Foam: bone and place | Globe: bone and place, size | From The Big Hunk |
|---|---|---|---|---:|
| LordThermidor | `head` 0, −0.25, 9.72 | `chest` 0, −1.30, 6.50 | `claw_L` 4.54, −0.96, 9.78, size 1.45. This is the middle of the glass ball | 7.5 m |
| BigBrenda | `comb` 0, −3.95, 12.05 | `head` 0, −4.00, 12.10 | `root` 0, −1.70, 0, size 0.8 | 7 m |
| ExcessBaggage | `big_lid` −2.90, 0.71, 12.72 | `big_lid` 0, 0.88, 12.61 | `big_arm3_L` 5.95, −1.70, 1.50 | 6.5 m |
| CuckooKlaus | `case` 0, 0.07, 15.15 | `roof` 0, −1.60, 13.60 | `cuckoo` 0, −1.77, 12.12 | 6 m |
| PlanetGouda | `crown` 0, −0.60, 14.00 | `crown` 0, 0, 14.00 | `jaw` 0, −6.00, 5.75, size 0.55 | 8.5 m |

**Loose pieces:** everything in the table above from `thermidor-props`, `brenda-props`, `brenda-judge`, `baggage-props`, `klaus-props` and `gouda-props`, baked into `Content/Data/boss_props.json` and not into `props.json`. Only two have bones: `Brenda_Judge` hangs on `BJ_Rig` and `Granny` with `Granny_Leash` on `Granny_Rig`. In the files the pieces lie side by side, and each one's origin is where the code expects it.

## What's checked

- **The stand-in compiler** finds no mistakes in the new files, for Windows and for the editor too. It's a copy of Unreal's names written by hand, so the real one may still complain.
- **25 test fights** against simple stand-ins for the car, towers and surfers, with checks for bad numbers and broken memory. All moves start and end, and nobody gets stuck. They found four mistakes, all fixed: water cannons could hold Thermidor in place forever, his waiters could heal him faster than you hurt him, he twitched when a wall stopped him, and nobody could drive between Klaus's legs.
- **The tables** fit together: `node sim/check-data.mjs`.

**What only the real game can show:** whether the fights are fun, how hard they are, how the ramp of the empty suitcase drives, and what all of it costs per picture. Test the car's forces first (butter, wind, Gouda's breath), because they push the real physics.
