#pragma once

#include "CoreMinimal.h"
#include "NameSpelling.h"

/** One line of a CSV file, read by column name. */
struct FDataRow
{
	const TMap<FName, int32>* Columns = nullptr;
	TArray<FString> Cells;

	const FString& Text(FName Column) const;
	/** Notes how the table spells it, so that FSpelled::Of() can show it that way. */
	FName Name(FName Column) const { return FSpelled::Note(Text(Column)); }
	float Num(FName Column) const { return FCString::Atof(*Text(Column)); }
	int32 Int(FName Column) const { return FMath::RoundToInt(Num(Column)); }
	bool Flag(FName Column) const { return Text(Column).Equals(TEXT("True"), ESearchCase::IgnoreCase); }
};

struct FDataTableFile
{
	TMap<FName, int32> Columns;
	TArray<FDataRow> Rows;
	TMap<FName, int32> ByName;

	const FDataRow* Find(FName Name) const { const int32* I = ByName.Find(Name); return I ? &Rows[*I] : nullptr; }
	const FDataRow& Get(FName Name) const;
};

struct FEnemyInfo
{
	FName Name;
	FString DisplayName;
	float Health = 20, Speed = 4, TankDamage = 4, TowerDamage = 2, CarDamage = 1.5f, AttackSeconds = 1.5f, AttackRange = 2;
	/** Big ones turn on a tower this close to them, in metres. */
	float TowerAggro = 0;
	/** Whether they may leave the road at all. Some strong ones need a fixed path, which is their weakness. */
	bool bRoams = false;
	float TowerAttackChance = 0, TurnsOnCarChance = 0, PushTaken = 1, SlowTaken = 1, RamSpeedLoss = 0.1f, RamHurtsCar = 0.4f;
	float KillXp = 1, DropChance = 0, DropXp = 0, TowerXp = 4;
	bool bFlies = false, bBoss = false, bHuntsCar = false;
	/** The build view gives it the crown. */
	bool bStrongSign = false;
	/** One of the plain ones who make up the crowd: a surfer, one with noodles or one in kitchen armor. */
	bool bCrowd = false;
	/** Who jumps out when this one is beaten, and how many. */
	FName BurstInto;
	int32 BurstCount = 0;
	/** Leaves a chest behind this often, and giant mode flattens it. */
	float ChestChance = 0;
	bool bCrushed = false;
};

struct FWaveGroup
{
	FName Enemy;
	int32 Count = 0, GroupSize = 1, Road = 0;
	float StartSecond = 0, OverSeconds = 0;
};

struct FWaveInfo
{
	int32 Number = 0, RoadsOpen = 1, StartingWeaponLevel = 0, Chests = 0;
	float HealthMultiplier = 1, DamageMultiplier = 1;
	/** Less than 1 in the first waves, which have many more but much weaker surfers. Counts for kills, for the chance that something drops and for the towers. */
	float XpMultiplier = 1;
	FString Theme;
	TArray<FWaveGroup> Groups;
	/** A last burst of the same enemies at the end of a wave, if it has one. */
	const FWaveGroup* Rush() const { return Groups.Num() > 1 && Groups.Last().Enemy == Groups[0].Enemy ? &Groups.Last() : nullptr; }
};

struct FUpgradeInfo
{
	FString DisplayName, What;
	int32 XpCost = 0;
};

struct FTowerInfo
{
	FName Name;
	FString DisplayName, What;
	int32 BuildXp = 60;
	float Health = 100;
	/** Has its model and its rules in the game. Rows without the Ready column count as ready. */
	bool bReady = true;
	FName Paths[2];
	FUpgradeInfo Upgrades[2][6];
};

struct FWeaponLevelInfo
{
	int32 Level = 1, Count = 1;
	float Damage = 8, Interval = 1.8f, Radius = 0, Reach = 12, Arc = 130, Push = 1, Seconds = 0, Slow = 0, StopSeconds = 0, Grow = 0;
	/** How big it looks, 1 is the full size from the pictures. Says nothing about how far it hits. */
	float Size = 1;
	int32 Bounces = 0;
	/** What this level adds, for the loot screen. */
	FString New;
};

struct FCarInfo
{
	FName Name = "Buggy";
	float Health = 100, RamDamage = 14, RamMinSpeed = 5, PickupRadius = 5, RepairTime = 1;
	/** Ramming, next to the buggy: how much speed each surfer costs, and how much it hurts the car. */
	float RamSlowdown = 1, RamDamageTaken = 1;
	FName StartingWeapon;
	/** Every number of cars.csv with the owned upgrades in place. */
	TMap<FName, float> Stats;

	/** Turns the driving numbers of today's buggy into this car's, as described in data/README.md, and adds what belongs to the kind of car. */
	void Drive(class UBuggyTuning& T) const;
};

struct FDifficultyInfo
{
	FString DisplayName;
	float EnemyHealth = 1, BossHealth = 1, EnemyDamage = 1, EnemyCount = 1, StartXp = 140, GaragePoints = 1;
	/** A harder end: from wave LateFromWave on, everyone's health times LateHealth, bosses too, on top of the wave's own number. 1 or wave 0: nothing changes. */
	float LateHealth = 1; int32 LateFromWave = 0;
	/** A rise early in the round: health times GrowHealth and what a surfer costs the tank and the car times GrowDamage, all of it from wave GrowFullWave on.
	    It grows in by equal steps from wave GrowFromWave, the first wave that has any of it. Every wave before that stays as it is. 1, or wave 0: nothing changes. */
	float GrowHealth = 1, GrowDamage = 1; int32 GrowFromWave = 0, GrowFullWave = 0;
	/** However many surround the car, a full one lasts at least this many seconds. Bosses are not held back. 0 is no limit. */
	float CarLasts = 0;
	/** What a star that a surfer leaves is worth, next to its number in enemies.csv. The little Dustins bring more of them in, and this holds a harder difficulty where it was. */
	float StarXp = 1;
	/** How much of the early rise wave Number has, from 0 to 1. With GrowFromWave 6 and GrowFullWave 10: 0.2, 0.4, 0.6, 0.8 and then 1. */
	static float GrowShare(int32 Number, int32 From, int32 Full) { return From <= 0 || Number < From ? 0.f : Number >= Full ? 1.f : float(Number - From + 1) / float(Full - From + 1); }
};

/** Everything in the CSV files of data, read when a round starts. Edit a CSV and restart the round: no import, no compile. */
class FGameData
{
public:
	static const FGameData& Get();
	/** Reads all files again. Returns false and keeps the old numbers if something is missing. */
	static bool Reload();
	/**
	 * The weapons, evolutions and merges only Road Trip has: data/trip_arms.csv and its sisters, in the same columns as the tables they add to.
	 * A trip switches them on before it reads the data and off when it ends. Rounds and races never see them.
	 */
	static inline bool bTripArms = false;
	/** One of those tables with Road Trip's own rows behind the usual ones, whether a trip is on or not. For the album, the garage and the challenges. Any other table is the usual one. */
	const FDataTableFile& TripTable(FName Name) const;
	static inline bool bSingleBolt = true;
	static FString Folder();

	float Rule(FName Name) const;
	const FEnemyInfo& Enemy(FName Name) const;
	const FTowerInfo* Tower(FName Name) const { return Towers.Find(Name); }
	/**
	 * A tower's numbers with these tiers owned: path A first, then path B, in tier order.
	 * An upgrade that sets a number gives way to an earlier one that took the same number further the same way,
	 * so a later upgrade never makes the tower worse than the other path or a lower tier had it.
	 */
	TMap<FName, float> TowerStats(FName Tower, int32 TierA, int32 TierB) const;
	const FWeaponLevelInfo& Weapon(FName Name, int32 Level) const;
	const FDataTableFile& Table(FName Name) const;
	static const TMap<FName, FName>& TripArms(); // which file adds to which table
	/** Every table, for checks that go over all of the data. */
	const TMap<FName, FDataTableFile>& Tables() const { return Files; }

	/** The bosses are the ones that belong to this map. */
	TArray<FWaveInfo> Waves(FName Mode, FName MapName = "Coast") const;
	/** After a win: this many waves past the last one, a little harder every time. */
	FWaveInfo EndlessWave(const TArray<FWaveInfo>& Usual, int32 Extra, FName MapName) const;

	TMap<FName, FEnemyInfo> Enemies;
	TMap<FName, FTowerInfo> Towers;
	TArray<FName> TowerOrder;
	TMap<FName, FDifficultyInfo> Difficulties;
	/** What a player reads for "Easy", "Medium" or "Hard". */
	FString LevelName(FName Difficulty) const { const FDifficultyInfo* D = Difficulties.Find(Difficulty); return D ? D->DisplayName : Difficulty.ToString(); }
	/** A car with this many levels of each part: Engine, Suspension, Tires, Armor. */
	FCarInfo Car(FName Name, const TMap<FName, int32>& Levels) const;
	/** Tank looks: state number and the share of health it starts at, healthiest first. */
	TArray<TPair<int32, float>> TankLooks;

private:
	bool Load(const FString& From);
	struct FTowerStatRows
	{
		TArray<int32> Base;
		TArray<int32> Path[2][6];
	};
	TMap<FName, FDataTableFile> Files, WithTrip;
	TMap<FName, float> Rules;
	TMap<FName, TArray<FWeaponLevelInfo>> WeaponLevels;
	TMap<FName, FTowerStatRows> TowerStatRows;
};
