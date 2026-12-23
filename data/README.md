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
| `cars` | One car |
| `towers`, `tower_upgrades` | One tower, and one of its 12 upgrades with price and text |
| `tower_stats` | One number of a tower or upgrade |
| `tower_bars` | How long a tower's own XP bar is after that many upgrades |
| `weapons`, `weapon_levels`, `super_weapons` | One weapon, one of its levels, and one merge |
| `effects`, `loot` | One effect with its 3 levels, and one rarity |
| `drivers`, `garage_upgrades`, `garage_points` | One driver, one garage level, and one way to earn points |
| `maps`, `map_roads`, `map_road_points`, `map_sites`, `map_loot_spots` | The coast, copied from the map project |

## How the numbers combine

**Enemy health** = `Health` × the wave's `HealthMultiplier` × the difficulty. Bosses use `BossHealth` instead of `EnemyHealth`. Damage works the same way.

**Waves.** `Count` arrives in groups of `GroupSize`, spread over `OverSeconds` from `StartSecond`. `Road` 0 shares the groups between all open roads. `Mode` is `Normal` or `Playtest`. `MidBoss` and `EndBoss` are looked up in `maps`. In playtest rows, `StartingWeaponLevel` levels the personal wave up by itself, because that version has no loot. 0 means leave it alone.

**Endless.** After the last wave, repeat waves 13 and 14, with the last wave every fifth time. Multiply by the three `Endless…Growth` rules once per extra wave.

**Tower numbers.** Start with the tower's `Tier` 0 rows in `tower_stats`. Then apply the rows of every owned upgrade, path A first and then path B, each from tier 1 up. `Set` replaces the number, `Add` adds and `Multiply` multiplies. A number that isn't there is off.

**Tower XP.** When a tower damages an enemy it gets `TowerXp` × (damage ÷ the enemy's full health). If it slowed, pushed or froze that enemy in the last 3 seconds, it also gets `TowerAssistShare` of what others earn.

**Free upgrades.** When the bar is full, the tower holds one free upgrade and stops filling until you use it. The free upgrade can be any tier you're allowed to take next. Paying instead empties the bar.

**Player XP.** `KillXp` is added for every beaten enemy, whoever beat it. `DropXp` lies on the ground with chance `DropChance`.

**Weapon damage** = level damage × (1 + the sum of the damage effects). A critical hit then multiplies by `CritDamage`. `FireRate` divides the interval by (1 + bonus), and `Area` multiplies radius and reach by (1 + bonus). `FlyerDamage` is the share that hits flyers in the air.

**Loot.** Roll a rarity for each of the 3 choices: `BaseChance` + `ChancePerLuck` × luck. `LevelsGiven` is how many levels it adds, up to the maximum. Things you already own are offered `OwnedOfferWeight` times as often as new ones.

**Knocked-out towers.** Park next to one for `DriveRepairSeconds` to fix it for free, or pay `RepairCostShare` of its build price from the pause view.

**Tower squares.** Squares in `map_sites` with the same `Group` are neighbors that can merge. Group 0 is a single square.

**Lengths.** `LengthM` in `map_roads` is the length used everywhere. Change it to try a longer or shorter road.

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
