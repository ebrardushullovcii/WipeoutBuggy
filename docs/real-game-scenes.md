# Scenes for the real game and the harness

Scenes both sides can play the same way, to see whether the harness counts the same damage as Unreal. The harness's numbers are below.

**Played in the real game on 25 December 2026,** on the owner's PC with the editor built from `next` b8c251bb: 64 rounds without an error. **The harness matches the real game for weapons, towers, bosses, special enemies and tank damage in 50 of 53 comparisons. Tank Topps is the real exception:** he does 39 % more in the real game. The section "What the real game said" has the details.

They only use what a start file and the tables can carry into the real game: towers and weapons that are there from the start, the car's place, and one own wave. The car stands still (`-RoundTest=idle`), so no driving and no robot's choices come between the two sides.

**A car always has a weapon.** A start file with an empty list of weapons gets the car's own starting weapon at level 1 from the real game (`RoundSave.cpp`), and since 25 December the harness does the same when a scenario drops every weapon, with a note in the round. In the first "Nothing" round on the PC that Personal wave did 1,901 damage where the harness had 0. The harness now has 1,886 for it. **A scene that wants a standing car to do nothing gives it Fire Trail** (`weapon: FireTrail`), which only burns while the car boosts. Both scenes here do that. Older scenarios that drop the weapon to measure something else say `drop: PersonalWave, none instead` and stay as they were. They can't be played in the real game.

| File | What it plays | Starts of the game |
|---|---|---|
| `harness/scenarios/real-damage.txt` | Ten weapons at level 3 and all fifteen towers at 2/2, each by itself against the same crowd, 100 seconds | 1, with 54 rounds |
| `harness/scenarios/real-waves.txt` | A boss wave and a wave of all eighteen special enemies against three towers, 90 seconds | 2, with 2 rounds each |

## How to play them on the PC

```
python3 harness/harness.py real harness/scenarios/real-damage.txt --together
python3 harness/harness.py real harness/scenarios/real-waves.txt
```

Each writes the start files into `harness/runs/<name>/real/` and prints one Unreal line for each start of the game. Run those lines, then compare with the reports the game wrote:

```
python3 harness/harness.py real harness/scenarios/real-damage.txt --together --results harness-1.json
python3 harness/harness.py real harness/scenarios/real-waves.txt --results harness-1.json harness-2.json
```

The comparison prints both sides for every scene, and under them the damage of every weapon and every tower by itself. `-n 1` on all four lines plays one seed instead of two and halves the time.

**A later version can read a table that the start files' folder doesn't have, and then the game doesn't start.** That happened on 25 December with `path_lines.csv`. The export now writes `fits.json` into every start's folder and says which commit the files fit. On any version, `python3 harness/real.py <the real folder>` says what is missing and which tables changed since, and it needs no build. `--add` copies missing tables in from `data/`, which is right when they only hold words. If a table with numbers changed, make the files again.

**What counts as the same:** a number from Unreal that lies inside "lowest and highest of six seeds" below, or within a few percent of it. Both sides stop on the same second, but not on the same frame, and Unreal's physics rounds differently, so they never match shot by shot.

## The damage scenes

The harness's numbers in this guide are from `next` 2846e9c5 of 25 December. The real game played against the ones from 190ce912. Since then four towers moved a little with the game's code, all inside their six seeds: Sublet (was 6,361 on seeds 1 and 2), Decoy (36,129), Norbert (742) and the Giant Fan (751). Four weapons moved by 1 % or less.

Coast, Medium, wave 6. Sixty surfers walk down the first road. They have a hundred times their health and hurt neither tank nor car, and five latecomers keep the wave open, so every round lasts exactly 100 seconds and nothing ends it early. The weapons' car stands beside the tank, where the crowd gathers. Each tower stands on square 11, halfway down the road.

The ten weapons are the Buggy's own (Personal wave), the four other cars' own that fire while the car stands (Harpoon chain, Loud speakers, Rubber duck army, Beach ball), and one for each other way a weapon fires (Shark pack, Coconut mortar, Boomerang surfboard, Popcorn cannon, Squirt gun). Fire trail, Meteor landing, Tornado drift, Ghost cars, Lightning link, Saw wheels and Sunscreen slick do nothing from a standing car, so they can't be compared this way.

"Damage" is everything the car's side or the towers did. The next column is the part the weapon or tower did itself. The rest of a weapon's damage is "Bowling", surfers knocked into each other. Loud speakers, Decoy, Lifeguard post and Tank Topps take surfers out whole, which counts as all the health they had left.

| Scene | Damage, seeds 1 and 2 | Lowest and highest of six seeds | Of it by the weapon or tower itself | Beaten |
|---|---:|---:|---:|---:|
| Nothing | 0 | 0 to 0 | 0 | 0.0 |
| Weapon PersonalWave 3 | 15,603 | 15,246 to 15,750 | 15,603 | 0.0 |
| Weapon HarpoonChain 3 | 8,534 | 7,613 to 9,072 | 8,384 | 4.5 |
| Weapon LoudSpeakers 3 | 35,494 | 35,093 to 35,795 | 33,075 | 43.5 |
| Weapon RubberDuckArmy 3 | 24,573 | 23,808 to 27,513 | 23,643 | 21.5 |
| Weapon BeachBall 3 | 26,457 | 24,848 to 27,433 | 26,138 | 26.5 |
| Weapon SharkPack 3 | 17,077 | 16,083 to 19,781 | 16,904 | 19.5 |
| Weapon CoconutMortar 3 | 17,343 | 16,190 to 17,626 | 17,102 | 10.0 |
| Weapon BoomerangSurfboard 3 | 16,583 | 16,222 to 17,286 | 16,448 | 6.5 |
| Weapon PopcornCannon 3 | 10,196 | 9,511 to 11,953 | 10,196 | 11.0 |
| Weapon SquirtGun 3 | 3,751 | 3,570 to 4,528 | 3,750 | 3.5 |
| Tower WaterCannon 2/2 | 1,658 | 1,358 to 1,729 | 1,658 | 0.0 |
| Tower Freezer 2/2 | 828 | 706 to 871 | 828 | 0.0 |
| Tower GiantFan 2/2 | 750 | 660 to 789 | 750 | 0.0 |
| Tower LightningTower 2/2 | 1,584 | 1,351 to 1,636 | 1,584 | 0.0 |
| Tower Decoy 2/2 | 35,814 | 35,265 to 36,435 | 35,814 | 46.5 |
| Tower Whirlpool 2/2 | 9,793 | 6,498 to 10,881 | 9,793 | 0.0 |
| Tower RampTower 2/2 | 1,586 | 1,512 to 2,149 | 1,586 | 0.0 |
| Tower Lighthouse 2/2 | 1,620 | 1,608 to 1,726 | 1,620 | 0.0 |
| Tower LifeguardPost 2/2 | 11,499 | 11,454 to 11,586 | 11,499 | 18.0 |
| Tower UrchinNursery 2/2 | 2,568 | 2,465 to 2,972 | 2,568 | 0.0 |
| Tower HermitCrab 2/2 | 8,884 | 3,515 to 9,749 | 8,884 | 0.0 |
| Tower ShirtCannon 2/2 | 13,671 | 7,623 to 17,199 | 13,671 | 16.0 |
| Tower Signpost 2/2 | 718 | 669 to 1,571 | 718 | 0.0 |
| Tower Bank 2/2 | 508 | 479 to 668 | 508 | 0.0 |
| Tower WaterCannon 0/0 on square 9 | 355 | 338 to 451 | 355 | 0.0 |
| Tower MaxVolume 2/2 with that WaterCannon | 438 | 432 to 525 | 438 | 0.0 |

Max Volume never shoots. His scene shows the Water Cannon's damage with him beside it: 438, against 355 without him.

The names are the ones the comparison prints: ShirtCannon is Tank Topps, HermitCrab is Sublet, UrchinNursery is Auntie Ouch, Signpost is Norbert and Bank is Clamantha. **Where the six seeds lie far apart** (Tank Topps, Sublet, Whirlpool), two rounds can't tell the two sides apart. Play six there (`-n 6`) before you believe a difference.

## The two waves

Coast, Medium, wave 6, 90 seconds. Water Cannon 2/2 on square 11, Lightning Tower 2/2 on square 9 and Freezer 2/2 on square 10. The car stands at its usual start, out of everybody's way, with Fire Trail, which does nothing from a car that stands. Tank, towers and surfers hurt each other as in the game. Car Hunters run at the car as always, but their hits do nothing here, or they would wreck a car that stands still and end the round.

- **Boss wave:** the coast's Surf Van with forty surfers. He unloads his crew on the way, which is why about 100 are beaten.
- **Special enemies:** four of each of the eighteen, and twenty plain surfers.

**Boss wave**

| | Seeds 1 and 2 | Lowest and highest of six seeds |
|---|---:|---:|
| Beaten | 100 | 99 to 100 |
| Most at once | 56 | 56 to 57 |
| Towers' damage | 867 | 831 to 872 |
| by the WaterCannon | 412 | 380 to 517 |
| by the LightningTower | 134 | 123 to 136 |
| by the Freezer | 320 | 207 to 342 |
| Tank left, % | 100.0 | 100.0 to 100.0 |
| Tank lost | 0.0 | 0.0 to 0.0 |
| XP earned | 184.1 | 183.2 to 185.0 |

**Special enemies**

| | Seeds 1 and 2 | Lowest and highest of six seeds |
|---|---:|---:|
| Beaten | 38 | 34 to 38 |
| Most at once | 82 | 81 to 86 |
| Towers' damage | 1,422 | 1,227 to 1,444 |
| by the WaterCannon | 648 | 424 to 657 |
| by the LightningTower | 407 | 373 to 511 |
| by the Freezer | 367 | 292 to 407 |
| Tank left, % | 80.4 | 75.7 to 82.2 |
| Tank lost | 195.8 | 177.8 to 243.3 |
| to KiteSurfer | 113.9 | 113.8 to 114.7 |
| to TireRoller | 46.8 | 35.1 to 62.4 |
| to Hitchhiker | 17.5 | 11.7 to 23.4 |
| to BalloonSeller | 7.8 | 6.2 to 11.7 |
| to SurferLeader | 4.7 | 4.7 to 9.4 |
| to RubberSurfer | 3.5 | 2.3 to 11.7 |
| to Beachcomber | 1.6 | 0.0 to 10.9 |
| to ChainSurfer | 0.0 | 0.0 to 9.4 |
| XP earned | 111.9 | 96.2 to 114.7 |

## What the real game said

The PC's reports, its three tables and what it had to change in the start files are on the branch `real-scenes-results`, in `docs/real-game-scenes/pc-25-december/`. Compared against the harness's numbers of 190ce912:

| | Comparisons | Inside the harness's six seeds |
|---|---:|---:|
| Ten weapons and seventeen tower scenes, damage | 27 | 25 |
| Boss wave | 9 | 9 |
| Special enemies | 17 | 16 |
| **All** | **53** | **50** |

- **Harpoon chain:** 9,262 against a highest of 9,170, so 1 % over.
- **The Surfer leader's damage to the tank:** one hit in one round and none in the other. That is one event, not a difference.
- **"Nothing":** 0 on both sides, and ten surfers reach the car in the same half second (52.5 s here, 52.5 and 52.0 there). Behind six other towers it is the same. So surfers walk the road equally fast on both sides.
- **The same start file plays the same round in the real game,** to the last digit. A corrected harness can be compared seed by seed.

### Tank Topps

| Seed | 1 | 2 | 3 | 4 | 5 | 6 | Average | Beaten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Real game | 19,404 | 21,294 | 17,325 | 21,105 | 14,490 | 12,789 | 17,734 | 22.5 |
| Harness | 12,285 | 15,057 | 13,923 | 10,395 | 17,199 | 7,623 | 12,747 | 13.7 |

**It is not the shirts.** In the harness he shoots 14 to 17 a round, every one lands and none is refused. A shirt costs its wearer half his health when it ends, which is about 4,500 of the 12,747. The rest is the team hitting others, 606 damage for each surfer it beats. The real game's 22.5 beaten at that price give 4,500 + 22.5 x 606 = 18,100, and it has 17,734. So the real game has the same shirts and more hits.

**The hits hang on a knife's edge.** A team member runs at 6.0 m/s (`Runs` in `ToppsAct.cpp`), and a plain surfer walks at 6.0 m/s (`enemies.csv`). He follows his surfer a few metres behind and gains about 10 cm a second, so he only hits somebody who stops, at a tower or at the tank. Of the 230 seconds a round that the team is on its feet, it has somebody within arm's reach for 4 to 13. With only the surfers' speed changed, six seeds each:

| Surfers walk at | Damage | Beaten |
|---|---:|---:|
| 6.12 m/s | 10,888 | 10.5 |
| 6.00 m/s, as it is | 12,747 | 13.7 |
| 5.94 m/s | 13,178 | 14.5 |
| 5.88 m/s | 16,317 | 18.8 |
| 5.82 m/s | 17,934 | 21.7 |
| 5.70 m/s | 19,478 | 23.8 |
| 5.40 m/s | 30,712 | 42.5 |

Three percent between the two speeds is the whole difference between the two sides, and ten percent is two and a half times the damage. Surfers don't walk slower in the real game, so those three percent are somewhere in the chase itself, and nobody has found where yet.

**A round's report now says what his team did,** in the real game and here: `topps` with the shirts put on, the team's hits, how many it beat, the seconds a team member had his target within arm's reach and the seconds he was still after it, and the steps the ground refused. The comparison prints them side by side. The harness has, on seeds 1 to 6: 16, 15, 16, 15, 14 and 15 shirts, 46, 65, 56, 36, 81 and 18 hits, and 12.0, 13.4, 10.6, 3.4, 11.3 and 4.0 seconds within reach. The real game's numbers for the same six files will say which of them differs.

**Until then his numbers from the harness are too low by about a third,** and any count that leans on him should say so. A team member that runs clearly faster than whoever he is after would take the knife's edge away on both sides. That makes him stronger, so it is a decision about the game and not a repair.

## What the export learned for this

- **The car's place** goes into the start file when the scenario has a `place:` line. Before, the real car always began at its usual start.
- **`seconds:`** becomes `-RoundSeconds=`, so both sides stop at the same time.
- **`--together`** puts all variants that share their tables, robot and time into one start of the game. Each start file's name begins with its variant's number, and the comparison finds the rounds by that name.
- **Damage by weapon and by tower** is in the comparison.
- It warns about what doesn't reach the real game: crowds dropped in with `enemies:` and anything that happens in the middle of a round. Enemies have to come as a `wave` line.

## Not checked

- **The real game hasn't played the numbers of this guide,** only the ones of 190ce912. Five scenes moved since then, as said above.
- **The team's counts in a round's report have only run in the harness.** The real Unreal compiles them.
- Two seeds for each scene in the real game, six for Tank Topps. Where the six seeds of the harness lie far apart, two rounds can't tell the sides apart.
- These scenes say whether damage is counted the same. They say nothing about driving, about the robot, or about how anything looks.
