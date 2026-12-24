// The hard moment late in a round, once on every map, as scenes of the speed test. See SpeedLate.h.
#include "SpeedLate.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Crowd.h"
#include "GameData.h"
#include "KeptNumbers.h"
#include "Loadout.h"
#include "MapTrick.h"
#include "MergedTowers.h"
#include "MovingWater.h"
#include "RoadMap.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "ShipRest.h"
#include "SpeedCam.h"
#include "TowerActor.h"

const FName FSpeedLate::Group("late");

namespace SpeedLateLocal
{
	/** Where on the first road the car drives up and down: the speed test's own loop turns 18 m before and after this share of the road. */
	constexpr float RoadShare = 0.77f;

	/** Who walks in the scene's wave, as often as the wave has them, and how strong that wave makes them. No bosses. */
	struct FMix
	{
		TArray<FName> Who;
		TArray<int32> UpTo;
		int32 All = 0, Roads = 1;
		float Health = 14.f, Hits = 1.f;

		FName Pick(int32 Number) const
		{
			if (All <= 0) return "Surfer";
			// A step that shares no divisor with any wave's size, so the order looks mixed and is the same in every run
			const int32 Slot = int32((int64(Number) * 7919) % All);
			for (int32 i = 0; i < UpTo.Num(); ++i) if (Slot < UpTo[i]) return Who[i];
			return Who.Last();
		}
	};
	static FMix Mix;
	static FName Boss;
	/** For the notes: how many stood around the car, looked at once a frame, and whether the map's big event ran. */
	static double PackedSum = 0.0, AskedSum = 0.0;
	/** What FShipRest had counted when the scene began. */
	static int32 ShipPictures = 0, ShipSent = 0;
	static int32 Looks = 0, EventStarts = 0;

	static void ReadWave(const ARoundGame& Round)
	{
		Mix = FMix();
		const TArray<FWaveInfo>& Waves = Round.AllWaves();
		if (Waves.IsEmpty()) return;
		const FWaveInfo& Wave = Waves[FMath::Clamp(Round.Wave() - 1, 0, Waves.Num() - 1)];
		const FGameData& Data = FGameData::Get();
		for (const FWaveGroup& Each : Wave.Groups)
		{
			if (Each.Count <= 0 || !Data.Enemies.Contains(Each.Enemy) || Data.Enemy(Each.Enemy).bBoss) continue;
			const int32 Found = Mix.Who.Find(Each.Enemy);
			if (Found == INDEX_NONE) { Mix.Who.Add(Each.Enemy); Mix.UpTo.Add(Each.Count); }
			else Mix.UpTo[Found] += Each.Count;
		}
		for (int32& Count : Mix.UpTo) { Mix.All += Count; Count = Mix.All; }
		Mix.Roads = FMath::Clamp(Wave.RoadsOpen, 1, FMath::Max(Round.Map().Roads.Num(), 1));
		Mix.Health = FMath::Max(Wave.HealthMultiplier, 1.f);
		Mix.Hits = FMath::Max(Wave.DamageMultiplier, 1.f);
	}

	static void Finish(ATowerActor& Tower, int32 MainPath)
	{
		const int32 OffPath = 1 - MainPath;
		while (Tower.Tier[OffPath] < 2 && Tower.CanUpgrade(OffPath)) Tower.Upgrade(OffPath);
		while (Tower.Tier[MainPath] < 6 && Tower.CanUpgrade(MainPath)) Tower.Upgrade(MainPath);
	}

	/** Every kind of tower a player can build, in the order of the table. */
	static TArray<FName> Kinds()
	{
		TArray<FName> Out;
		const FGameData& Data = FGameData::Get();
		for (const FName Kind : Data.TowerOrder)
			if (const FTowerInfo* Info = Data.Tower(Kind); Info && Info->bReady && !MergedTowers::Info(Kind)) Out.Add(Kind);
		if (Out.IsEmpty()) Out.Add("WaterCannon");
		return Out;
	}

	/** Finished towers of every kind in turn: on the map's own squares closest to the fight first, then on free ground around it. */
	static void BuildTowers(ARoundGame& Round, const FVector2f& Fight, int32 Wanted)
	{
		const TArray<FName> All = Kinds();
		static const FName Core[4] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		const TArray<FTowerSite>& Sites = Round.Map().Sites;
		TArray<int32> Order;
		for (int32 i = 0; i < Round.Map().OwnSites; ++i) Order.Add(i);
		Order.Sort([&](int32 A, int32 B)
		{
			const float FarA = FVector2f::DistSquared(FVector2f(Sites[A].Where.X, Sites[A].Where.Y), Fight), FarB = FVector2f::DistSquared(FVector2f(Sites[B].Where.X, Sites[B].Where.Y), Fight);
			return FMath::IsNearlyEqual(FarA, FarB, 1.f) ? Sites[A].Id < Sites[B].Id : FarA < FarB;
		});
		int32 Built = 0;
		for (int32 k = 0; k < Order.Num() && Built < Wanted; ++k)
		{
			FName Kind = All[Built % All.Num()];
			if (!Round.CanBuild(Order[k], Kind)) Kind = Core[Built % 4];
			ATowerActor* Tower = Round.Build(Order[k], Kind);
			if (!Tower) continue;
			Finish(*Tower, Built % 2);
			++Built;
		}
		for (int32 Ring = 14; Ring <= 150 && Built < Wanted; Ring += 4)
		{
			for (int32 i = 0; i < Ring && Built < Wanted; ++i)
			{
				const float Angle = 2.f * PI * i / Ring;
				const FName Kind = All[Built % All.Num()];
				const FBuildSpot Free = FBuildRules::Check(Round, Fight + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Ring * 100.f, Kind);
				ATowerActor* Tower = Free.bOk ? Round.BuildAt(Free, Kind) : nullptr;
				if (!Tower) continue;
				Finish(*Tower, Built % 2);
				++Built;
			}
		}
		Round.LinkTowers();
	}

	/** The map's big event, started by hand so that it has its full time, and the storm tide or the flood where a map has one of those instead. */
	static void StartEvent(const ARoundGame& Round)
	{
		const UWorld* World = Round.GetWorld();
		if (AMapTricks* Tricks = AMapTricks::Get(World); Tricks && Tricks->Plan)
		{
			if (Tricks->Clock.Stage != EMapEvent::Now && !Tricks->Clock.IsAsked()) { Tricks->StartEvent(); ++EventStarts; }
		}
		else if (AMovingWater* Water = AMovingWater::Get(World); Water && Water->HasRise() && !Water->IsUp()) { Water->Try(true); ++EventStarts; }
	}
}

TArray<FSpeedLate::FScene> FSpeedLate::Scenes()
{
	TArray<FScene> Out;
	for (const FDataRow& Row : FGameData::Get().Table("maps").Rows)
	{
		const FString Map = Row.Text("Name");
		Out.Add({ TEXT("late_") + Map.ToLower(),
			FString::Printf(TEXT("Late round on %s: %d surfers, %d of them around the car, %d towers, 6 merged weapons, the last boss and the big event"), *Row.Text("DisplayName"), Surfers, Packed, Towers),
			FName(*Map), Row.Name("EndBoss") });
	}
	return Out;
}

void FSpeedLate::Build(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round)
{
	using namespace SpeedLateLocal;
	PackedSum = AskedSum = 0.0; Looks = EventStarts = 0;
	ShipPictures = FShipRest::AllPictures; ShipSent = FShipRest::AllSent;
	Boss = Scene.Boss;
	ReadWave(Round);
	if (Round.Map().Roads.IsEmpty()) return;
	const FRoad& Road = Round.Map().Roads[0];
	Round.Xp = 50000000;
	{
		const TGuardValue<int32> Most(FBuildRules::MostTowers, 160);
		const TGuardValue<bool> Anywhere(FBuildRules::bAnywhere, true);
		BuildTowers(Round, Road.At(Road.Length() * RoadShare), Scene.Towers);
	}
	FLoadout& Load = Round.Arms()->Load;
	for (const FName Weapon : { FName("Tsunami"), FName("Pinball"), FName("StormGrid"), FName("GhostArmy"), FName("MeteorShower"), FName("Sharknado") }) Load.Give(Weapon, 1);
	for (const FName Effect : { FName("MoreAtOnce"), FName("BiggerArea"), FName("FasterFiring"), FName("LongerLasting"), FName("Bounce"), FName("ChainReaction") }) Load.Give(Effect, 3);
	StartEvent(Round);
	UE_LOG(LogTemp, Display, TEXT("SpeedLate: %s plays wave %d of %d with %d kinds of surfers at %.1f times their health, %d towers, boss %s"),
		*Scene.Name.ToString(), Round.Wave(), Round.WaveCount(), Mix.Who.Num(), Mix.Health, Round.AllTowers().Num(), *Boss.ToString());
}

void FSpeedLate::Place(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round, ABuggyPawn& Car, FVector& Eye, FVector& Focus)
{
	using namespace SpeedLateLocal;
	if (Round.Map().Roads.IsEmpty()) return;
	const FRoad& Road = Round.Map().Roads[0];
	const float Along = Road.Length() * RoadShare;
	const FVector2f At = Road.At(Along), Ahead = Road.Forward(Along);
	const float Ground = Round.Arms()->Floor(At, 3000.f);
	Car.PlaceAt(FVector(At.X, At.Y, Ground + 60.f), FVector(Ahead.X, Ahead.Y, 0), 6.f);
	// Only for whoever asks for the fixed camera: from behind the fight towards the tank, so the crowd is in front and the towers behind it.
	Focus = FVector(At.X + Ahead.X * 1500.f, At.Y + Ahead.Y * 1500.f, Ground + 250.f);
	Eye = FVector(At.X - Ahead.X * 3200.f, At.Y - Ahead.Y * 3200.f, Ground + 2400.f);
}

void FSpeedLate::TopUp(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round, FRandomStream& Dice, int32& Spawned, float Clock)
{
	using namespace SpeedLateLocal;
	const TArray<FRoad>& Roads = Round.Map().Roads;
	ACrowd* Crowd = Round.Crowd();
	if (Roads.IsEmpty() || !Crowd) return;
	const FRoad& Road = Roads[0];

	// The player's own picture, unless somebody chose a test camera
	ARoundController* Player = Round.GetWorld() ? Cast<ARoundController>(Round.GetWorld()->GetFirstPlayerController()) : nullptr;
	if (Player && FSpeedCam::Mode == FSpeedCam::AsUsual) Player->Watch.Reset();

	StartEvent(Round);
	if (!Crowd->Boss() && !Boss.IsNone() && FGameData::Get().Enemies.Contains(Boss))
		Crowd->Spawn(Boss, 0, Road.Length() * (RoadShare - 0.03f), 0.f, FMath::Max(Mix.Health, 25.f), Mix.Hits);

	// Where the car is on its road, and who is around it
	FVector2f Middle = Road.At(Road.Length() * RoadShare);
	float Here = Road.Length() * RoadShare;
	if (const ABuggyPawn* Car = Player ? Cast<ABuggyPawn>(Player->GetPawn()) : nullptr)
	{
		const FVector Where = Car->GetActorLocation();
		Middle = FVector2f(float(Where.X), float(Where.Y));
		Here = Road.Closest(Middle);
	}
	int32 Close = 0;
	Crowd->Near(Middle, PackedWithin * 100.f, [&Close](const FSurfer&) { ++Close; });
	PackedSum += Close; AskedSum += FKeptNumbers::AskedBefore; ++Looks;

	// Keeps both full: the crowd around the car, and everybody else on all the roads the wave has open.
	// Not all in one frame, or one picture would pay for hundreds of new surfers and the next for none.
	const int32 ToCar = FMath::Clamp(Packed - Close, 0, Clock < 0.5f ? Packed : 12);
	int32 Room = Scene.Surfers - Crowd->Alive();
	if (ToCar > Room)
	{
		// Whoever walked out of the crowd around the car is somewhere else now. The oldest of them leave, so the scene keeps its number.
		TArray<FSurfer*> Others;
		Crowd->Near(Middle, 1.e7f, [&Others, &Middle](FSurfer& Each) { if (!Each.Info->bBoss && FVector2f::DistSquared(Each.Flat(), Middle) > FMath::Square(PackedWithin * 100.f)) Others.Add(&Each); });
		Others.Sort([](const FSurfer& A, const FSurfer& B) { return A.Id < B.Id; });
		for (int32 i = 0; i < Others.Num() && ToCar > Room; ++i, ++Room) Crowd->Leave(*Others[i], 0.f);
	}
	const int32 Elsewhere = FMath::Clamp(Room - ToCar, 0, Clock < 0.5f ? Scene.Surfers : 12);
	for (int32 i = 0; i < ToCar; ++i)
	{
		const float Along = FMath::Clamp(Here + float(Dice.FRandRange(-22.f, 22.f)), 4.f, Road.Length() - 16.f);
		Crowd->Spawn(Mix.Pick(Spawned++), 0, Along, float(Dice.FRandRange(-600.f, 600.f)), Mix.Health, Mix.Hits);
	}
	for (int32 i = 0; i < Elsewhere; ++i)
	{
		const int32 Number = Spawned++;
		const FRoad& Way = Roads[Number % Mix.Roads];
		Crowd->Spawn(Mix.Pick(Number), Number % Mix.Roads, Way.Length() * float(Dice.FRandRange(0.12f, 0.94f)), float(Dice.FRandRange(-450.f, 450.f)), Mix.Health, Mix.Hits);
	}
}

FString FSpeedLate::Notes()
{
	using namespace SpeedLateLocal;
	const int32 Drawn = FShipRest::AllPictures - ShipPictures;
	return FString::Printf(TEXT("\"around_car\":%.0f,\"event_starts\":%d,\"boss\":\"%s\",\"kinds\":%d,\"numbers_asked\":%.1f,\"loose_things_sent\":%.3f"), Looks ? PackedSum / Looks : 0.0, EventStarts, *Boss.ToString(), Mix.Who.Num(),
		Looks ? AskedSum / Looks : 0.0, Drawn > 0 ? double(FShipRest::AllSent - ShipSent) / Drawn : -1.0);
}
