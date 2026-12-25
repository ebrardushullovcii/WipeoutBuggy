# Scenes for the real game and the harness

Scenes both sides can play the same way, to see whether the harness counts the same damage as Unreal. The harness's numbers are below. **Nobody has played them in Unreal yet.** That is the PC's part, while the owner isn't playing.

They only use what a start file and the tables can carry into the real game: towers and weapons that are there from the start, the car's place, and one own wave. The car stands still (`-RoundTest=idle`), so no driving and no robot's choices come between the two sides.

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

Coast, Medium, wave 6. Sixty surfers walk down the first road. They have a hundred times their health and hurt neither tank nor car, and five latecomers keep the wave open, so every round lasts exactly 100 seconds and nothing ends it early. The weapons' car stands beside the tank, where the crowd gathers. Each tower stands on square 11, halfway down the road.

The ten weapons are the Buggy's own (Personal wave), the four other cars' own that fire while the car stands (Harpoon chain, Loud speakers, Rubber duck army, Beach ball), and one for each other way a weapon fires (Shark pack, Coconut mortar, Boomerang surfboard, Popcorn cannon, Squirt gun). Fire trail, Meteor landing, Tornado drift, Ghost cars, Lightning link, Saw wheels and Sunscreen slick do nothing from a standing car, so they can't be compared this way.

"Damage" is everything the car's side or the towers did. The next column is the part the weapon or tower did itself. The rest of a weapon's damage is "Bowling", surfers knocked into each other. Loud speakers, Decoy, Lifeguard post and Tank Topps take surfers out whole, which counts as all the health they had left.

| Scene | Damage, seeds 1 and 2 | Lowest and highest of six seeds | Of it by the weapon or tower itself | Beaten |
|---|---:|---:|---:|---:|
| Nothing | 0 | 0 to 0 | 0 | 0.0 |
| Weapon PersonalWave 3 | 15,603 | 15,246 to 15,750 | 15,603 | 0.0 |
| Weapon HarpoonChain 3 | 8,534 | 7,805 to 9,170 | 8,384 | 4.5 |
| Weapon LoudSpeakers 3 | 35,389 | 34,971 to 35,899 | 32,862 | 43.0 |
| Weapon RubberDuckArmy 3 | 24,201 | 24,183 to 27,144 | 23,228 | 23.5 |
| Weapon BeachBall 3 | 26,254 | 25,057 to 27,027 | 25,930 | 25.5 |
| Weapon SharkPack 3 | 17,077 | 16,083 to 19,781 | 16,904 | 19.5 |
| Weapon CoconutMortar 3 | 17,229 | 16,190 to 17,700 | 17,022 | 8.5 |
| Weapon BoomerangSurfboard 3 | 16,390 | 16,222 to 17,369 | 16,256 | 6.5 |
| Weapon PopcornCannon 3 | 10,196 | 9,511 to 11,953 | 10,196 | 11.0 |
| Weapon SquirtGun 3 | 3,751 | 3,570 to 4,528 | 3,750 | 3.5 |
| Tower WaterCannon 2/2 | 1,658 | 1,358 to 1,729 | 1,658 | 0.0 |
| Tower Freezer 2/2 | 828 | 706 to 871 | 828 | 0.0 |
| Tower GiantFan 2/2 | 751 | 660 to 802 | 751 | 0.0 |
| Tower LightningTower 2/2 | 1,584 | 1,351 to 1,636 | 1,584 | 0.0 |
| Tower Decoy 2/2 | 36,129 | 35,043 to 36,590 | 36,129 | 46.5 |
| Tower Whirlpool 2/2 | 9,793 | 6,498 to 10,881 | 9,793 | 0.0 |
| Tower RampTower 2/2 | 1,586 | 1,512 to 2,149 | 1,586 | 0.0 |
| Tower Lighthouse 2/2 | 1,620 | 1,608 to 1,726 | 1,620 | 0.0 |
| Tower LifeguardPost 2/2 | 11,499 | 11,454 to 11,586 | 11,499 | 18.0 |
| Tower UrchinNursery 2/2 | 2,568 | 2,465 to 2,972 | 2,568 | 0.0 |
| Tower HermitCrab 2/2 | 6,361 | 3,515 to 8,426 | 6,361 | 0.0 |
| Tower ShirtCannon 2/2 | 13,671 | 7,623 to 17,199 | 13,671 | 16.0 |
| Tower Signpost 2/2 | 742 | 718 to 1,571 | 742 | 0.0 |
| Tower Bank 2/2 | 508 | 479 to 668 | 508 | 0.0 |
| Tower WaterCannon 0/0 on square 9 | 355 | 338 to 451 | 355 | 0.0 |
| Tower MaxVolume 2/2 with that WaterCannon | 438 | 432 to 525 | 438 | 0.0 |

Max Volume never shoots. His scene shows the Water Cannon's damage with him beside it: 438, against 355 without him.

The names are the ones the comparison prints: ShirtCannon is Tank Topps, HermitCrab is Sublet, UrchinNursery is Auntie Ouch, Signpost is Norbert and Bank is Clamantha. **Where the six seeds lie far apart** (Tank Topps, Sublet, Whirlpool), two rounds can't tell the two sides apart. Play six there (`-n 6`) before you believe a difference.

## The two waves

Coast, Medium, wave 6, 90 seconds. Water Cannon 2/2 on square 11, Lightning Tower 2/2 on square 9 and Freezer 2/2 on square 10. The car stands at its usual start, out of everybody's way, without a weapon. Tank, towers and surfers hurt each other as in the game. Car Hunters run at the car as always, but their hits do nothing here, or they would wreck a car that stands still and end the round.

- **Boss wave:** the coast's Surf Van with forty surfers. He unloads his crew on the way, which is why about 100 are beaten.
- **Special enemies:** four of each of the eighteen, and twenty plain surfers.

**Boss wave**

| | Seeds 1 and 2 | Lowest and highest of six seeds |
|---|---:|---:|
| Beaten | 100 | 99 to 100 |
| Most at once | 56 | 56 to 57 |
| Towers' damage | 863 | 832 to 865 |
| by the WaterCannon | 400 | 380 to 517 |
| by the LightningTower | 134 | 120 to 139 |
| by the Freezer | 328 | 207 to 339 |
| Tank left, % | 100.0 | 100.0 to 100.0 |
| Tank lost | 0.0 | 0.0 to 0.0 |
| XP earned | 185.0 | 183.2 to 185.0 |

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
| to RubberSurfer | 3.5 | 2.3 to 11.7 |
| to SurferLeader | 4.7 | 4.7 to 9.4 |
| to Beachcomber | 1.6 | 0.0 to 10.9 |
| to ChainSurfer | 0.0 | 0.0 to 9.4 |
| XP earned | 111.9 | 96.2 to 114.7 |

## What the export learned for this

- **The car's place** goes into the start file when the scenario has a `place:` line. Before, the real car always began at its usual start.
- **`seconds:`** becomes `-RoundSeconds=`, so both sides stop at the same time.
- **`--together`** puts all variants that share their tables, robot and time into one start of the game. Each start file's name begins with its variant's number, and the comparison finds the rounds by that name.
- **Damage by weapon and by tower** is in the comparison.
- It warns about what doesn't reach the real game: crowds dropped in with `enemies:` and anything that happens in the middle of a round. Enemies have to come as a `wave` line.

## Not checked

- **Nothing ran in Unreal.** The start files and tables are made the way the earlier comparison of 23 December made them, but the car's place in a start file, 54 start files in one start of the game, and `-RoundSeconds=` together with `-RoundTest=idle` have never been tried there. If one of them doesn't work, the first scene shows it: "Nothing" must end after 100 seconds with nobody beaten.
- The comparison's new lines were tried with a made-up report built from the harness's own rounds, not with a real one.
- These scenes say whether damage is counted the same. They say nothing about driving, about the robot, or about how anything looks.
