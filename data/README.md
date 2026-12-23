# Game data

Every gameplay number lives here as a CSV. [docs/balance.md](../docs/balance.md) explains the choices in plain words.

## Loading in Unreal

1. Make a row struct (`FTableRowBase`) per file with fields named like the columns. The first column, `Name`, is the row name and needs no field.
2. Import the CSV as a Data Table and pick that struct.
3. After changing a CSV, reimport it.

Whole numbers and decimals can all be `float`. `True`/`False` columns are `bool`, names are `FName`, and `DisplayName`, `What`, `Theme` and `NewAtThisLevel` are text for people. Lengths are meters and times are seconds, so multiply lengths and speeds by 100 for Unreal units. `None` means empty.

Run `node sim/load.mjs` after an edit. It reports misspelled names, missing tiers and broken rows.

## Files

| File | One row is |
|---|---|
| `rules` | A single number, like tank health or how long XP lies on the ground |
| `difficulties` | Easy, Medium or Hard. Multiplies enemy health, damage and count |
| `waves` | One type of enemy in one wave |
| `wave_scaling` | One wave: open roads, enemy health and damage, chests on the map |
| `enemies`, `boss_moves` | One enemy, and one number of a boss's special move |
| `water_tank` | One look of the tank, used from that share of health down |
| `cars` | One car as you get it, before any upgrades |
| `towers`, `tower_upgrades` | One tower, and one of its 12 upgrades with price and text |
| `tower_stats` | One number of a tower or upgrade |
| `tower_bars` | How long a tower's own XP bar is after that many upgrades |
| `weapons`, `weapon_levels`, `super_weapons` | One weapon or super weapon, one of its levels, and one merge |
| `effects`, `loot` | One effect with its 3 levels, and one rarity |
| `drivers` | One driver |
| `garage_upgrades`, `garage_stats` | One garage level with price and text, and one number it changes |
| `garage_points` | One way to earn points |
| `race_types`, `race_rivals` | One kind of rival vehicle, and one of the seven rivals with their character |
| `race_items`, `race_points`, `race_rules` | One race item, one way to earn style points, and every other race number |
| `maps`, `map_roads`, `map_road_points`, `map_sites`, `map_loot_spots` | The coast, copied from the map project |

## How the numbers combine

**Enemy health** = `Health` × the wave's `HealthMultiplier` × the difficulty. Bosses use `BossHealth` instead of `EnemyHealth`. Damage works the same way.

**Waves.** `Count` arrives in groups of `GroupSize`, spread over `OverSeconds` from `StartSecond`. `Road` 0 shares the groups between all open roads. `Mode` is `Normal` or `Playtest`. `MidBoss` and `EndBoss` are looked up in `maps`. In playtest rows, `StartingWeaponLevel` levels the personal wave up by itself, because that version has no loot. 0 means leave it alone. A wave can have two rows of the same enemy, like the last rush in the 5-wave version.

**Endless.** After the last wave, repeat waves 13 and 14, with the last wave every fifth time. Multiply by the three `Endless…Growth` rules once per extra wave.

**Tower numbers.** Start with the tower's `Tier` 0 rows in `tower_stats`. Then apply the rows of every owned upgrade, path A first and then path B, each from tier 1 up. `Set` replaces the number, `Add` adds and `Multiply` multiplies. A number that isn't there is off.

**Tower XP.** When a tower damages an enemy it gets `TowerXp` × (damage ÷ the enemy's full health). If it slowed, pushed or froze that enemy in the last 3 seconds, it also gets `TowerAssistShare` of what others earn.

**Free upgrades.** When the bar is full, the tower holds one free upgrade and stops filling until you use it. The free upgrade can be any tier you're allowed to take next. Paying instead empties the bar.

**Player XP.** `KillXp` is added for every beaten enemy, whoever beat it. `DropXp` lies on the ground with chance `DropChance`.

**Weapon damage** = level damage × (1 + the sum of the damage effects). A critical hit then multiplies by `CritDamage`. `FireRate` divides the interval by (1 + bonus), and `Area` multiplies radius and reach by (1 + bonus). `FlyerDamage` is the share that hits flyers in the air. More on weapons [below](#weapons).

**Loot.** Roll a rarity for each of the 3 choices: `BaseChance` + `ChancePerLuck` × luck. `LevelsGiven` is how many levels it adds, up to the maximum. Things you already own are offered `OwnedOfferWeight` times as often as new ones. Once you own one weapon of a super weapon, the parts you don't have yet are offered `RecipeOfferWeight` times as often. Only offer weapons with `Kind` `Weapon` and `Ready` `True`, and only count super weapons that are `Ready`.

**Race rivals.** `TopSpeed`, `Accel` and `BoostSpeed` in `race_types` are shares of the player's car, and `Pace` in `race_rivals` multiplies them. So rivals get faster when the player upgrades. `Fight`, `Brave` and `Tricks` are chances from 0 to 1. `LevelPace` in `race_rules` makes all rivals faster or slower at once.

**Knocked-out towers.** Park next to one for `DriveRepairSeconds` to fix it for free, or pay `RepairCostShare` of its build price from the pause view.

**Tower squares.** Squares in `map_sites` with the same `Group` are neighbors that can merge. Group 0 is a single square.

**Lengths.** `LengthM` in `map_roads` is the length used everywhere. Change it to try a longer or shorter road.

## Cars and the garage

`cars` holds the **new** car. Every car has 4 parts with 10 levels, and each car is upgraded separately. For every level you own, `garage_stats` replaces the car's number with `Value`. A fully upgraded buggy drives exactly like the numbers in `BuggyTuning.h`, so load the car's numbers over the tuning when a round starts.

| Column | What to do in `BuggyTuning` |
|---|---|
| `TopSpeed`, `Acceleration` | Set `TopSpeed` and `EngineAccel` |
| `BoostSpeed`, `BoostAcceleration`, `BoostSeconds` | Set `BoostTopSpeed`, `BoostAccel` and `BoostSeconds` |
| `Damping` | Multiply `DampingIn`, `DampingOut` and `LandingAbsorb` |
| `TrickBoost` | Multiply `FlipReward`, `SpinReward` and `AirReward` |
| `DriftBoost` | Multiply `DriftBoostPerSecond` |
| `SoftGroundSlowdown` | For `Sand`, `Mud` and `Water`: `TopSpeed` and `Accel` become 1 − (1 − value) × this, but never less than 0.5 |
| `SoftGroundGrip` | For `Sand`, `Mud` and `Water`: multiply `Grip` |

**Two numbers must follow the car's top speed,** or a slower car steers and drifts differently:

- `SteerAngleFast` = 38 − 23 × `TopSpeed` ÷ 21. Then every car turns the wheels equally far at the same speed.
- `DriftHoldSpeed` = 16 × `TopSpeed` ÷ 21. Left at 16, a new buggy would be faster on sand by drifting than by driving.

The camera already follows, because it compares the speed with `BoostTopSpeed`. That helps a slow car feel fast.

Everything else stays the same for every level: steering response, grip on dirt and grass, brakes, flips, drift angle, gravity and springs.

The rest belongs to the round, not the driving: `Health`, `RamDamage`, `RamMinSpeed`, `PickupRadius`, and `RepairTime`, which multiplies `RepairSeconds`. `BoostRefillSeconds` is only used by the simulation: roughly how long an average player needs to fill the boost with tricks and drifts when `TrickBoost` and `DriftBoost` are 1. `UnlockCost` is the price of the car.

**Points.** Add up `garage_points` and multiply by the difficulty's `GaragePoints`. `RoundPlayed` counts once wave 1 is cleared, so even a quick loss buys a first level.

### What each level changes on the buggy

A new buggy, then the value after each level. **Bold** is what Ebrar drove.

| Part | Levels | Numbers in `BuggyTuning` | New | After each of those levels |
|---|---|---|---:|---|
| Engine | 1, 4, 10 | `TopSpeed` | 17.2 | 18.5, 19.8, **21** |
| | | `EngineAccel` | 10 | 11, 12, **13** |
| | | `SteerAngleFast` | 19.2 | 17.7, 16.3, **15** |
| | | `DriftHoldSpeed` | 13.1 | 14.1, 15.1, **16** |
| Engine | 2, 5, 8 | `BoostTopSpeed` | 20.8 | 22.8, 24.6, **26.4** |
| | | `BoostAccel` | 14 | 15.7, 17.4, **19** |
| Engine | 3, 6, 7, 9 | `BoostSeconds` | 2 | 2.3, 2.6, 2.9, **3.2** |
| Suspension | 1, 3, 5, 7, 9 | `DampingIn` | 0.224 | 0.24, 0.256, 0.269, 0.288, **0.32** |
| | | `DampingOut` | 0.182 | 0.195, 0.208, 0.218, 0.234, **0.26** |
| | | `LandingAbsorb` | 0.112 | 0.12, 0.128, 0.134, 0.144, **0.16** |
| Suspension | 2, 4, 6, 8, 10 | `FlipReward` | 0.091 | 0.099, 0.107, 0.114, 0.122, **0.13** |
| | | `SpinReward` | 0.07 | 0.076, 0.082, 0.088, 0.094, **0.1** |
| | | `AirReward` | 0.021 | 0.023, 0.025, 0.026, 0.028, **0.03** |
| Tires | 1, 4, 7, 10 | `Sand` TopSpeed / Accel / Grip | 0.675 / 0.6 / 0.638 | 0.727 / 0.664 / 0.669, 0.779 / 0.728 / 0.699, 0.825 / 0.784 / 0.73, **0.87 / 0.84 / 0.76** |
| | | `Mud` TopSpeed / Accel / Grip | 0.5 / 0.5 / 0.42 | 0.5 / 0.5 / 0.44, 0.558 / 0.592 / 0.46, 0.649 / 0.676 / 0.48, **0.74 / 0.76 / 0.5** |
| | | `Water` TopSpeed / Accel / Grip | 0.5 / 0.55 / 0.588 | 0.538 / 0.622 / 0.616, 0.626 / 0.694 / 0.644, 0.703 / 0.757 / 0.672, **0.78 / 0.82 / 0.7** |
| Tires | 2, 3, 5, 6, 8, 9 | `DriftBoostPerSecond` | 0.056 | 0.061, 0.066, 0.071, 0.077, 0.082, **0.087** |

Armor changes no driving numbers: `Health` 100 to 108, 116, 123 and 130 at levels 1, 4, 7 and 10, `RamDamage` 8 to 10, 12 and 14 at 2, 5 and 8, and repairs 5.5 to 5, 4.5 and 4 seconds at 3, 6 and 9.

**To try the new buggy without compiling,** put this under the section line in `Game/Config/DefaultBuggy.ini`, replacing the `Sand`, `Mud` and `Water` lines that are there:

```ini
TopSpeed=17.2
EngineAccel=10
SteerAngleFast=19.2
DriftHoldSpeed=13.1
BoostTopSpeed=20.8
BoostAccel=14
BoostSeconds=2
DampingIn=0.224
DampingOut=0.182
LandingAbsorb=0.112
FlipReward=0.091
SpinReward=0.07
AirReward=0.021
DriftBoostPerSecond=0.056
Sand=(Grip=0.638,Accel=0.6,TopSpeed=0.675,Drag=3.4,Rumble=0.5)
Mud=(Grip=0.42,Accel=0.5,TopSpeed=0.5,Drag=3.2,Rumble=1.1)
Water=(Grip=0.588,Accel=0.55,TopSpeed=0.5,Drag=4.2,Rumble=0.3)
```

`node sim/feel.mjs` shows what a player notices at each level, and `node sim/feel.mjs Motorcycle` or `MonsterTruck` does the same for the other cars.

## Weapons

**`Ready`** is `True` when a weapon has its model and may be offered. Right now that's the personal wave, shark pack, beach ball, coconut mortar, rubber duck army and boomerang surfboard. A super weapon is `Ready` when both its weapons are, so only Pinball can be reached today. To add a weapon, set its `Ready` to `True`, and do the same for its super weapon in both `weapons` and `super_weapons` once both parts are in. `node sim/load.mjs` complains if they don't match.

**"Leads to" on the loot screen.** Look up the offered weapon or effect in `Weapon1`, `Weapon2` and `EffectNeeded` of `super_weapons`. Only show rows that are `Ready`, or players will chase something they can't get.

**Merging.** Both weapons at level 5 plus the effect at `EffectLevelNeeded`. The super weapon takes one slot, has one level, and both old weapons are gone for the round.

**`Pattern`** says how a weapon works, so 41 weapons need only 10 pieces of code:

| Pattern | What happens every `Interval` seconds |
|---|---|
| `Ring` | Hits everyone within `Reach`, inside `ArcDegrees`. The arc points forward, except for the frost exhaust, which points back |
| `Pick` | Picks `Count` random surfers within `Reach`. Each hit also lands on everyone within `Radius`, or on that one only if it's 0 |
| `Bomb` | Drops `Count` hits of size `Radius` on the biggest crowds within `Reach` |
| `Ball` | `Count` balls that jump `Bounces` times and get `GrowPerHit` stronger with each |
| `Line` | Hits everyone in `Count` lines of length `Reach` and half-width `Radius`. `Bounces` 1 means it comes back and hits again |
| `Trail` | Leaves a patch of size `Radius` on the ground behind the car |
| `Storm` | Starts `Count` storms of size `Radius` that chase crowds at 6 m/s |
| `Blast` | Hits everyone within `Radius` of the car. `Count` above 1 also hits nearby crowds. Damage grows with air time: × seconds in the air ÷ 1.1 |
| `Link` | Hits everyone within `Radius` of the lines between the car and its `Count` nearest towers within `Reach`. `Bounces` 1 also links each tower to its closest neighbor |
| `Ghost` | `Count` ghosts drive where the car was, each `Seconds` behind the last, and hit everyone within `Radius` |

**`Trigger`** is `Always`, or the weapon only works while boosting (`Boost`), when landing (`Landing`) or after drifting in a circle (`Drift`).

**`Damage`** is per hit. For `Trail`, `Storm` and any `Bomb` with `Seconds` above 0 it's per second, and `Seconds` is how long the thing stays. `Slow` is a share of speed taken away for 2 seconds. `StopSeconds` is how long a surfer dances, floats, slips or is frozen, and `StunRestSeconds` applies afterward.

**Longer lasting** multiplies the number named in `LongerLastingStat` by (1 + bonus × `LongerLastingShare`). **More at once** adds to `Count`. Weapons without a count get `MoreAtOnceDamage` more damage per extra instead, and the personal wave also gets a 20% wider arc.

**Special cases.** The roof tower's damage is in its own rows, but it should act like the tower it copies, such as making surfers wet or slowing them. XP from surfers beaten by the seagull swarm or crab bombers goes straight to you.

## Tower number names

| Name | Meaning |
|---|---|
| `Interval`, `Range`, `SplashRadius`, `Shots` | Seconds between shots, reach, blast size, crowds hit per shot |
| `Push`, `WetSeconds`, `SlideSeconds` | Meters pushed back, how long they stay wet, how long they lie down |
| `WaveLength` | The blast becomes a wave that hits this many meters of road |
| `RoadFloodEvery`, `…Damage`, `…Push` | The flood over the whole road |
| `LineLength`, `LineWidth` | The jet hits everyone in this line |
| `BurnShare`, `BurnSeconds` | Extra damage per second as a share of the hit |
| `TargetStrongest`, `StrongestDamage` | Aims at the healthiest enemy, which takes this many times the damage |
| `BeamRampPerSecond`, `BeamMostRamp` | How fast the beam grows, and its limit. Its damage per second is `Damage` ÷ `Interval` |
| `Slow`, `SlowSeconds`, `FreezeSeconds`, `IceRoadSlow` | Shares of speed taken away, and times |
| `SnowmanEvery`, `SnowmanHolds`, `SnowmanSeconds` | How often snowmen appear, how many surfers they stop, and for how long |
| `StormDps`, `BeamDps`, `TornadoDps` | Damage per second |
| `IceAgeEvery`, `IceAgeSeconds` | The whole-map freeze. Bosses resist it |
| `FrozenDamageTaken`, `ShatterShare`, `ShatterRadius` | Frozen enemies take this many times the damage, and burst for this share of their health |
| `BossFreezeSeconds`, `BossFreezeEvery`, `BossSmashDamage` | The boss freeze, and the damage of driving into a frozen boss once |
| `ConeDegrees`, `GroundSeconds` | Width of the fan's wind, and how long a flyer stays down |
| `LiftSeconds`, `FallDamage` | Small surfers hang in the air, then drop |
| `TornadoEvery`, `…Count`, `…Seconds`, `…Radius`, `…Chases` | The tornadoes |
| `HurricaneEvery`, `HurricaneDamage` | Hits one whole road and throws the survivors back to the start |
| `HelpRadius`, `JumpBonus`, `BoostFill`, `BoostEvery` | How close your car must be, extra jump height, share of boost filled, and the wait |
| `PullRange`, `GroundedDamageTaken` | Pulls flyers down, and they take this many times the damage on the ground |
| `LaunchSpeed`, `LaunchEvery`, `LaunchBlastDamage`, `LaunchBlastRadius` | The wind tunnel and the landing blast |
| `AllyRadius`, `AllyRange`, `AllyFireRate` | Which towers are helped, and how much farther or faster they shoot. The best bonus counts, they don't add up |
| `FlySeconds`, `FlyEvery`, `FlyDamage` | Flying time, the wait, and extra weapon damage while flying |
| `Jumps`, `JumpRange`, `WetDamage` | Extra targets, distance between them, and damage against wet enemies. Each jump does 10% less |
| `ShockRadius`, `ShockShare`, `StunSeconds` | Wet enemies shock others for this share of the hit |
| `CloudCount`, `…Every`, `…Radius`, `…Damage`, `…Reach` | Storm clouds, one per road in reach |
| `BigBangEvery`, `BigBangDamage` | The strike on every surfer |
| `CarChargeSeconds`, `CarChargeFireRate`, `CarChargeEvery` | How long and how much faster your weapons fire after driving past |
| `BatteryPerSecond`, `BatteryRadius` | Damage saved up each second of a wave. It lets go when the last group has landed |
