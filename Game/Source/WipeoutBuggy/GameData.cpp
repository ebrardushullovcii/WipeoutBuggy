#include "GameData.h"
#include "CarModels.h"
#include "CarStart.h"
#include "MergedTowers.h"
#include "BuggyTuning.h"
#include "Finds.h"
#include "HAL/FileManager.h"
#include "KeptNumbers.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

namespace
{
	TUniquePtr<FGameData> LoadedData;

	/** Splits one CSV line. Quotes may hold commas. */
	TArray<FString> Split(const FString& Line)
	{
		TArray<FString> Out;
		FString Cell;
		bool bQuoted = false;
		for (int32 i = 0; i < Line.Len(); ++i)
		{
			const TCHAR C = Line[i];
			if (C == '"')
			{
				if (bQuoted && i + 1 < Line.Len() && Line[i + 1] == '"') { Cell.AppendChar('"'); ++i; }
				else bQuoted = !bQuoted;
			}
			else if (C == ',' && !bQuoted) { Out.Add(MoveTemp(Cell)); Cell.Reset(); }
			else Cell.AppendChar(C);
		}
		Out.Add(MoveTemp(Cell));
		return Out;
	}
}

const FString& FDataRow::Text(FName Column) const
{
	static const FString Empty;
	const int32* I = Columns ? Columns->Find(Column) : nullptr;
	return I && Cells.IsValidIndex(*I) ? Cells[*I] : Empty;
}

const FDataRow& FDataTableFile::Get(FName Name) const
{
	static const FDataRow Empty;
	if (const FDataRow* R = Find(Name)) return *R;
	UE_LOG(LogTemp, Error, TEXT("Game data: no row named %s"), *Name.ToString());
	return Empty;
}

FString FGameData::Folder()
{
	FString Given;
	if (FParse::Value(FCommandLine::Get(), TEXT("DataDir="), Given)) return Given;
	// A packaged game brings its own copy, so nobody's work on the numbers can change a finished version. -DataDir= still reads another folder.
	// While developing, the repo's data folder counts, so an edited CSV works at once.
#if WITH_EDITOR
	FString Up = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir());
	for (int32 i = 0; i < 6; ++i)
	{
		if (FPaths::FileExists(Up / TEXT("data/waves.csv")) && FPaths::FileExists(Up / TEXT("data/rules.csv"))) return Up / TEXT("data");
		Up = FPaths::GetPath(Up.EndsWith(TEXT("/")) ? Up.LeftChop(1) : Up);
		if (Up.IsEmpty()) break;
	}
#endif
	return FPaths::ProjectContentDir() / TEXT("Data");
}

const FGameData& FGameData::Get()
{
	if (!LoadedData && !Reload()) { LoadedData = MakeUnique<FGameData>(); }
	return *LoadedData;
}

bool FGameData::Reload()
{
	TUniquePtr<FGameData> Fresh = MakeUnique<FGameData>();
	const FString From = Folder();
	if (!Fresh->Load(From)) { UE_LOG(LogTemp, Error, TEXT("Game data: could not read %s"), *From); return false; }
	LoadedData = MoveTemp(Fresh);
	FKeptNumbers::Changed();
	UE_LOG(LogTemp, Display, TEXT("Game data: read from %s"), *From);
	// A packaged game shows a name the way it was written first. This says which of the data's names that changes.
	FSpelled::Report();
	return true;
}

void FGameData::UseOldNumbers(bool bOld)
{
	bOldNumbers = bOld;
	if (!LoadedData) return; // the first Load() asks for itself
	FGameData Fresh;
	if (Fresh.Load(Folder())) { LoadedData->TakeOver(Fresh); FKeptNumbers::Changed(); }
}

void FGameData::PutBack(const FString& From)
{
	TArray<FString> Lines;
	if (!FFileHelper::LoadFileToStringArray(Lines, *(From / TEXT("balance_before.csv"))) || Lines.Num() < 2) return;
	const TArray<FString> Head = Split(Lines[0]);
	const int32 InTable = Head.Find(TEXT("Table")), InRow = Head.Find(TEXT("Row")), InColumn = Head.Find(TEXT("Column")), Was = Head.Find(TEXT("Before"));
	if (InTable == INDEX_NONE || InRow == INDEX_NONE || InColumn == INDEX_NONE || Was == INDEX_NONE) return;
	for (int32 i = 1; i < Lines.Num(); ++i)
	{
		const TArray<FString> Cells = Split(Lines[i]);
		if (Cells.Num() < Head.Num()) continue;
		FDataTableFile* T = Files.Find(FName(*Cells[InTable]));
		const int32* Row = T ? T->ByName.Find(FName(*Cells[InRow])) : nullptr;
		const int32* Column = T ? T->Columns.Find(FName(*Cells[InColumn])) : nullptr;
		if (Row && Column && T->Rows[*Row].Cells.IsValidIndex(*Column)) T->Rows[*Row].Cells[*Column] = Cells[Was];
	}
}

void FGameData::TakeOver(const FGameData& Fresh)
{
	Rules = Fresh.Rules; // F1 also needs the cached rules to follow the selected balance table.
	for (TPair<FName, FDataTableFile>& F : Files)
		if (const FDataTableFile* N = Fresh.Files.Find(F.Key); N && N->Rows.Num() == F.Value.Rows.Num())
			for (int32 i = 0; i < N->Rows.Num(); ++i) F.Value.Rows[i].Cells = N->Rows[i].Cells;
	for (TPair<FName, FEnemyInfo>& E : Enemies) if (const FEnemyInfo* N = Fresh.Enemies.Find(E.Key)) E.Value = *N;
	for (TPair<FName, FTowerInfo>& T : Towers) if (const FTowerInfo* N = Fresh.Towers.Find(T.Key)) T.Value = *N;
	for (TPair<FName, FDifficultyInfo>& D : Difficulties) if (const FDifficultyInfo* N = Fresh.Difficulties.Find(D.Key)) D.Value = *N;
	for (TPair<FName, TArray<FWeaponLevelInfo>>& W : WeaponLevels)
		if (const TArray<FWeaponLevelInfo>* N = Fresh.WeaponLevels.Find(W.Key); N && N->Num() == W.Value.Num())
			for (int32 i = 0; i < N->Num(); ++i) W.Value[i] = (*N)[i];
	TowerStatRows = Fresh.TowerStatRows;
}

bool FGameData::Load(const FString& From)
{
	for (const TCHAR* Name : { TEXT("rules"), TEXT("endless"), TEXT("reactions"), TEXT("leaves"), TEXT("difficulties"), TEXT("waves"), TEXT("wave_scaling"), TEXT("enemies"), TEXT("water_tank"), TEXT("cars"),
		TEXT("towers"), TEXT("tower_upgrades"), TEXT("tower_stats"), TEXT("tower_flyers"), TEXT("card_signs"), TEXT("path_lines"), TEXT("handbags"), TEXT("weapons"), TEXT("weapon_levels"), TEXT("effects"), TEXT("super_weapons"), TEXT("weapon_evolutions"), TEXT("weapon_evolution_stats"), TEXT("loot"), TEXT("map_loot_spots"), TEXT("maps"), TEXT("map_roads"),
		TEXT("map_road_points"), TEXT("map_sites"), TEXT("square_kinds"), TEXT("garage_points"), TEXT("garage_stats"), TEXT("garage_upgrades"), TEXT("drivers"), TEXT("unlocks"), TEXT("endless_waves"), TEXT("car_extras"), TEXT("items"), TEXT("item_steps"), TEXT("merged_towers"), TEXT("merged_looks"), TEXT("boss_tips"), TEXT("boss_moves"), TEXT("enemy_moves"),
		TEXT("finds"), TEXT("wheel_fields"), TEXT("find_spots"), TEXT("race_moved"), TEXT("duck_places"), TEXT("secret_towers"), TEXT("secret_cars"), TEXT("surprises"), TEXT("tank_hats"), TEXT("storm_lanes"), TEXT("regatta_river"), TEXT("enemy_tips") })
	{
		TArray<FString> Lines;
		if (!FFileHelper::LoadFileToStringArray(Lines, *(From / Name + TEXT(".csv"))) || Lines.Num() < 2)
		{
			if (FString(Name) == TEXT("enemy_moves")) continue; // without it, the enemies with a job of their own are ordinary surfers
			if (FString(Name) == TEXT("storm_lanes") || FString(Name) == TEXT("regatta_river")) continue; // without it, the water comes and goes without its show
			UE_LOG(LogTemp, Error, TEXT("Game data: %s.csv is missing or empty"), Name);
			return false;
		}
		FDataTableFile& T = Files.Add(Name);
		const TArray<FString> Head = Split(Lines[0]);
		for (int32 i = 0; i < Head.Num(); ++i) T.Columns.Add(FName(*Head[i].TrimStartAndEnd()), i);
		for (int32 i = 1; i < Lines.Num(); ++i)
		{
			if (Lines[i].TrimStartAndEnd().IsEmpty()) continue;
			FDataRow& R = T.Rows.AddDefaulted_GetRef();
			R.Cells = Split(Lines[i]);
			T.ByName.Add(FSpelled::Note(R.Cells[0]), T.Rows.Num() - 1);
		}
	}
	// Rows point at their file's columns, which have settled now.
	for (TPair<FName, FDataTableFile>& F : Files) for (FDataRow& R : F.Value.Rows) R.Columns = &F.Value.Columns;
	if (bOldNumbers) PutBack(From);

	Rules.Reset(); // read once, because the crowd asks for them hundreds of times a frame
	if (const FDataTableFile* T = Files.Find("rules")) for (const FDataRow& R : T->Rows) Rules.Add(FName(*R.Cells[0]), R.Num("Value"));
	for (const FDataRow& R : Files["enemies"].Rows)
	{
		FEnemyInfo E;
		E.Name = FName(*R.Cells[0]); E.DisplayName = R.Text("DisplayName");
		E.Health = R.Num("Health"); E.Speed = R.Num("Speed"); E.TankDamage = R.Num("TankDamage"); E.TowerDamage = R.Num("TowerDamage"); E.CarDamage = R.Num("CarDamage");
		E.AttackSeconds = R.Num("AttackSeconds"); E.AttackRange = R.Num("AttackRange"); E.TowerAttackChance = R.Num("TowerAttackChance"); E.TurnsOnCarChance = R.Num("TurnsOnCarChance");
		E.PushTaken = R.Num("PushTaken"); E.SlowTaken = R.Num("SlowTaken"); E.RamSpeedLoss = R.Num("RamSpeedLoss"); E.RamHurtsCar = R.Num("RamHurtsCar");
		E.KillXp = R.Num("KillXp"); E.DropChance = R.Num("DropChance"); E.DropXp = R.Num("DropXp"); E.TowerXp = R.Num("TowerXp");
		E.TowerAggro = R.Num("TowerAggroM"); E.bRoams = R.Flag("Roams"); E.bFlies = R.Flag("Flies"); E.bStrongSign = R.Text("BuildSign") == TEXT("Strong"); E.bBoss = R.Text("Kind") == TEXT("Boss"); E.bCrowd = R.Text("Kind") == TEXT("Basic"); E.bHuntsCar = R.Text("FirstTarget") == TEXT("Car");
		E.ChestChance = R.Num("ChestChance"); E.bCrushed = R.Flag("GiantModeCrushes");
		if (R.Text("BurstInto") != TEXT("None")) { E.BurstInto = R.Name("BurstInto"); E.BurstCount = R.Int("BurstCount"); }
		Enemies.Add(E.Name, E);
	}
	for (const FDataRow& R : Files["towers"].Rows)
	{
		FTowerInfo T;
		T.Name = FName(*R.Cells[0]); T.DisplayName = R.Text("DisplayName"); T.What = R.Text("What"); T.BuildXp = R.Int("BuildXp"); T.Health = R.Num("Health");
		T.bReady = !R.Columns->Contains("Ready") || R.Flag("Ready");
		T.Paths[0] = R.Name("PathA"); T.Paths[1] = R.Name("PathB");
		for (const FDataRow& U : Files["tower_upgrades"].Rows)
		{
			const int32 Tier = U.Int("Tier") - 1;
			if (U.Name("Tower") != T.Name || Tier < 0 || Tier > 5) continue;
			for (int32 p = 0; p < 2; ++p) if (U.Name("Path") == T.Paths[p]) T.Upgrades[p][Tier] = { U.Text("DisplayName"), U.Text("What"), U.Int("XpCost") };
		}
		TowerOrder.Add(T.Name);
		Towers.Add(T.Name, T);
	}
	for (const FDataRow& R : Files["difficulties"].Rows)
		Difficulties.Add(FName(*R.Cells[0]), { R.Text("DisplayName"), R.Num("EnemyHealth"), R.Num("BossHealth"), R.Num("EnemyDamage"), R.Num("EnemyCount"), R.Num("StartXp"), R.Num("GaragePoints"), R.Num("LateHealth") > 0.f ? R.Num("LateHealth") : 1.f, R.Int("LateFromWave"),
			R.Num("GrowHealth") > 0.f ? R.Num("GrowHealth") : 1.f, R.Num("GrowDamage") > 0.f ? R.Num("GrowDamage") : 1.f, R.Int("GrowFromWave"), R.Int("GrowFullWave"), R.Num("CarLasts"), R.Num("StarXp") > 0.f ? R.Num("StarXp") : 1.f });
	for (const FDataRow& R : Files["weapon_levels"].Rows)
	{
		FWeaponLevelInfo L;
		L.Level = R.Int("Level"); L.Count = R.Int("Count"); L.Damage = R.Num("Damage"); L.Interval = R.Num("Interval"); L.Radius = R.Num("Radius"); L.Reach = R.Num("Reach");
		L.Arc = R.Num("ArcDegrees"); L.Push = R.Num("Push"); L.Seconds = R.Num("Seconds"); L.Slow = R.Num("Slow"); L.StopSeconds = R.Num("StopSeconds");
		L.Bounces = R.Int("Bounces"); L.Grow = R.Num("GrowPerHit"); if (const float Z = R.Num("Size"); Z > 0.f) L.Size = Z; L.New = R.Text("NewAtThisLevel");
		TArray<FWeaponLevelInfo>& All = WeaponLevels.FindOrAdd(R.Name("Weapon"));
		if (All.Num() < L.Level) All.SetNum(L.Level);
		All[L.Level - 1] = L;
	}
	for (const FDataRow& R : Files["water_tank"].Rows) TankLooks.Add({ R.Int("LookState"), R.Num("FromHealthShare") });
	TankLooks.Sort([](const auto& A, const auto& B) { return A.Value > B.Value; });
	MergedTowers::AddTo(Files["merged_towers"], Towers); // after the towers they are made of
	AFinds::AddData(Files, Towers);
	TowerStatRows.Reset();
	const FDataTableFile& StatTable = Table("tower_stats");
	const FName BaseName("Base");
	for (int32 i = 0; i < StatTable.Rows.Num(); ++i)
	{
		const FDataRow& R = StatTable.Rows[i];
		const FName TowerName = R.Name("Tower");
		const FTowerInfo* Info = Towers.Find(TowerName);
		if (!Info) continue;
		const FName Path = R.Name("Path");
		const int32 Tier = R.Int("Tier");
		FTowerStatRows& Bucket = TowerStatRows.FindOrAdd(TowerName);
		if (Path == BaseName && Tier == 0) Bucket.Base.Add(i);
		else if (Tier >= 1 && Tier <= 6)
		{
			if (Path == Info->Paths[0]) Bucket.Path[0][Tier - 1].Add(i);
			if (Path == Info->Paths[1]) Bucket.Path[1][Tier - 1].Add(i);
		}
	}
	return Enemies.Num() && Towers.Num() && Difficulties.Num() && Files["cars"].Rows.Num() && WeaponLevels.Num();
}

float FGameData::Rule(FName Name) const
{
	if (const float* V = Rules.Find(Name)) return *V;
	if (Files.Num()) UE_LOG(LogTemp, Error, TEXT("Game data: no rule named %s"), *Name.ToString());
	return 0.f;
}

const FDataTableFile& FGameData::Table(FName Name) const
{
	static const FDataTableFile Empty;
	const FDataTableFile* T = Files.Find(Name);
	return T ? *T : Empty;
}

const FEnemyInfo& FGameData::Enemy(FName Name) const
{
	static const FEnemyInfo Plain;
	const FEnemyInfo* E = Enemies.Find(Name);
	return E ? *E : Plain;
}

const FWeaponLevelInfo& FGameData::Weapon(FName Name, int32 Level) const
{
	static const FWeaponLevelInfo Plain;
	const TArray<FWeaponLevelInfo>* L = WeaponLevels.Find(Name);
	return L && L->Num() ? (*L)[FMath::Clamp(Level - 1, 0, L->Num() - 1)] : Plain;
}

TMap<FName, float> FGameData::TowerStats(FName Tower, int32 TierA, int32 TierB) const
{
	TMap<FName, float> Out;
	const FTowerStatRows* Bucket = TowerStatRows.Find(Tower);
	if (!Bucket) return Out;
	const TArray<FDataRow>& Rows = Table("tower_stats").Rows;
	// What the tower has without upgrades, and what an upgrade last set a number to.
	TMap<FName, float> Plain, LastSet;
	bool bUpgrades = false;
	const auto Apply = [&](const TArray<int32>& Indices)
	{
		for (const int32 Idx : Indices)
		{
			const FDataRow& R = Rows[Idx];
			const FName Stat = R.Name("Stat");
			const float V = R.Num("Value");
			const FString& Op = R.Text("Op");
			if (Op == TEXT("Set"))
			{
				if (bUpgrades && bBetterUpgradeWins)
				{
					// An upgrade that sets a number gives way to an earlier one that took it further the same way.
					// Earlier means the other path or a lower tier. Whatever goes the other way is a switch and counts as before:
					// the Lightning Tower's one huge bolt stays one bolt, whatever the other path added.
					const float* Was = LastSet.Find(Stat);
					const float* Usual = Plain.Find(Stat);
					if (Was && Usual && ((*Was > *Usual && V > *Usual && *Was > V) || (*Was < *Usual && V < *Usual && *Was < V))) continue;
					LastSet.Add(Stat, V);
				}
				Out.Add(Stat, V);
			}
			else if (Op == TEXT("Add")) Out.FindOrAdd(Stat, 0.f) += V;
			else Out.FindOrAdd(Stat, 1.f) *= V;
		}
	};
	Apply(Bucket->Base);
	Plain = Out;
	bUpgrades = true;
	const int32 MaxA = FMath::Min(TierA, 6);
	const int32 MaxB = FMath::Min(TierB, 6);
	for (int32 t = 0; t < MaxA; ++t) Apply(Bucket->Path[0][t]);
	for (int32 t = 0; t < MaxB; ++t) Apply(Bucket->Path[1][t]);
	return Out;
}

TArray<FWaveInfo> FGameData::Waves(FName Mode, FName MapName) const
{
	TArray<FWaveInfo> Out;
	const FDataRow* Place = Table("maps").Find(MapName);
	const auto Who = [Place](FName Enemy) { return Place && (Enemy == "MidBoss" || Enemy == "EndBoss") ? Place->Name(Enemy) : Enemy; };
	for (const FDataRow& R : Table("wave_scaling").Rows)
	{
		if (R.Name("Mode") != Mode) continue;
		FWaveInfo W;
		W.Number = R.Int("Wave"); W.RoadsOpen = R.Int("RoadsOpen"); W.HealthMultiplier = R.Num("HealthMultiplier"); W.DamageMultiplier = R.Num("DamageMultiplier");
		if (const float X = R.Num("XpMultiplier"); X > 0.f) W.XpMultiplier = X;
		W.StartingWeaponLevel = R.Int("StartingWeaponLevel"); W.Theme = R.Text("Theme") == TEXT("None") ? FString() : R.Text("Theme"); W.Chests = R.Int("MapChests");
		for (const FDataRow& G : Table("waves").Rows)
			if (G.Name("Mode") == Mode && G.Int("Wave") == W.Number)
				W.Groups.Add({ Who(G.Name("Enemy")), G.Int("Count"), FMath::Max(G.Int("GroupSize"), 1), G.Int("Road"), G.Num("StartSecond"), G.Num("OverSeconds") });
		Out.Add(MoveTemp(W));
	}
	Out.Sort([](const FWaveInfo& A, const FWaveInfo& B) { return A.Number < B.Number; });
	return Out;
}

FWaveInfo FGameData::EndlessWave(const TArray<FWaveInfo>& Usual, int32 Extra, FName MapName) const
{
	FWaveInfo W;
	const TArray<FDataRow>& Steps = Table("endless_waves").Rows;
	if (Usual.IsEmpty() || Steps.IsEmpty()) return W;
	const FDataRow& Step = Steps[(Extra - 1) % Steps.Num()];
	const FWaveInfo& Last = Usual.Last();
	// The short list with five waves has no wave 13, so there its last waves come again.
	const int32 Copy = FMath::Clamp(Step.Int("CopyOfWave"), 1, 1000), At = Usual.IndexOfByPredicate([Copy](const FWaveInfo& U) { return U.Number == Copy; });
	W = At != INDEX_NONE ? Usual[At] : Usual[FMath::Max(Usual.Num() - 1 - Extra % 2, 0)];
	W.Number = Last.Number + Extra;
	W.RoadsOpen = Last.RoadsOpen; W.StartingWeaponLevel = Last.StartingWeaponLevel; W.Chests = FMath::Max(W.Chests, Last.Chests);
	// First 50 endless waves (waves 1..80) stay untouched. Above that, keep growing smoothly
	// every wave so endless always ends by being overrun, never by overflow or queue freeze.
	constexpr int32 SoftFrom = 50;
	constexpr double MostScale = 1e24;
	const int32 PosExtra = FMath::Max(Extra, 1);
	const double SoftExtra = PosExtra <= SoftFrom ? double(PosExtra) : double(SoftFrom) + 100.0 * FMath::Loge(1.0 + double(PosExtra - SoftFrom) / 100.0);
	const double HealthScale = FMath::Min(double(Last.HealthMultiplier) * FMath::Pow(double(Rule("EndlessHealthGrowth")), SoftExtra), MostScale);
	const double DamageScale = FMath::Min(double(Last.DamageMultiplier) * FMath::Pow(double(Rule("EndlessDamageGrowth")), SoftExtra), MostScale);
	W.HealthMultiplier = FMath::IsFinite(HealthScale) ? float(HealthScale) : float(MostScale);
	W.DamageMultiplier = FMath::IsFinite(DamageScale) ? float(DamageScale) : float(MostScale);
	if (At != INDEX_NONE) W.Theme = Step.Text("What"); // otherwise it would announce somebody who isn't in it
	const double CountGrowth = FMath::Max(double(Rule("EndlessCountGrowth")), 1.0);
	double CountScale = FMath::Pow(CountGrowth, double(FMath::Min(PosExtra, SoftFrom)));
	if (PosExtra > SoftFrom && CountGrowth > 1.0) CountScale *= 1.0 + FMath::Loge(1.0 + double(PosExtra - SoftFrom) * FMath::Loge(CountGrowth));
	bool bBossWave = false;
	for (FWaveGroup& G : W.Groups)
	{
		if (Enemy(G.Enemy).bBoss) bBossWave = true;
		else
		{
			const double Raw = FMath::RoundToDouble(double(G.Count) * CountScale);
			G.Count = int32(FMath::Clamp(FMath::IsFinite(Raw) ? Raw : 1000000.0, 1.0, 1000000.0));
		}
	}
	if (const FDataRow* Place = Table("maps").Find(MapName); Place && bBossWave && Extra >= Rule("EndlessBothBossesFrom")) W.Groups.Add({ Place->Name("MidBoss"), 1, 1, 0, 20.f, 1.f });
	return W;
}

FCarInfo FGameData::Car(FName Name, const TMap<FName, int32>& Levels) const
{
	FCarInfo C;
	const FDataRow* R = Table("cars").Find(Name);
	if (!R) return C;
	for (const TPair<FName, int32>& Column : *R->Columns) if (R->Cells.IsValidIndex(Column.Value) && R->Cells[Column.Value].IsNumeric()) C.Stats.Add(Column.Key, R->Num(Column.Key) * FCarStart::OldBoost(Column.Key, 0));
	// Every owned level replaces the number before it. The table lists levels in order.
	const bool bUsual = FCarStart::IsUsual();
	const TMap<FName, float> New = bUsual ? TMap<FName, float>() : C.Stats;
	TMap<FName, float> Later = New;
	for (const FDataRow& L : Table("garage_stats").Rows)
	{
		if (L.Name("Car") != Name) continue;
		if (L.Int("Level") <= Levels.FindRef(L.Name("Part"))) C.Stats.Add(L.Name("Stat"), L.Num("Value") * FCarStart::OldBoost(L.Name("Stat"), L.Int("Level")));
		if (!bUsual && L.Int("Level") <= FCarStart::SameFrom(L.Name("Part"))) Later.Add(L.Name("Stat"), L.Num("Value"));
	}
	if (!bUsual) FCarStart::Change(C.Stats, New, Later);
	const auto Get = [&C](const TCHAR* K, float Or) { const float* V = C.Stats.Find(K); return V ? *V : Or; };
	C.Health = Get(TEXT("Health"), C.Health); C.RamDamage = Get(TEXT("RamDamage"), C.RamDamage); C.RamMinSpeed = Get(TEXT("RamMinSpeed"), C.RamMinSpeed);
	C.PickupRadius = Get(TEXT("PickupRadius"), C.PickupRadius); C.RepairTime = Get(TEXT("RepairTime"), 1.f);
	C.StartingWeapon = R->Name("StartingWeapon");
	C.Name = Name; C.RamSlowdown = Get(TEXT("RamSlowdown"), 1.f); C.RamDamageTaken = Get(TEXT("RamDamageTaken"), 1.f);
	return C;
}

void FCarInfo::Drive(UBuggyTuning& T) const
{
	const auto Get = [this](const TCHAR* K, float Or) { const float* V = Stats.Find(K); return V ? *V : Or; };
	const float Usual = T.TopSpeed;
	T.TopSpeed = Get(TEXT("TopSpeed"), T.TopSpeed); T.EngineAccel = Get(TEXT("Acceleration"), T.EngineAccel);
	T.BoostTopSpeed = Get(TEXT("BoostSpeed"), T.BoostTopSpeed); T.BoostAccel = Get(TEXT("BoostAcceleration"), T.BoostAccel); T.BoostSeconds = Get(TEXT("BoostSeconds"), T.BoostSeconds);
	// A slower car has to steer and slide in step with its speed, or it would feel like another car.
	T.SteerAngleFast = T.SteerAngleSlow - (T.SteerAngleSlow - T.SteerAngleFast) * T.TopSpeed / Usual;
	T.DriftHoldSpeed *= T.TopSpeed / Usual;
	const float Damping = Get(TEXT("Damping"), 1.f), Trick = Get(TEXT("TrickBoost"), 1.f), Brake = Get(TEXT("BrakePower"), 1.f), Slow = Get(TEXT("SoftGroundSlowdown"), 1.f), Grip = Get(TEXT("SoftGroundGrip"), 1.f);
	T.DampingIn *= Damping; T.DampingOut *= Damping; T.LandingAbsorb *= Damping;
	T.FlipReward *= Trick; T.SpinReward *= Trick; T.AirReward *= Trick;
	T.Gravity /= FMath::Max(Get(TEXT("JumpPower"), 1.f), 0.2f);
	T.DriftBoostPerSecond *= Get(TEXT("DriftBoost"), 1.f);
	T.BrakeAccel *= Brake; T.HandbrakeAccel *= Brake;
	T.SideGrip *= Get(TEXT("CornerGrip"), 1.f);
	// A car that answers slowly also swings round slower in a drift, or sliding would be the way around every weak tire.
	const float Steering = Get(TEXT("Steering"), 1.f);
	T.SteerResponse *= Steering; T.TurnIn *= Steering; T.DriftTurn *= Steering;
	T.AirSteer *= Get(TEXT("AirControl"), 1.f);
	for (FBuggySurface* S : { &T.Sand, &T.Mud, &T.Water })
	{
		S->TopSpeed = FMath::Max(1.f - (1.f - S->TopSpeed) * Slow, 0.5f);
		S->Accel = FMath::Max(1.f - (1.f - S->Accel) * Slow, 0.5f);
		S->Grip *= Grip;
	}
	if (const FCarModel& Model = FCarModel::Of(Name); Model.Feel) Model.Feel(T);
}
